package br.casal.gastos.core

/**
 * Chave de deduplicação gravada no banco (índice único em dedupKey).
 *
 * Formato: banco|tipo|valor|descrição normalizada|t<postTime>.
 *  - O postTime exato deixa duas compras iguais virarem duas linhas e ainda barra a MESMA notificação
 *    vista de novo (varredura ao reconectar, mesmo depois de reiniciar).
 *  - Nada se funde sozinho: o que parecer repetido (inclusive o mesmo gasto nos dois celulares) a
 *    pessoa decide em Revisar ([PossivelRepetido]).
 *  - Até a v26 o último campo era um balde de 3 min; [chaveAntiga] acha o que ela gravou.
 */
object NotificationDedup {
    private const val BALDE_ANTIGO_MILLIS = 180_000L
    private const val MAX_DESC = 40

    /** Folga para dizer que uma linha gravada pela v26 é este mesmo aviso. */
    const val MESMO_AVISO_MILLIS = 20_000L

    fun key(
        bankName: String,
        amountCents: Long,
        type: TransactionType,
        postedAtMillis: Long,
        description: String = "",
    ): String {
        val desc = CategoryGuesser.normalize(description).take(MAX_DESC).trim()
        return "$bankName|$type|$amountCents|$desc|t$postedAtMillis"
    }

    /** Da chave nova: a chave que a v26 daria ao mesmo aviso, e o postTime; null se não for chave nova. */
    fun chaveAntiga(chave: String): Pair<String, Long>? {
        val ultimo = chave.substringAfterLast('|')
        if (!ultimo.startsWith("t")) return null
        val millis = ultimo.drop(1).toLongOrNull() ?: return null
        return "${chave.substringBeforeLast('|')}|${Math.floorDiv(millis, BALDE_ANTIGO_MILLIS)}" to millis
    }
}

/** NOVO segue; MESMO_AVISO é a notificação já vista (mesmo postTime); REPOSTADO é reenvio em poucos segundos. */
enum class Repost { NOVO, MESMO_AVISO, REPOSTADO }

/**
 * Memória curta (em RAM) de notificações já vistas, para descartar o repost da MESMA
 * notificação (apps de banco reapostam/atualizam com o mesmo sbn.key) antes de parser/dedup.
 * Depois da janela, o mesmo texto passa: pode ser outra compra igual, e a revisão pergunta.
 * Não guarda o texto, só o hash dele. Thread-safe.
 */
class RecentNotificationFilter(
    private val janelaMillis: Long = 20_000L,
    private val maxEntries: Int = 200,
) {
    private class Visto(val quando: Long, var postTime: Long)

    private val seen = LinkedHashMap<String, Visto>()

    @Synchronized
    fun avaliar(sbnKey: String, title: String, text: String, nowMillis: Long, postedAtMillis: Long = nowMillis): Repost {
        val k = "$sbnKey|${(title + "\u0000" + text).hashCode()}"
        val prev = seen[k]
        if (prev != null) {
            if (prev.postTime == postedAtMillis) return Repost.MESMO_AVISO
            if (nowMillis - prev.quando <= janelaMillis) {
                prev.postTime = postedAtMillis // a varredura vai ver este postTime
                return Repost.REPOSTADO
            }
        }
        seen.remove(k)           // reinsere no fim para manter a ordem por horário
        seen[k] = Visto(nowMillis, postedAtMillis)
        while (seen.size > maxEntries) { val e = seen.entries.iterator(); e.next(); e.remove() }
        return Repost.NOVO
    }

    fun isRepeat(sbnKey: String, title: String, text: String, nowMillis: Long, postedAtMillis: Long = nowMillis): Boolean =
        avaliar(sbnKey, title, text, nowMillis, postedAtMillis) != Repost.NOVO
}
