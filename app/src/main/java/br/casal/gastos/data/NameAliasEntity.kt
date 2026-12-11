package br.casal.gastos.data

import androidx.room.Entity
import androidx.room.PrimaryKey
import br.casal.gastos.core.TransactionType

/** Memória de nomes: nome bruto da notificação -> nome amigável + categoria escolhidos pelo usuário. */
@Entity(tableName = "name_aliases")
data class NameAliasEntity(
    @PrimaryKey val key: String, // NameQuality.normalizeKey(rawName)
    val rawName: String,
    val displayName: String,
    val category: String,
    val type: TransactionType?,
    val updatedAtMillis: Long = System.currentTimeMillis(),
)
