package br.casal.gastos.core.treinador.falas

/**
 * Números da semana para o resumo de domingo (primitivos; o worker monta a partir do Painel).
 * [envelopeMaisApertado] = (categoria, pct); [contaDaSemana] = (nome, valorCents) da próxima conta fixa nos 7 dias.
 */
data class EntradaResumo(
    val gastosCents: Long,
    val gastosSemanaAnteriorCents: Long,
    val diasSemGasto: Int,
    val sequencia: Int,
    val pagoDividasCents: Long,
    val guardadoCents: Long,
    val podeGastarPorDiaCents: Long,
    val ultimoDiaDoMes: Int,
    val topCategoria: String? = null,
    val topCategoriaCents: Long = 0,
    val envelopeMaisApertado: Pair<String, Int>? = null,
    val gatilho: String? = null,
    val contaDaSemana: Pair<String, Long>? = null,
)

/** [frases] sempre com 3 itens: números, uma vitória, o que vem. */
data class TextoResumo(val titulo: String, val frases: List<String>, val sugestao: String)

object ResumoSemanal {

    fun montar(s: EntradaResumo): TextoResumo {
        val f1 = numeros(s)
        val f2 = vitoria(s)
        val f3 = if (s.podeGastarPorDiaCents > 0) {
            "Dá ${Texto.reais(s.podeGastarPorDiaCents)} por dia até o dia ${s.ultimoDiaDoMes}"
        } else {
            "Esta semana o foco é o essencial, e eu te mostro o caminho 🌱"
        }
        return TextoResumo("Sua semana", listOf(f1, f2, f3), sugestao(s))
    }

    private fun numeros(s: EntradaResumo): String {
        val g = s.gastosCents
        val a = s.gastosSemanaAnteriorCents
        return when {
            g <= 0L && a <= 0L -> "Semana tranquila: nenhum gasto anotado"
            a <= 0L -> "Foram ${Texto.reais(g)} na semana"
            g < a -> "Foram ${Texto.reais(g)} na semana, ${Texto.reais(a - g)} a menos que na anterior"
            g > a -> "Foram ${Texto.reais(g)} na semana, ${Texto.reais(g - a)} a mais que na anterior"
            else -> "Foram ${Texto.reais(g)} na semana, o mesmo que na anterior"
        }
    }

    /** Sempre existe uma vitória: no pior caso, "você apareceu". */
    private fun vitoria(s: EntradaResumo): String = when {
        s.pagoDividasCents > 0 -> "Vocês pagaram ${Texto.reais(s.pagoDividasCents)} de dívidas 💪"
        s.guardadoCents > 0 -> "${Texto.reais(s.guardadoCents)} foram para as metas 🐷"
        s.diasSemGasto > 0 -> "${if (s.diasSemGasto == 1) "1 dia" else "${s.diasSemGasto} dias"} sem gasto 🎉"
        s.sequencia > 0 -> "Sequência de ${Texto.dias(s.sequencia)} de check-in 🔥"
        else -> "Você apareceu por aqui, e isso já conta 🌱"
    }

    private fun sugestao(s: EntradaResumo): String {
        val env = s.envelopeMaisApertado
        return when {
            env != null && env.second >= 80 -> "Que tal dar uma olhada no envelope de ${env.first}? Ele está em ${env.second}%"
            s.gatilho != null -> "Que tal combinar um valor para ${s.gatilho.replaceFirstChar { it.lowercase() }}?"
            s.contaDaSemana != null ->
                "A conta de ${Texto.curto(s.contaDaSemana.first)} (${Texto.reais(s.contaDaSemana.second)}) vence esta semana"
            else -> "Que tal guardar R$ 10 na reserva esta semana?"
        }
    }
}
