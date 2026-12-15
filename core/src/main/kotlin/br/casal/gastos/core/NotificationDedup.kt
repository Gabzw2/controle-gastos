package br.casal.gastos.core

/**
 * Chave de deduplicação gravada no banco (índice único em dedupKey).
 *
 * Formato: banco|tipo|valor|descrição normalizada|balde de 3 min.
 *  - A descrição normalizada (sem acento/caixa/pontuação, até 40 chars) separa duas compras
 *    de mesmo valor em lojas diferentes no mesmo instante.
 *  - O balde de tempo ainda existe porque o mesmo lançamento pode chegar em dois celulares
 *    do casal (postTime quase igual) e precisa gerar a MESMA chave.
 *  - Limitação conhecida: se a mesma notificação cair exatamente na virada do balde em
 *    celulares diferentes, as chaves diferem. Para o MESMO celular isso é resolvido antes,
 *    por [RecentNotificationFilter], que descarta reposts da mesma notificação.
 */
object NotificationDedup {
    private const val WINDOW_MILLIS = 180_000L
    private const val MAX_DESC = 40

    fun key(
        bankName: String,
        amountCents: Long,
        type: TransactionType,
        postedAtMillis: Long,
        description: String = "",
    ): String {
        val bucket = Math.floorDiv(postedAtMillis, WINDOW_MILLIS)
        val desc = CategoryGuesser.normalize(description).take(MAX_DESC).trim()
        return "$bankName|$type|$amountCents|$desc|$bucket"
    }
}

/**
 * Memória curta (em RAM) de notificações já vistas, para descartar o repost da MESMA
 * notificação (apps de banco reapostam/atualizam com o mesmo sbn.key) antes de parser/dedup.
 * Resolve a virada de balde: o repost nunca chega a gerar chave nova.
 * Não guarda o texto, só o hash dele. Thread-safe.
 */
class RecentNotificationFilter(
    private val ttlMillis: Long = 5 * 60_000L,
    private val maxEntries: Int = 200,
) {
    private val seen = LinkedHashMap<String, Long>()

    /** true se (sbnKey + texto) já foi visto dentro do TTL; senão registra e devolve false. */
    @Synchronized
    fun isRepeat(sbnKey: String, title: String, text: String, nowMillis: Long): Boolean {
        val k = "$sbnKey|${(title + "\u0000" + text).hashCode()}"
        val it = seen.entries.iterator()
        while (it.hasNext()) { if (nowMillis - it.next().value > ttlMillis) it.remove() else break }
        val prev = seen[k]
        if (prev != null && nowMillis - prev <= ttlMillis) return true
        seen.remove(k)           // reinsere no fim para manter a ordem por horário
        seen[k] = nowMillis
        while (seen.size > maxEntries) { val e = seen.entries.iterator(); e.next(); e.remove() }
        return false
    }
}
