package br.casal.gastos.data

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
)
