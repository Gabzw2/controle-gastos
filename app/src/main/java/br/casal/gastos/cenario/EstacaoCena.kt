package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.drawscope.DrawScope
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.PeriodoDia

/**
 * Camada sazonal de uma cena: junta o fade de troca ([fade]) e as 3 passagens de desenho que [drawMundo] chama na ordem
 * certa (fundo, meio, frente). Durante a troca desenha a estação que sai e a que entra, cada uma com sua intensidade.
 * O dragão (pé, em coordenadas do MUNDO) vem de [dragaoX]/[dragaoY]; NaN = sem dragão (nada é atenuado).
 */
class EstacaoCena(val fade: EstacaoFade = EstacaoFade()) {
    var dragaoX = Float.NaN
    var dragaoY = Float.NaN
    var olhaDireita = true

    /** Sopro frio do dragão (só aparece no Inverno). */
    var respiracao = true

    fun fundo(d: DrawScope, amb: Ambiente, cam: CameraCena, t: Float, ciclo: Float, reduzido: Boolean, periodo: PeriodoDia) {
        fade.anterior?.let { d.drawEstacaoFundo(it, amb, cam, t, reduzido, ciclo, periodo, fade.intensidadeAnterior) }
        d.drawEstacaoFundo(fade.atual, amb, cam, t, reduzido, ciclo, periodo, fade.intensidadeAtual)
    }

    fun meio(d: DrawScope, amb: Ambiente, cam: CameraCena, t: Float, ciclo: Float, reduzido: Boolean, periodo: PeriodoDia) {
        fade.anterior?.let { d.drawEstacaoMeio(it, amb, cam, t, reduzido, ciclo, periodo, fade.intensidadeAnterior) }
        d.drawEstacaoMeio(fade.atual, amb, cam, t, reduzido, ciclo, periodo, fade.intensidadeAtual)
    }

    fun frente(d: DrawScope, amb: Ambiente, cam: CameraCena, t: Float, ciclo: Float, reduzido: Boolean, periodo: PeriodoDia) {
        val dragao = if (dragaoX.isNaN() || dragaoY.isNaN()) null else Offset(dragaoX, dragaoY)
        fade.anterior?.let {
            d.drawEstacaoFrente(it, amb, cam, t, reduzido, ciclo, dragao, olhaDireita, respiracao, periodo, fade.intensidadeAnterior)
        }
        d.drawEstacaoFrente(fade.atual, amb, cam, t, reduzido, ciclo, dragao, olhaDireita, respiracao, periodo, fade.intensidadeAtual)
    }
}
