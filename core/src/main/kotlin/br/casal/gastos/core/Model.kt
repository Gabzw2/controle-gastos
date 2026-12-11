package br.casal.gastos.core

enum class TransactionType { EXPENSE, INCOME }

data class BankNotification(
    val packageName: String,
    val title: String,
    val text: String,
    val postedAtMillis: Long,
)

data class ParsedTransaction(
    val amountCents: Long,
    val type: TransactionType,
    val description: String,
    val bankName: String,
    val category: String,
    val occurredAtMillis: Long,
    val dedupKey: String,
)
