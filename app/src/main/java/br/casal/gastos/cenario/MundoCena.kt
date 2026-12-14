package br.casal.gastos.cenario

import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.setValue
import br.casal.gastos.mascot.PuppetPlacement

/**
 * Estado compartilhado do mundo entre o mascote (que anda/voa e manda) e as duas camadas de fundo/frente (que só lêem):
 * [camera] e [loco]. O mascote chama [quadro] uma vez por quadro depois de atualizar a locomoção e a câmera; as camadas
 * observam [rev] no desenho (invalida na hora certa, sem 1 quadro de atraso entre o dragão e o cenário).
 */
@Stable
class MundoCena {
    val camera = CameraCena()
    val loco = Locomocao()

    /** Incrementa a cada quadro em que algo mudou. */
    var rev by mutableIntStateOf(0)
        private set

    /** Estações (e quem mais precisar): hooks desenhados entre as camadas, em px de arte da JANELA. */
    var ganchoFundo: (androidx.compose.ui.graphics.drawscope.DrawScope.() -> Unit)? = null
    var ganchoFrente: (androidx.compose.ui.graphics.drawscope.DrawScope.() -> Unit)? = null

    /** Posição do dragão para a luz do ambiente. */
    fun posicaoLuz() = PosicaoNoMundo(loco.x, loco.altitude, camera.x)

    /** Onde o puppet pisa na janela da câmera neste instante. */
    fun placement(): PuppetPlacement = CenarioGeom.placement(camera, loco.x)

    fun quadro() { rev++ }
}
