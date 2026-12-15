package br.casal.gastos.core.treinador

import java.time.LocalDate
import java.time.YearMonth

enum class NivelEnvelope { OK, ATENCAO_80, CHEIO_100 }

data class EnvelopeStatus(
    val categoria: String,
    val limiteCents: Long,
    val gastoCents: Long,
    val pct: Int,
    val nivel: NivelEnvelope,
    val restanteCents: Long,
    val porDiaCents: Long,
)

/** [chave] = "2026-12|Mercado|80" (ou "|100"). */
data class AvisoEnvelope(val chave: String, val categoria: String, val nivel: NivelEnvelope)

object Envelopes {

    fun avaliar(limites: Map<String, Long>, gastosPorCategoria: Map<String, Long>, hoje: LocalDate): List<EnvelopeStatus> {
        val dias = hoje.lengthOfMonth() - hoje.dayOfMonth + 1
        return limites.filterValues { it > 0 }.map { (cat, limite) ->
            val gasto = maxOf(0L, gastosPorCategoria[cat] ?: 0L)
            val pct = (gasto * 100 / limite).coerceAtMost(Int.MAX_VALUE.toLong()).toInt()
            val nivel = when {
                pct >= 100 -> NivelEnvelope.CHEIO_100
                pct >= 80 -> NivelEnvelope.ATENCAO_80
                else -> NivelEnvelope.OK
            }
            val restante = limite - gasto
            EnvelopeStatus(cat, limite, gasto, pct, nivel, restante, maxOf(0L, restante) / dias)
        }.sortedWith(compareByDescending<EnvelopeStatus> { it.pct }.thenBy { it.categoria })
    }

    fun chave(mes: YearMonth, categoria: String, nivel: NivelEnvelope): String =
        "$mes|$categoria|" + if (nivel == NivelEnvelope.CHEIO_100) "100" else "80"

    /** Um aviso por (mês, categoria, nível); quem salta direto para 100 recebe só o de 100. */
    fun avisosNovos(status: List<EnvelopeStatus>, mes: YearMonth, jaAvisados: Set<String>): List<AvisoEnvelope> =
        status.mapNotNull { s ->
            if (s.nivel == NivelEnvelope.OK) return@mapNotNull null
            val k = chave(mes, s.categoria, s.nivel)
            if (k in jaAvisados) null else AvisoEnvelope(k, s.categoria, s.nivel)
        }

    /** Mantém só as chaves do mês (as de outros meses são limpas). */
    fun chavesDoMes(jaAvisados: Set<String>, mes: YearMonth): Set<String> =
        jaAvisados.filter { it.startsWith("$mes|") }.toSet()

    /** Envelopes de um mês fechado que sobraram (categoria, quanto sobrou). */
    fun sobras(statusMesFechado: List<EnvelopeStatus>): List<Pair<String, Long>> =
        statusMesFechado.filter { it.restanteCents > 0 }.map { it.categoria to it.restanteCents }
}
