package br.casal.gastos.core.treinador

import java.time.DayOfWeek
import java.time.LocalDateTime

/** 0-5, 6-11, 12-17, 18-23. */
enum class FaixaHorario {
    MADRUGADA, MANHA, TARDE, NOITE;

    companion object {
        fun de(hora: Int): FaixaHorario = when (hora) {
            in 0..5 -> MADRUGADA
            in 6..11 -> MANHA
            in 12..17 -> TARDE
            else -> NOITE
        }
    }
}

data class GastoMarcado(
    val centavos: Long,
    val quando: LocalDateTime,
    val categoria: String,
    val motivo: Motivo,
    /** Fonte NOTIFICATION, ou |createdAt - occurredAt| < 6 h. */
    val horaConfiavel: Boolean,
)

data class Gatilhos(
    val totalCents: Long,
    val impulsoCents: Long,
    val pctImpulso: Int,
    val porDiaSemana: Map<DayOfWeek, Long>,
    val porFaixa: Map<FaixaHorario, Long>,
    val porCategoria: List<Pair<String, Long>>,
    val principal: GatilhoPrincipal?,
    val amostraSuficiente: Boolean,
)

data class GatilhoPrincipal(val dia: DayOfWeek?, val faixa: FaixaHorario?, val categoria: String?)

data class PerguntaMotivo(val txId: String, val centavos: Long, val descricao: String)

object GatilhosCalc {
    const val AMOSTRA_MINIMA = 5
    const val CONCENTRACAO_PCT = 40L

    /** Janela de horas em que a hora de um lançamento manual ainda é confiável. */
    const val JANELA_HORA_CONFIAVEL_MS = 6L * 60 * 60 * 1000

    fun horaConfiavel(veioDeNotificacao: Boolean, createdAtMillis: Long, occurredAtMillis: Long): Boolean =
        veioDeNotificacao || kotlin.math.abs(createdAtMillis - occurredAtMillis) < JANELA_HORA_CONFIAVEL_MS

    fun calcular(gastos: List<GastoMarcado>): Gatilhos {
        val total = gastos.sumOf { it.centavos }
        val impulsos = gastos.filter { it.motivo == Motivo.IMPULSO }
        val impulso = impulsos.sumOf { it.centavos }
        val porDia = impulsos.groupBy { it.quando.dayOfWeek }.mapValues { (_, l) -> l.sumOf { it.centavos } }
        val porFaixa = impulsos.filter { it.horaConfiavel }
            .groupBy { FaixaHorario.de(it.quando.hour) }.mapValues { (_, l) -> l.sumOf { it.centavos } }
        val porCategoria = impulsos.groupBy { it.categoria }
            .map { (c, l) -> c to l.sumOf { it.centavos } }
            .sortedWith(compareByDescending<Pair<String, Long>> { it.second }.thenBy { it.first })
        val pct = if (total > 0) (impulso * 100 / total).toInt() else 0

        fun <K> dominante(m: Map<K, Long>): K? {
            if (impulso <= 0) return null
            val top = m.maxByOrNull { it.value } ?: return null
            return if (top.value * 100 >= CONCENTRACAO_PCT * impulso) top.key else null
        }
        val dia = dominante(porDia)
        val faixa = dominante(porFaixa)
        val cat = dominante(porCategoria.toMap())
        val principal = if (dia == null && faixa == null && cat == null) null else GatilhoPrincipal(dia, faixa, cat)
        return Gatilhos(total, impulso, pct, porDia, porFaixa, porCategoria, principal, impulsos.size >= AMOSTRA_MINIMA)
    }
}
