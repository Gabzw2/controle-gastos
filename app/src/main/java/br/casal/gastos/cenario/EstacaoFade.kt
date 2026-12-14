package br.casal.gastos.cenario

import br.casal.gastos.core.cenario.Estacao

/**
 * Troca de estação com fade (lógica PURA): ao mudar o alvo, a estação antiga some (intensidade 1 -> 0) enquanto a nova
 * aparece (0 -> 1) em [duracao] s. Durante a troca o desenho faz as duas passagens; fora dela, só uma.
 * [reduzido] (movimento reduzido) troca na hora.
 */
class EstacaoFade(inicial: Estacao = Estacao.PADRAO, private val duracao: Float = DURACAO_S) {
    /** Estação que está entrando (ou estável). */
    var atual: Estacao = inicial
        private set

    /** Estação que está saindo, ou null fora de uma troca. */
    var anterior: Estacao? = null
        private set

    /** 0..1: progresso da entrada de [atual]. */
    var k: Float = 1f
        private set

    /** Intensidade (0..1) de [atual]. */
    val intensidadeAtual: Float get() = suave(k)

    /** Intensidade (0..1) de [anterior] (0 se não há). */
    val intensidadeAnterior: Float get() = if (anterior == null) 0f else 1f - suave(k)

    val emTransicao: Boolean get() = anterior != null

    /** Define o alvo; igual ao atual não faz nada. Com [imediato] pula o fade. */
    fun alvo(nova: Estacao, imediato: Boolean = false) {
        if (nova == atual) return
        if (imediato || duracao <= 0f) { atual = nova; anterior = null; k = 1f; return }
        // trocar no meio de um fade: a que estava entrando passa a ser a que sai
        anterior = atual
        atual = nova
        k = 0f
    }

    /** Avança [dt] s. Devolve true se algo mudou (para invalidar o desenho). */
    fun atualizar(dt: Float): Boolean {
        if (anterior == null) return false
        k = (k + dt.coerceIn(0f, 0.1f) / duracao).coerceAtMost(1f)
        if (k >= 1f) anterior = null
        return true
    }

    private fun suave(x: Float): Float { val u = x.coerceIn(0f, 1f); return u * u * (3f - 2f * u) }

    companion object {
        const val DURACAO_S = 0.6f
    }
}
