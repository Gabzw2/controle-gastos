package br.casal.gastos.sync

import android.content.Context
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import br.casal.gastos.data.UserPrefs
import com.google.firebase.FirebaseApp
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.firestore.DocumentReference
import com.google.firebase.firestore.DocumentSnapshot
import com.google.firebase.firestore.FieldValue
import com.google.firebase.firestore.FirebaseFirestore
import com.google.firebase.firestore.FirebaseFirestoreException
import com.google.firebase.firestore.ListenerRegistration
import com.google.firebase.firestore.SetOptions
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.tasks.await
import kotlinx.coroutines.withTimeout
import kotlinx.coroutines.withTimeoutOrNull
import java.security.SecureRandom
import java.util.concurrent.Executors

class HouseholdSync(
    context: Context,
    private val repository: TransactionRepository,
    private val prefs: UserPrefs,
) {
    val isConfigured: Boolean = try {
        FirebaseApp.getApps(context.applicationContext).isNotEmpty()
    } catch (e: Throwable) {
        false
    }

    private val lock = Any()
    private var scope: CoroutineScope? = null
    private var registration: ListenerRegistration? = null
    private val snapshotExecutor by lazy { Executors.newSingleThreadExecutor() }

    private val db get() = FirebaseFirestore.getInstance()
    private val auth get() = FirebaseAuth.getInstance()

    /** Idempotente. Guarda o scope para reiniciar a escuta após criar/entrar numa casa. */
    fun start(scope: CoroutineScope) {
        if (!isConfigured) return
        this.scope = scope
        startListening()
    }

    suspend fun createHousehold(): String {
        check(isConfigured) { "Firebase não configurado" }
        val uid = ensureSignedIn()
        var attempts = 0
        while (true) {
            val code = generateCode()
            try {
                withTimeout(TIMEOUT_MS) {
                    db.collection(HOUSEHOLDS).document(code)
                        .set(mapOf("members" to listOf(uid), "createdAt" to FieldValue.serverTimestamp()))
                        .await()
                }
                prefs.householdCode = code
                startListening()
                return code
            } catch (e: FirebaseFirestoreException) {
                // código já existente (regras negam sobrescrever casa alheia): tenta outro
                if (e.code != FirebaseFirestoreException.Code.PERMISSION_DENIED || ++attempts >= 5) throw e
            }
        }
    }

    /** false se o código não existe/for inválido ou sem rede. */
    suspend fun joinHousehold(code: String): Boolean {
        if (!isConfigured) return false
        val normalized = code.trim().uppercase()
        if (normalized.length != CODE_LENGTH || normalized.any { it !in ALPHABET }) return false
        return try {
            val uid = ensureSignedIn()
            // update falha se o doc não existir (NOT_FOUND / regras), o que serve de verificação
            val ok = withTimeoutOrNull(TIMEOUT_MS) {
                db.collection(HOUSEHOLDS).document(normalized)
                    .update("members", FieldValue.arrayUnion(uid))
                    .await()
                true
            } ?: false
            if (ok) {
                prefs.householdCode = normalized
                startListening()
            }
            ok
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            false
        }
    }

    /** Só CONFIRMED sobe. Não espera confirmação do servidor (a escrita fica na fila offline do Firestore). */
    suspend fun push(entity: TransactionEntity, deleted: Boolean = false) {
        if (!isConfigured) return
        val code = prefs.householdCode ?: return
        if (entity.status != TxStatus.CONFIRMED) return
        try {
            ensureSignedIn()
            docRef(code, entity.id).set(toMap(entity, deleted), SetOptions.merge())
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // best-effort; será reenviado no próximo start()
        }
    }

    private fun startListening() {
        if (!isConfigured) return
        val code = prefs.householdCode ?: return
        val scope = this.scope ?: return
        scope.launch {
            try {
                ensureSignedIn()
                val newRegistration = db.collection(HOUSEHOLDS).document(code).collection(TRANSACTIONS)
                    .addSnapshotListener(snapshotExecutor) { snapshot, error ->
                        if (error != null || snapshot == null) return@addSnapshotListener
                        runBlocking {
                            for (change in snapshot.documentChanges) {
                                val doc = change.document
                                // escritas locais ainda pendentes já estão no Room: ignora o eco
                                if (doc.metadata.hasPendingWrites()) continue
                                try {
                                    applyRemote(doc)
                                } catch (e: Exception) {
                                    // ignora documento inválido
                                }
                            }
                        }
                    }
                synchronized(lock) {
                    registration?.remove()
                    registration = newRegistration
                }
                pushAllLocal()
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                // sem rede/sem permissão: tenta de novo no próximo start()
            }
        }
    }

    private suspend fun pushAllLocal() {
        for (entity in repository.getAllConfirmed()) push(entity)
    }

    private suspend fun applyRemote(doc: DocumentSnapshot) {
        val id = doc.getString("id") ?: doc.id
        if (doc.getBoolean("deleted") == true) {
            repository.applyRemoteDelete(id)
            return
        }
        val entity = toEntity(id, doc) ?: return
        repository.applyRemote(entity)
    }

    private fun toEntity(id: String, doc: DocumentSnapshot): TransactionEntity? {
        val amount = doc.getLong("amountCents") ?: return null
        val type = enumOrNull<TransactionType>(doc.getString("type")) ?: return null
        val occurred = doc.getLong("occurredAtMillis") ?: return null
        return TransactionEntity(
            id = id,
            amountCents = amount,
            type = type,
            description = doc.getString("description").orEmpty(),
            category = doc.getString("category").orEmpty(),
            person = doc.getString("person").orEmpty(),
            bankName = doc.getString("bankName"),
            source = enumOrNull<TxSource>(doc.getString("source")) ?: TxSource.MANUAL,
            status = TxStatus.CONFIRMED,
            occurredAtMillis = occurred,
            createdAtMillis = doc.getLong("createdAtMillis") ?: occurred,
            dedupKey = doc.getString("dedupKey"),
            note = doc.getString("note"),
        )
    }

    private fun toMap(e: TransactionEntity, deleted: Boolean): Map<String, Any?> = mapOf(
        "id" to e.id,
        "amountCents" to e.amountCents,
        "type" to e.type.name,
        "description" to e.description,
        "category" to e.category,
        "person" to e.person,
        "bankName" to e.bankName,
        "source" to e.source.name,
        "status" to e.status.name,
        "occurredAtMillis" to e.occurredAtMillis,
        "createdAtMillis" to e.createdAtMillis,
        "dedupKey" to e.dedupKey,
        "note" to e.note,
        "deleted" to deleted,
        "updatedAt" to FieldValue.serverTimestamp(),
    )

    private fun docRef(code: String, id: String): DocumentReference =
        db.collection(HOUSEHOLDS).document(code).collection(TRANSACTIONS).document(id)

    private suspend fun ensureSignedIn(): String {
        auth.currentUser?.uid?.let { return it }
        val result = withTimeout(TIMEOUT_MS) { auth.signInAnonymously().await() }
        return result.user?.uid ?: error("Falha na autenticação anônima")
    }

    private fun generateCode(): String {
        val random = SecureRandom()
        return buildString(CODE_LENGTH) { repeat(CODE_LENGTH) { append(ALPHABET[random.nextInt(ALPHABET.length)]) } }
    }

    private inline fun <reified T : Enum<T>> enumOrNull(name: String?): T? =
        name?.let { n -> enumValues<T>().firstOrNull { it.name == n } }

    private companion object {
        const val HOUSEHOLDS = "households"
        const val TRANSACTIONS = "transactions"
        const val CODE_LENGTH = 6
        const val ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        const val TIMEOUT_MS = 20_000L
    }
}
