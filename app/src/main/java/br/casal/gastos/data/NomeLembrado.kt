package br.casal.gastos.data

import androidx.room.Dao
import androidx.room.Entity
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.Upsert
import br.casal.gastos.core.NameQuality
import br.casal.gastos.core.TransactionType

/** Memória de nomes: nome bruto da notificação -> nome e categoria que a pessoa escolheu. Só neste aparelho. */
@Entity(tableName = "nomes_lembrados")
data class NomeLembradoEntity(
    /** NameQuality.chaveDaMemoria: tipo + nome normalizado (a mesma pessoa pode pagar e receber). */
    @PrimaryKey val chave: String,
    val nome: String,
    val categoria: String,
    val atualizadoEmMillis: Long,
)

@Dao
interface NomeLembradoDao {
    @Query("SELECT * FROM nomes_lembrados WHERE chave = :chave LIMIT 1")
    suspend fun get(chave: String): NomeLembradoEntity?

    @Upsert
    suspend fun upsert(e: NomeLembradoEntity)
}

class NomesLembrados(private val dao: NomeLembradoDao) {
    suspend fun buscar(nomeBruto: String, tipo: TransactionType): NomeLembradoEntity? =
        NameQuality.chaveDaMemoria(nomeBruto, tipo)?.let { dao.get(it) }

    /** Não faz nada quando o texto não identifica ninguém ("Pix recebido"): lembrar valeria para qualquer lançamento. */
    suspend fun lembrar(nomeBruto: String?, tipo: TransactionType, nome: String, categoria: String) {
        val chave = nomeBruto?.let { NameQuality.chaveDaMemoria(it, tipo) } ?: return
        if (nome.isBlank()) return
        dao.upsert(NomeLembradoEntity(chave, nome.trim(), categoria, System.currentTimeMillis()))
    }
}
