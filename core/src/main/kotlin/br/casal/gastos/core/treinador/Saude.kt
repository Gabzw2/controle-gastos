package br.casal.gastos.core.treinador

data class EntradaSaude(
    val rendaCents: Long,
    val gastosCents: Long,
    val dividaInicialCents: Long,
    val dividaAtualCents: Long,
    val reservaGuardadaCents: Long,
    val reservaAlvoCents: Long,
    val envelopesTotal: Int,
    val envelopesDentro: Int,
    val sequencia: Int,
)

data class IndiceSaude(
    val valor: Int,
    val faixa: FaixaSaude,
    val fluxo: Double,
    val dividas: Double,
    val reserva: Double,
    val envelopes: Double,
    val habito: Double,
)

object Saude {
    fun calcular(e: EntradaSaude): IndiceSaude {
        val fluxo = if (e.rendaCents <= 0) 15.0 else {
            val sobraPct = (e.rendaCents - e.gastosCents) * 100.0 / e.rendaCents
            (15.0 + sobraPct / 20.0 * 15.0).coerceIn(0.0, 30.0)
        }
        val dividas = if (e.dividaInicialCents <= 0) 25.0 else
            (5.0 + 20.0 * (1.0 - e.dividaAtualCents.toDouble() / e.dividaInicialCents)).coerceIn(5.0, 25.0)
        val reserva = if (e.reservaAlvoCents <= 0) 0.0 else
            15.0 * minOf(1.0, maxOf(0L, e.reservaGuardadaCents).toDouble() / e.reservaAlvoCents)
        val envelopes = if (e.envelopesTotal <= 0) 5.0 else 10.0 * e.envelopesDentro / e.envelopesTotal
        val habito = 20.0 * minOf(maxOf(0, e.sequencia), 14) / 14.0
        val soma = fluxo + dividas + reserva + envelopes + habito
        val valor = Math.floor(soma + 0.5 + 1e-9).toInt().coerceIn(0, 100)
        return IndiceSaude(valor, faixa(valor), fluxo, dividas, reserva, envelopes, habito)
    }

    fun faixa(valor: Int): FaixaSaude = when {
        valor >= 75 -> FaixaSaude.FLORESCENDO
        valor >= 50 -> FaixaSaude.EQUILIBRADO
        valor >= 25 -> FaixaSaude.CUIDANDO
        else -> FaixaSaude.RECOMECANDO
    }
}
