package br.casal.gastos.core.treinador

import java.time.LocalDate
import java.time.YearMonth
import java.time.temporal.ChronoUnit
import kotlin.math.abs

/** Mês sugerido para o "Já paguei"; [outro] != null quando há dúvida (perto da virada). */
data class EscolhaMes(val mes: YearMonth, val outro: YearMonth?)

/**
 * Formato do campo pagaMes da conta fixa (texto sincronizado, sem coluna nova):
 * - "2026-12": paga no mês sem lançamento que a represente ("Já paguei" rápido). O valor saiu do bolso mas não está
 *   nos gastos, então conta como pago/guardado no mês (senão o "pode gastar" incharia).
 * - "2026-12|lancado": o usuário disse que o pagamento já foi lançado (já está nos gastos).
 * - "2026-12|tx:<id>": o app criou o lançamento vinculado <id>.
 */
object ContaPaga {
    private const val SEP = "|"
    const val LANCADO = "lancado"
    private const val TX = "tx:"

    fun marca(mes: YearMonth, txId: String? = null, jaLancado: Boolean = false): String = when {
        txId != null -> "$mes$SEP$TX$txId"
        jaLancado -> "$mes$SEP$LANCADO"
        else -> mes.toString()
    }

    /** "2026-12" de qualquer forma do campo (null = não paga). */
    fun mesDe(pagaMes: String?): String? = pagaMes?.substringBefore(SEP)?.takeIf { it.isNotBlank() }

    fun pagaEm(pagaMes: String?, mes: YearMonth): Boolean = mesDe(pagaMes) == mes.toString()

    /** O campo guarda só o último mês pago: esse mês e os anteriores contam como quitados. */
    fun quitada(pagaMes: String?, mes: YearMonth): Boolean = mesDe(pagaMes)?.let { it >= mes.toString() } == true

    /** Quantos dias antes ou depois do vencimento o mês vizinho ainda é candidato. */
    const val JANELA_VIRADA_DIAS = 10L

    /** Mês do vencimento mais próximo de [hoje] ainda não pago (o do mês corrente sempre concorre). */
    fun mesParaPagar(hoje: LocalDate, diaVencimento: Int, pagaMes: String?): EscolhaMes {
        val atual = YearMonth.from(hoje)
        fun distancia(m: YearMonth) = abs(ChronoUnit.DAYS.between(hoje, ContasCalc.vencimentoEm(m, diaVencimento)))
        val candidatos = listOf(atual.minusMonths(1), atual, atual.plusMonths(1))
            .filter { !quitada(pagaMes, it) && (it == atual || distancia(it) <= JANELA_VIRADA_DIAS) }
            .sortedBy(::distancia)
        val mes = candidatos.firstOrNull()
            ?: generateSequence(atual) { it.plusMonths(1) }.first { !quitada(pagaMes, it) }
        return EscolhaMes(mes, candidatos.getOrNull(1))
    }

    /** Id e dedupKey do "Lançar como gasto": iguais nos dois celulares, então viram o mesmo documento. */
    fun lancamentoId(contaId: String, mes: YearMonth): String = "conta-${contaId.take(50)}-$mes"
    fun lancamentoChave(contaId: String, mes: YearMonth): String = "conta|$contaId|$mes"

    fun txIdDe(pagaMes: String?): String? = pagaMes?.substringAfter(SEP, "")?.takeIf { it.startsWith(TX) }?.removePrefix(TX)
        ?.takeIf { it.isNotBlank() }

    fun declaradaLancada(pagaMes: String?): Boolean = pagaMes?.substringAfter(SEP, "") == LANCADO

    /**
     * true quando a conta está quitada em [mes] sem lançamento que a represente: nem declarada como lançada, nem com
     * lançamento vinculado ainda existente em [txIds].
     */
    fun semLancamento(pagaMes: String?, mes: YearMonth, txIds: Set<String>): Boolean {
        // pagar o mês seguinte adiantado também tira o dinheiro deste mês
        if (!quitada(pagaMes, mes) || declaradaLancada(pagaMes)) return false
        val tx = txIdDe(pagaMes) ?: return true
        return tx !in txIds
    }
}
