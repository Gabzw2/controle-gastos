package br.casal.gastos.core.treinador.falas

import java.time.YearMonth

/** Formatação curta usada nas falas (balão pequeno): sem centavos quando o valor é redondo. */
object Texto {
    /** "R$ 28,23"; redondo perde os centavos ("R$ 3.200"). Negativo vira valor absoluto: as falas nunca mostram sinal. */
    fun reais(centavos: Long): String {
        val abs = if (centavos == Long.MIN_VALUE) Long.MAX_VALUE else kotlin.math.abs(centavos)
        val inteiro = (abs / 100).toString().reversed().chunked(3).joinToString(".").reversed()
        val c = abs % 100
        return if (c == 0L) "R$ $inteiro" else "R$ $inteiro,${c.toString().padStart(2, '0')}"
    }

    private val MESES = arrayOf("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")

    /** "mar/2028". */
    fun mesAno(m: YearMonth): String = "${MESES[m.monthValue - 1]}/${m.year}"

    /** Nome curto para caber no balão. */
    fun curto(texto: String, max: Int = 24): String {
        val t = texto.trim().replace(Regex("\\s+"), " ")
        return if (t.length <= max) t else t.take(max - 1).trimEnd() + "…"
    }

    fun dias(n: Int): String = if (n == 1) "1 dia" else "$n dias"
}
