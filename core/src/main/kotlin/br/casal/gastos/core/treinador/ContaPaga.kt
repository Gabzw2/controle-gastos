package br.casal.gastos.core.treinador

import java.time.YearMonth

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

    fun txIdDe(pagaMes: String?): String? = pagaMes?.substringAfter(SEP, "")?.takeIf { it.startsWith(TX) }?.removePrefix(TX)
        ?.takeIf { it.isNotBlank() }

    fun declaradaLancada(pagaMes: String?): Boolean = pagaMes?.substringAfter(SEP, "") == LANCADO

    /**
     * true quando a conta está paga em [mes] sem lançamento que a represente: nem declarada como lançada, nem com
     * lançamento vinculado ainda existente em [txIds].
     */
    fun semLancamento(pagaMes: String?, mes: YearMonth, txIds: Set<String>): Boolean {
        if (!pagaEm(pagaMes, mes) || declaradaLancada(pagaMes)) return false
        val tx = txIdDe(pagaMes) ?: return true
        return tx !in txIds
    }
}
