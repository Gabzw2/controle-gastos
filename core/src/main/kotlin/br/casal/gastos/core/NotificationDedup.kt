package br.casal.gastos.core

object NotificationDedup {
    private const val WINDOW_MILLIS = 180_000L

    fun key(bankName: String, amountCents: Long, type: TransactionType, postedAtMillis: Long): String {
        val bucket = Math.floorDiv(postedAtMillis, WINDOW_MILLIS)
        return "$bankName|$type|$amountCents|$bucket"
    }
}
