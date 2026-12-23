package br.casal.gastos.data

import android.app.Application
import android.database.sqlite.SQLiteDatabase
import androidx.room.Room
import br.casal.gastos.core.NotificationDedup
import br.casal.gastos.core.TransactionType
import kotlinx.coroutines.runBlocking
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], application = Application::class)
class BancoTest {
    private val app = RuntimeEnvironment.getApplication()
    private var aberto: AppDatabase? = null

    private fun repositorio(): TransactionRepository {
        val db = Room.inMemoryDatabaseBuilder(app, AppDatabase::class.java).build().also { aberto = it }
        return TransactionRepository(db.transactionDao())
    }

    @After
    fun fechar() {
        aberto?.close()
    }

    private fun aviso(quando: Long, chave: String = chave(quando)) = TransactionEntity(
        amountCents = 1050, type = TransactionType.EXPENSE, description = "Padaria", category = "Alimentação",
        person = "Eu", bankName = "Nubank", source = TxSource.NOTIFICATION, status = TxStatus.CONFIRMED,
        occurredAtMillis = quando, dedupKey = chave,
    )

    private fun chave(quando: Long) =
        NotificationDedup.key("Nubank", 1050, TransactionType.EXPENSE, quando, "Padaria")

    /** Abrir com o Room valida o esquema: coluna ou tabela diferente derruba o teste, como derrubaria o app. */
    @Test
    fun bancoDaPrimeiraVersaoAbreNaAtualSemPerderDados() = runBlocking {
        val arquivo = app.getDatabasePath("gastos.db").apply { parentFile?.mkdirs() }
        SQLiteDatabase.openOrCreateDatabase(arquivo, null).use { db ->
            db.execSQL(
                "CREATE TABLE transactions (id TEXT NOT NULL, amountCents INTEGER NOT NULL, type TEXT NOT NULL, " +
                    "description TEXT NOT NULL, category TEXT NOT NULL, person TEXT NOT NULL, bankName TEXT, " +
                    "source TEXT NOT NULL, status TEXT NOT NULL, occurredAtMillis INTEGER NOT NULL, " +
                    "createdAtMillis INTEGER NOT NULL, dedupKey TEXT, note TEXT, PRIMARY KEY(id))",
            )
            db.execSQL("CREATE UNIQUE INDEX index_transactions_dedupKey ON transactions (dedupKey)")
            db.execSQL(
                "INSERT INTO transactions VALUES ('a', 1050, 'EXPENSE', 'Padaria', 'Alimentação', 'Eu', NULL, " +
                    "'MANUAL', 'CONFIRMED', 1000, 2000, NULL, NULL)",
            )
            db.version = 1
        }
        val db = AppDatabase.create(app).also { aberto = it }
        val tx = db.transactionDao().getById("a")!!
        assertEquals(1050L, tx.amountCents)
        assertEquals(2000L, tx.updatedAtMillis)
        assertTrue(tx.syncPending)
        assertNull(tx.nomeOriginal)
    }

    @Test
    fun duasComprasIguaisEntramEOMesmoAvisoNao() = runBlocking {
        val repo = repositorio()
        assertTrue(repo.addFromNotification(aviso(1_000_000)))
        assertTrue(repo.addFromNotification(aviso(1_060_000)))
        assertFalse(repo.addFromNotification(aviso(1_000_000)))
    }

    @Test
    fun avisoGravadoPelaVersaoAnteriorNaoEntraDeNovo() = runBlocking {
        val repo = repositorio()
        val antiga = NotificationDedup.chaveAntiga(chave(1_000_000))!!.first
        assertTrue(repo.addFromNotification(aviso(1_000_000, antiga)))
        assertFalse(repo.addFromNotification(aviso(1_000_000)))
    }

    @Test
    fun editarUmLancamentoApagadoNaoORessuscita() = runBlocking {
        val repo = repositorio()
        val tx = aviso(1_000_000)
        repo.addManual(tx)
        repo.delete(tx.id)
        assertFalse(repo.update(tx.copy(description = "Outro")))
        assertNull(repo.getById(tx.id))
        repo.restore(tx.id)
        assertNotNull(repo.getById(tx.id))
        assertTrue(repo.update(tx.copy(description = "Outro")))
        assertEquals("Outro", repo.getById(tx.id)!!.description)
    }

    @Test
    fun doRemotoVenceAEdicaoMaisNova() = runBlocking {
        val repo = repositorio()
        val tx = aviso(1_000_000)
        repo.addManual(tx)
        val local = repo.getById(tx.id)!!
        repo.applyRemote(local.copy(description = "Velho", updatedAtMillis = local.updatedAtMillis - 1))
        assertEquals("Padaria", repo.getById(tx.id)!!.description)
        repo.applyRemote(local.copy(description = "Novo", updatedAtMillis = local.updatedAtMillis + 1))
        assertEquals("Novo", repo.getById(tx.id)!!.description)
    }
}
