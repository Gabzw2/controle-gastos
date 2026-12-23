package br.casal.gastos.data

import androidx.room.ColumnInfo
import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey
import br.casal.gastos.core.TransactionType
import java.util.UUID

@Entity(tableName = "transactions", indices = [Index(value = ["dedupKey"], unique = true)])
data class TransactionEntity(
    @PrimaryKey val id: String = UUID.randomUUID().toString(),
    val amountCents: Long,
    val type: TransactionType,
    val description: String,
    val category: String,
    val person: String,
    val bankName: String?,
    val source: TxSource,
    val status: TxStatus,
    val occurredAtMillis: Long,
    val createdAtMillis: Long = System.currentTimeMillis(),
    val dedupKey: String? = null,
    val note: String? = null,
    /** Carimbo da última edição (relógio local, sempre crescente por registro); decide conflitos na sincronização. */
    @ColumnInfo(defaultValue = "0") val updatedAtMillis: Long = System.currentTimeMillis(),
    /** Exclusão lógica: a linha fica como "lápide" até a nuvem confirmar, para o apagar não ressuscitar. */
    @ColumnInfo(defaultValue = "0") val deleted: Boolean = false,
    /** Mudança local ainda não confirmada pelo Firestore (limpa quando o set() é confirmado). */
    @ColumnInfo(defaultValue = "0") val syncPending: Boolean = false,
    /** Nome como veio na notificação (base da memória de nomes). Só neste aparelho, não sobe para a nuvem. */
    val nomeOriginal: String? = null,
)
