package br.casal.gastos.core.treinador

import java.time.LocalDate

data class EntradaPodeGastar(
    val hoje: LocalDate,
    val rendaMensalCents: Long,
    val ganhosMesCents: Long,
    val gastosMesCents: Long,
    val gastosHojeCents: Long,
    val guardadoMesCents: Long,
    val reservadoRestanteCents: Long,
)

enum class EstadoPodeGastar { SEM_DADOS, FOLGA, JUSTO, ZERADO }

data class PodeGastar(
    val hojeCents: Long,
    val porDiaCents: Long,
    val amanhaCents: Long,
    val disponivelMesCents: Long,
    val diasRestantes: Int,
    val estado: EstadoPodeGastar,
)

object PodeGastarHoje {
    /** Abaixo disso por dia o estado é JUSTO. */
    const val LIMIAR_JUSTO_CENTS = 2000L

    fun calcular(e: EntradaPodeGastar): PodeGastar {
        val renda = maxOf(e.rendaMensalCents, e.ganhosMesCents)
        val disponivel = renda - e.gastosMesCents - e.guardadoMesCents - e.reservadoRestanteCents
        val dias = e.hoje.lengthOfMonth() - e.hoje.dayOfMonth + 1
        // orçamento do dia fixado no começo do dia: soma de volta o que já saiu hoje
        val porDia = maxOf(0L, disponivel + e.gastosHojeCents) / dias
        val hoje = maxOf(0L, porDia - e.gastosHojeCents)
        // no último dia do mês, "amanhã" já é o mês seguinte: renda configurada dividida pelos dias dele
        // (sem renda configurada, 0 e a tela omite a linha)
        val amanha = if (dias <= 1) {
            maxOf(0L, e.rendaMensalCents) / e.hoje.plusDays(1).lengthOfMonth()
        } else {
            maxOf(0L, disponivel) / (dias - 1)
        }
        val estado = when {
            renda == 0L && e.gastosMesCents == 0L -> EstadoPodeGastar.SEM_DADOS
            hoje == 0L -> EstadoPodeGastar.ZERADO
            porDia < LIMIAR_JUSTO_CENTS -> EstadoPodeGastar.JUSTO
            else -> EstadoPodeGastar.FOLGA
        }
        return PodeGastar(hoje, porDia, amanha, disponivel, dias, estado)
    }

    /** O que ainda vai sair no mês: contas não pagas + parcelas/extra das dívidas + aportes das metas (só o que falta). */
    fun reservado(contas: List<ContaReserva>, dividas: List<DividaReserva>, metas: List<MetaReserva>): Long {
        val c = contas.filter { !it.pagaNoMes }.sumOf { maxOf(0L, it.valorCents) }
        val d = dividas.sumOf { maxOf(0L, it.parcelaMinCents + it.extraCents - it.pagoNoMesCents) }
        val m = metas.sumOf { maxOf(0L, it.aporteMensalCents - it.depositadoNoMesCents) }
        return c + d + m
    }
}
