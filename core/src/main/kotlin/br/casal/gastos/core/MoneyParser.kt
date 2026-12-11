package br.casal.gastos.core

object MoneyParser {
    private val regex = Regex("""(-)?\s*R\$\s*(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{1,2}))?""")

    internal data class Match(val cents: Long, val range: IntRange)

    internal fun normalizeSpaces(text: String): String =
        text.replace(' ', ' ').replace(' ', ' ')

    /** Primeiro valor "R$" do texto, em centavos (sempre positivo). */
    fun parseCents(text: String): Long? = find(text)?.cents

    internal fun find(text: String): Match? {
        val m = regex.find(normalizeSpaces(text)) ?: return null
        val reais = m.groupValues[2].replace(".", "").toLongOrNull() ?: return null
        val cents = m.groupValues[3].padEnd(2, '0').ifEmpty { "00" }.toLong()
        return Match(reais * 100 + cents, m.range)
    }

    fun formatBRL(cents: Long): String {
        val neg = cents < 0
        val abs = kotlin.math.abs(cents)
        val reais = (abs / 100).toString().reversed().chunked(3).joinToString(".").reversed()
        val c = (abs % 100).toString().padStart(2, '0')
        return (if (neg) "-" else "") + "R$ $reais,$c"
    }
}
