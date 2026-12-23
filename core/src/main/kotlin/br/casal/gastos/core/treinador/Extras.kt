package br.casal.gastos.core.treinador

import java.time.LocalDate
import java.time.YearMonth
import java.time.temporal.ChronoUnit

data class Previsao(val saldoPrevistoCents: Long, val gastoPrevistoCents: Long, val ritmoDiarioCents: Long)

object PrevisaoMes {
    const val DIA_MINIMO = 5

    /** null antes do dia 5. Ritmo = gasto variável por dia até hoje; projeta os dias depois de hoje + o reservado. */
    fun calcular(
        hoje: LocalDate,
        rendaCents: Long,
        gastosMesCents: Long,
        fixosPagosCents: Long,
        reservadoRestanteCents: Long,
    ): Previsao? {
        if (hoje.dayOfMonth < DIA_MINIMO) return null
        val ritmo = maxOf(0L, gastosMesCents - fixosPagosCents) / hoje.dayOfMonth
        val diasDepois = hoje.lengthOfMonth() - hoje.dayOfMonth
        val previsto = gastosMesCents + ritmo * diasDepois + reservadoRestanteCents
        return Previsao(rendaCents - previsto, previsto, ritmo)
    }
}

data class DiasSemGasto(val noMes: Int, val seguidos: Int, val ontem: Boolean)

object SemGasto {
    val CATEGORIAS_FIXAS = setOf("Moradia", "Assinaturas", "Dívidas", "Educação")

    /**
     * [gastoVariavelPorDia]: soma dos gastos fora de [CATEGORIAS_FIXAS] por dia. Só contam dias encerrados (até ontem)
     * a partir de [primeiroUso]; hoje nunca conta.
     */
    fun contar(gastoVariavelPorDia: Map<LocalDate, Long>, primeiroUso: LocalDate, hoje: LocalDate): DiasSemGasto {
        fun livre(d: LocalDate) = !d.isBefore(primeiroUso) && d.isBefore(hoje) && (gastoVariavelPorDia[d] ?: 0L) <= 0L
        val inicioMes = hoje.withDayOfMonth(1)
        var noMes = 0
        var d = maxOf(inicioMes, primeiroUso)
        while (d.isBefore(hoje)) {
            if (livre(d)) noMes++
            d = d.plusDays(1)
        }
        var seguidos = 0
        d = hoje.minusDays(1)
        while (livre(d)) {
            seguidos++
            d = d.minusDays(1)
        }
        return DiasSemGasto(noMes, seguidos, livre(hoje.minusDays(1)))
    }
}

data class ContaProxima(val id: String, val nome: String, val valorCents: Long, val vencimento: LocalDate, val diasAte: Int)

object ContasCalc {
    /** Dia [dia] em [mes]; dia que o mês não tem (31 em fevereiro) cai no último dia. */
    fun vencimentoEm(mes: YearMonth, dia: Int): LocalDate = mes.atDay(dia.coerceIn(1, mes.lengthOfMonth()))

    /**
     * Contas que vencem de hoje até [janelaDias] dias. A deste mês só aparece se não foi paga ([ContaReserva.pagaNoMes]);
     * se a deste mês já passou, olha a do mês seguinte. Conta atrasada não é cobrada (sem bronca).
     */
    fun proximas(contas: List<ContaReserva>, hoje: LocalDate, janelaDias: Int = 3): List<ContaProxima> {
        val mes = YearMonth.from(hoje)
        return contas.mapNotNull { c ->
            val desteMes = vencimentoEm(mes, c.diaVencimento)
            val venc = if (!desteMes.isBefore(hoje)) {
                if (c.pagaNoMes) return@mapNotNull null
                desteMes
            } else {
                if (c.pagaNoProximo) return@mapNotNull null
                vencimentoEm(mes.plusMonths(1), c.diaVencimento)
            }
            val dias = ChronoUnit.DAYS.between(hoje, venc).toInt()
            if (dias in 0..janelaDias) ContaProxima(c.id, c.nome, c.valorCents, venc, dias) else null
        }.sortedWith(compareBy<ContaProxima> { it.diasAte }.thenBy { it.nome })
    }
}

data class SemanaNumeros(
    val gastosCents: Long,
    val gastosSemanaAnteriorCents: Long,
    val topCategoria: String?,
    val topCategoriaCents: Long,
    val diasSemGasto: Int,
    val pagoDividasCents: Long,
    val guardadoCents: Long,
) {
    companion object {
        val VAZIA = SemanaNumeros(0, 0, null, 0, 0, 0, 0)
    }
}
