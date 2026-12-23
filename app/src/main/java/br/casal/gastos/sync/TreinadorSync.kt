package br.casal.gastos.sync

import android.util.Log
import br.casal.gastos.core.treinador.NegacaoSync
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.data.treinador.AlvoTipo
import br.casal.gastos.data.treinador.ConfigEntity
import br.casal.gastos.data.treinador.ContaFixaEntity
import br.casal.gastos.data.treinador.DesejoEntity
import br.casal.gastos.data.treinador.DividaEntity
import br.casal.gastos.data.treinador.EstadoDesejo
import br.casal.gastos.data.treinador.LimiteEntity
import br.casal.gastos.data.treinador.MetaEntity
import br.casal.gastos.data.treinador.MovimentoEntity
import br.casal.gastos.data.treinador.Sincronizavel
import br.casal.gastos.data.treinador.TipoMeta
import br.casal.gastos.data.treinador.TreinadorRepository
import com.google.firebase.Timestamp
import com.google.firebase.firestore.DocumentSnapshot
import com.google.firebase.firestore.FieldValue
import com.google.firebase.firestore.FirebaseFirestore
import com.google.firebase.firestore.FirebaseFirestoreException
import com.google.firebase.firestore.ListenerRegistration
import com.google.firebase.firestore.MetadataChanges
import com.google.firebase.firestore.Query
import com.google.firebase.firestore.QuerySnapshot
import com.google.firebase.firestore.SetOptions
import com.google.firebase.firestore.Source
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.tasks.await
import java.util.Date
import java.util.concurrent.Executor

/**
 * Dívidas, metas, movimentos, limites, contas fixas, desejos e config da casa numa coleção só:
 * households/{casa}/treinador/{tipo}_{id}. Mesmo padrão dos lançamentos (carimbo, lápide, syncPending, cursor),
 * chamado pelo [HouseholdSync] (mesmo scope, mesmo estado).
 *
 * Regras antigas (sem `match /treinador`) negam leitura e escrita: a linha fica pendente (sem laço de reenvio),
 * [regrasDesatualizadas] vira true para os Ajustes avisarem "republique as regras" e a escuta tenta voltar sozinha.
 */
class TreinadorSync(
    private val repo: TreinadorRepository,
    private val prefs: UserPrefs,
) {
    private val _regrasDesatualizadas = MutableStateFlow(false)

    /** true quando o Firestore negou o treinador (regras do console ainda sem `match /treinador`). */
    val regrasDesatualizadas: StateFlow<Boolean> = _regrasDesatualizadas.asStateFlow()

    /**
     * Envia as linhas pendentes. Falha de rede sobe para o chamador (que agenda nova tentativa).
     * PERMISSION_DENIED tem dois motivos, distinguidos relendo o doc remoto:
     * - versão velha (a nuvem já tem uma mais nova): aplica a remota e tira a pendência, e segue o laço;
     * - regras sem `match /treinador` (a leitura também é negada): marca [regrasDesatualizadas] e para, porque todas
     *   as outras linhas seriam negadas do mesmo jeito.
     * Uma escrita aceita depois de uma negação reabre a escuta (que tinha caído por PERMISSION_DENIED).
     */
    suspend fun flush(db: FirebaseFirestore, casa: String) {
        for (e in repo.getPendingSync()) {
            val ref = colecao(db, casa).document(docId(e))
            try {
                comTimeout { ref.set(toMap(e), SetOptions.merge()).await() }
                repo.markSynced(e)
                regrasOk()
            } catch (ex: CancellationException) {
                throw ex
            } catch (ex: FirebaseFirestoreException) {
                if (ex.code != FirebaseFirestoreException.Code.PERMISSION_DENIED) throw ex
                if (!resolverNegada(ref, e)) {
                    Log.w(TAG, "treinador negado pelas regras (sem match /treinador): ${tipoDe(e)}")
                    _regrasDesatualizadas.value = true
                    return
                }
            }
        }
    }

    /**
     * Escrita negada: relê o doc. true = negação explicada (versão velha, resolvida aplicando a remota; ou dado fora
     * do esquema, que fica pendente sem travar as outras); false = leitura também negada (regras ausentes).
     */
    private suspend fun resolverNegada(ref: com.google.firebase.firestore.DocumentReference, local: Sincronizavel): Boolean {
        val remoto = try {
            comTimeout { ref.get(Source.SERVER).await() }
        } catch (ex: CancellationException) {
            throw ex
        } catch (ex: FirebaseFirestoreException) {
            if (ex.code == FirebaseFirestoreException.Code.PERMISSION_DENIED) return false
            throw ex
        }
        regrasOk()
        val versaoRemota = remoto.getLong("updatedAtMillis")
        if (NegacaoSync.versaoVelha(remoto.exists(), versaoRemota, local.updatedAtMillis)) {
            // a nuvem tem uma versão mais nova (ou igual): ela vence; a linha local deixa de ser pendente
            fromDoc(remoto)?.let { repo.aplicarRemoto(it) }
            repo.markSynced(local)
            Log.w(TAG, "escrita do treinador era de versão velha; aplicada a da nuvem: ${tipoDe(local)}")
        } else {
            Log.w(TAG, "escrita do treinador negada (fora do esquema?): ${tipoDe(local)}")
        }
        return true
    }

    /** As regras deixaram passar: some o aviso e, se a escuta tinha caído por negação, reabre agora. */
    private fun regrasOk() {
        _regrasDesatualizadas.value = false
        escuta?.reabrirSeNegada()
    }

    @Volatile private var escuta: EscutaReabrivel? = null

    /**
     * Escuta incremental (cursor [UserPrefs.syncCursorTreinadorMillis]). Um erro aqui NÃO derruba a escuta dos
     * lançamentos. Se cair por PERMISSION_DENIED (regras antigas), tenta de novo sozinha em 1, 5 e 15 min (depois a
     * cada 15) e reabre na hora quando um envio do treinador passa. Outros erros: volta na próxima reabertura do
     * [HouseholdSync].
     */
    fun abrirEscuta(db: FirebaseFirestore, casa: String, executor: Executor, scope: CoroutineScope): ListenerRegistration {
        escuta?.remove()
        return EscutaReabrivel(db, casa, executor, scope).also {
            escuta = it
            it.abrir()
        }
    }

    private inner class EscutaReabrivel(
        private val db: FirebaseFirestore,
        private val casa: String,
        private val executor: Executor,
        private val scope: CoroutineScope,
    ) : ListenerRegistration {
        private var atual: ListenerRegistration? = null
        private var removida = false
        private var negada = false
        private var tentativa = 0
        private var timer: Job? = null

        @Synchronized
        fun abrir() {
            if (removida) return
            atual?.remove()
            negada = false
            atual = abrirConsulta(db, casa, executor, onNegada = { negadaAgora() }, onOk = { okAgora() })
        }

        @Synchronized
        private fun negadaAgora() {
            if (removida) return
            negada = true
            if (timer?.isActive == true) return
            val espera = NegacaoSync.esperaReabrirMs(tentativa++)
            timer = scope.launch {
                delay(espera)
                abrir()
            }
        }

        @Synchronized
        private fun okAgora() {
            tentativa = 0
        }

        @Synchronized
        fun reabrirSeNegada() {
            if (removida || !negada) return
            timer?.cancel()
            timer = null
            abrir()
        }

        @Synchronized
        override fun remove() {
            removida = true
            timer?.cancel()
            timer = null
            atual?.remove()
            atual = null
            if (escuta === this) escuta = null
        }
    }

    private fun abrirConsulta(
        db: FirebaseFirestore,
        casa: String,
        executor: Executor,
        onNegada: () -> Unit,
        onOk: () -> Unit,
    ): ListenerRegistration {
        var consulta: Query = colecao(db, casa)
        val desde = Mescla.inicioConsulta(prefs.syncCursorTreinadorMillis)
        if (desde > 0L) consulta = consulta.whereGreaterThan("updatedAt", Timestamp(Date(desde)))
        val houveFalha = java.util.concurrent.atomic.AtomicBoolean(false)
        return consulta.addSnapshotListener(executor, MetadataChanges.EXCLUDE) { snapshot, error ->
            if (error != null) {
                Log.w(TAG, "escuta do treinador caiu: ${error.code}")
                if (error.code == FirebaseFirestoreException.Code.PERMISSION_DENIED) {
                    _regrasDesatualizadas.value = true
                    onNegada()
                }
                return@addSnapshotListener
            }
            if (snapshot == null) return@addSnapshotListener
            if (!snapshot.metadata.isFromCache) {
                _regrasDesatualizadas.value = false
                onOk()
            }
            try {
                runBlocking { processar(casa, snapshot, houveFalha) }
            } catch (e: Exception) {
                Log.w(TAG, "falha ao processar o treinador: ${e.javaClass.simpleName}")
            }
        }
    }

    private suspend fun processar(
        casa: String,
        snapshot: QuerySnapshot,
        houveFalha: java.util.concurrent.atomic.AtomicBoolean,
    ) {
        if (prefs.householdCode != casa) return
        val anterior = prefs.syncCursorTreinadorMillis
        var maior = anterior
        for (change in snapshot.documentChanges) {
            val doc = change.document
            if (doc.metadata.hasPendingWrites()) continue
            try {
                val e = fromDoc(doc)
                if (e == null) {
                    Log.w(TAG, "doc do treinador fora do esquema, ignorado")
                } else {
                    repo.aplicarRemoto(e)
                }
                val ts = doc.getTimestamp("updatedAt")?.toDate()?.time
                if (ts != null && ts > maior) maior = ts
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                houveFalha.set(true)
                Log.w(TAG, "falha ao aplicar doc do treinador: ${e.javaClass.simpleName}")
            }
        }
        if (!houveFalha.get() && maior > anterior && prefs.householdCode == casa) prefs.syncCursorTreinadorMillis = maior
    }

    // ---------------------------------------------------------------- conversões

    private fun colecao(db: FirebaseFirestore, casa: String) =
        db.collection(HOUSEHOLDS).document(casa).collection(TREINADOR)

    /** "{tipo}_{id}" (barra não é permitida em id de documento). */
    private fun docId(e: Sincronizavel): String = (tipoDe(e) + "_" + e.id).replace('/', '_')

    private fun tipoDe(e: Sincronizavel): String = when (e) {
        is DividaEntity -> "divida"
        is MetaEntity -> "meta"
        is MovimentoEntity -> "movimento"
        is LimiteEntity -> "limite"
        is ContaFixaEntity -> "conta"
        is DesejoEntity -> "desejo"
        is ConfigEntity -> "config"
        else -> "desconhecido"
    }

    /** Campos da entidade + tipo + updatedAt (serverTimestamp). No máximo 24 chaves (regras). */
    private fun toMap(e: Sincronizavel): Map<String, Any?> {
        val base = mapOf(
            "tipo" to tipoDe(e),
            "id" to e.id,
            "updatedAtMillis" to e.updatedAtMillis,
            "deleted" to e.deleted,
            "updatedAt" to FieldValue.serverTimestamp(),
        )
        val campos: Map<String, Any?> = when (e) {
            is DividaEntity -> mapOf(
                "nome" to e.nome.take(MAX_TEXTO),
                "saldoInicialCents" to e.saldoInicialCents,
                "saldoBaseCents" to e.saldoBaseCents,
                "saldoBaseEmMillis" to e.saldoBaseEmMillis,
                "jurosCentesimosPctMes" to e.jurosCentesimosPctMes.toLong(),
                "parcelaMinCents" to e.parcelaMinCents,
                "diaVencimento" to e.diaVencimento.toLong(),
                "criadaEmMillis" to e.criadaEmMillis,
                "quitadaEmMillis" to e.quitadaEmMillis,
            )
            is MetaEntity -> mapOf(
                "nome" to e.nome.take(MAX_TEXTO),
                "tipoMeta" to e.tipo.name,
                "alvoCents" to e.alvoCents,
                "aporteMensalCents" to e.aporteMensalCents,
                "prazoEpochDay" to e.prazoEpochDay,
                "criadaEmMillis" to e.criadaEmMillis,
                "concluidaEmMillis" to e.concluidaEmMillis,
            )
            is MovimentoEntity -> mapOf(
                "alvoTipo" to e.alvoTipo.name,
                "alvoId" to e.alvoId,
                "valorCents" to e.valorCents,
                "quandoMillis" to e.quandoMillis,
                "pessoa" to e.pessoa.take(MAX_TEXTO),
                "txId" to e.txId,
            )
            is LimiteEntity -> mapOf(
                "categoria" to e.categoria.take(MAX_TEXTO),
                "limiteCents" to e.limiteCents,
            )
            is ContaFixaEntity -> mapOf(
                "nome" to e.nome.take(MAX_TEXTO),
                "valorCents" to e.valorCents,
                "diaVencimento" to e.diaVencimento.toLong(),
                "categoria" to e.categoria.take(MAX_TEXTO),
                "ativa" to e.ativa,
                "pagaMes" to e.pagaMes,
            )
            is DesejoEntity -> mapOf(
                "nome" to e.nome.take(MAX_TEXTO),
                "valorCents" to e.valorCents,
                "criadoEmMillis" to e.criadoEmMillis,
                "lembrarEmMillis" to e.lembrarEmMillis,
                "estado" to e.estado.name,
                "decididoEmMillis" to e.decididoEmMillis,
                "pessoa" to e.pessoa.take(MAX_TEXTO),
            )
            is ConfigEntity -> mapOf("valor" to e.valor.take(MAX_TEXTO))
            else -> emptyMap()
        }
        return base + campos
    }

    /** null = documento fora do esquema (campo obrigatório faltando ou enum desconhecido). */
    private fun fromDoc(doc: DocumentSnapshot): Sincronizavel? {
        val id = doc.getString("id") ?: return null
        val upd = doc.getLong("updatedAtMillis") ?: return null
        val del = doc.getBoolean("deleted") == true
        return when (doc.getString("tipo")) {
            "divida" -> DividaEntity(
                id = id,
                nome = doc.getString("nome").orEmpty(),
                saldoInicialCents = doc.getLong("saldoInicialCents") ?: return null,
                saldoBaseCents = doc.getLong("saldoBaseCents") ?: return null,
                saldoBaseEmMillis = doc.getLong("saldoBaseEmMillis") ?: 0L,
                jurosCentesimosPctMes = (doc.getLong("jurosCentesimosPctMes") ?: 0L).toInt(),
                parcelaMinCents = doc.getLong("parcelaMinCents") ?: 0L,
                diaVencimento = (doc.getLong("diaVencimento") ?: 1L).toInt(),
                criadaEmMillis = doc.getLong("criadaEmMillis") ?: upd,
                quitadaEmMillis = doc.getLong("quitadaEmMillis"),
                updatedAtMillis = upd, deleted = del, syncPending = false,
            )
            "meta" -> MetaEntity(
                id = id,
                nome = doc.getString("nome").orEmpty(),
                tipo = enumOrNull<TipoMeta>(doc.getString("tipoMeta")) ?: return null,
                alvoCents = doc.getLong("alvoCents") ?: return null,
                aporteMensalCents = doc.getLong("aporteMensalCents") ?: 0L,
                prazoEpochDay = doc.getLong("prazoEpochDay"),
                criadaEmMillis = doc.getLong("criadaEmMillis") ?: upd,
                concluidaEmMillis = doc.getLong("concluidaEmMillis"),
                updatedAtMillis = upd, deleted = del, syncPending = false,
            )
            "movimento" -> MovimentoEntity(
                id = id,
                alvoTipo = enumOrNull<AlvoTipo>(doc.getString("alvoTipo")) ?: return null,
                alvoId = doc.getString("alvoId") ?: return null,
                valorCents = doc.getLong("valorCents") ?: return null,
                quandoMillis = doc.getLong("quandoMillis") ?: return null,
                pessoa = doc.getString("pessoa").orEmpty(),
                txId = doc.getString("txId"),
                updatedAtMillis = upd, deleted = del, syncPending = false,
            )
            "limite" -> LimiteEntity(
                id = id,
                categoria = doc.getString("categoria") ?: return null,
                limiteCents = doc.getLong("limiteCents") ?: return null,
                updatedAtMillis = upd, deleted = del, syncPending = false,
            )
            "conta" -> ContaFixaEntity(
                id = id,
                nome = doc.getString("nome").orEmpty(),
                valorCents = doc.getLong("valorCents") ?: return null,
                diaVencimento = (doc.getLong("diaVencimento") ?: 1L).toInt(),
                categoria = doc.getString("categoria").orEmpty(),
                ativa = doc.getBoolean("ativa") ?: true,
                pagaMes = doc.getString("pagaMes"),
                updatedAtMillis = upd, deleted = del, syncPending = false,
            )
            "desejo" -> DesejoEntity(
                id = id,
                nome = doc.getString("nome").orEmpty(),
                valorCents = doc.getLong("valorCents") ?: return null,
                criadoEmMillis = doc.getLong("criadoEmMillis") ?: upd,
                lembrarEmMillis = doc.getLong("lembrarEmMillis") ?: upd,
                estado = enumOrNull<EstadoDesejo>(doc.getString("estado")) ?: return null,
                decididoEmMillis = doc.getLong("decididoEmMillis"),
                pessoa = doc.getString("pessoa").orEmpty(),
                updatedAtMillis = upd, deleted = del, syncPending = false,
            )
            "config" -> ConfigEntity(
                id = id,
                valor = doc.getString("valor") ?: return null,
                updatedAtMillis = upd, deleted = del, syncPending = false,
            )
            else -> null
        }
    }

    private inline fun <reified T : Enum<T>> enumOrNull(name: String?): T? =
        name?.let { n -> enumValues<T>().firstOrNull { it.name == n } }

    private companion object {
        const val TAG = "GastosSyncTreinador"
        const val HOUSEHOLDS = "households"
        const val TREINADOR = "treinador"
        const val MAX_TEXTO = 200
    }
}
