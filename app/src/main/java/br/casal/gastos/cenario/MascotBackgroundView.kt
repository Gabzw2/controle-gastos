package br.casal.gastos.cenario

import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.RitmoQuadros
import br.casal.gastos.mascot.rememberReducedMotion

/**
 * Mundo HD-2D animado do ambiente atrás do mascote: 5 camadas em paralaxe seguindo a câmera de [mundo], partículas e luzes
 * espalhadas pelo mundo e tingimento por período. Use duas vezes na mesma caixa (quadrada), com o mascote no meio:
 * `frente = false` por baixo (longe, fundo, chão, meio) e `frente = true` por cima (camada da frente e partículas
 * próximas da câmera). [mundo] é o mesmo objeto passado ao MascotView (o mascote anda e move a câmera; null = câmera
 * parada no canto esquerdo). Movimento reduzido do sistema = tudo parado.
 */
@Composable
fun MascotBackgroundView(
    ambiente: Ambiente,
    periodo: PeriodoDia,
    /** Tema da skin ativa ("<especie>_<skin>"); sem cenário próprio cai no piloto. */
    tema: String = TEMA_PADRAO,
    modifier: Modifier = Modifier,
    frente: Boolean = false,
    mundo: MundoCena? = null,
    /** Estação efetiva (já resolvida a partir de "Automático" + data). Trocar anima um fade de ~0,6 s. */
    estacao: Estacao = Estacao.PADRAO,
    reduzirMovimento: Boolean = rememberReducedMotion(),
) {
    val context = LocalContext.current
    val camadas by produceState<CenarioCamadas?>(initialValue = null, tema, ambiente) {
        value = CenarioAssets.carregar(context, tema, ambiente)
    }
    var t by remember { mutableFloatStateOf(0f) }
    val cameraParada = remember { CameraCena() }
    val cena = remember { EstacaoCena() }
    var revFade by remember { mutableIntStateOf(0) }
    // troca de estação: fade de ~0,6 s (na hora com movimento reduzido); a primeira vez entra direto
    cena.fade.alvo(estacao, imediato = reduzirMovimento || camadas == null)
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    // fora da vista (rolou para longe) o laço para, como o do mascote
    var visivel by remember { mutableStateOf(true) }
    val alturaTela = context.resources.displayMetrics.heightPixels
    LaunchedEffect(reduzirMovimento, lifecycle, visivel) {
        if (reduzirMovimento || !visivel) return@LaunchedEffect
        // só anima com o app visível (STARTED): em segundo plano o laço de quadros fica suspenso, sem gastar bateria/CPU
        lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            var ant = 0L
            while (true) {
                withFrameNanos { ns ->
                    if (!RitmoQuadros.palco.desenhar(ns)) return@withFrameNanos
                    // relógio global (mesmo valor para fundo e frente no mesmo quadro)
                    t = ((ns / 1_000_000_000.0) % CENARIO_CICLO_S).toFloat()
                    if (ant != 0L && cena.fade.atualizar((ns - ant) / 1e9f)) revFade++
                    ant = ns
                }
            }
        }
    }
    val def = CenarioCatalogo.def(tema, ambiente)
    val area = modifier.onGloballyPositioned { c ->
        val b = c.boundsInWindow()
        visivel = c.isAttached && b.bottom > 0f && b.top < alturaTela && b.width > 0f
    }
    Canvas(area.clipToBounds()) {
        mundo?.rev // o mascote avisa a cada quadro: câmera e dragão andam juntos
        revFade
        val cam = mundo?.camera ?: cameraParada
        if (mundo != null) {
            // pé do dragão no mundo (para a atenuação das partículas) e para onde ele olha (respiração fria)
            cena.dragaoX = mundo.loco.x
            cena.dragaoY = Mundo.Y_CHAO - mundo.loco.altitude
            cena.olhaDireita = !mundo.loco.esquerda
        } else { cena.dragaoX = Float.NaN; cena.dragaoY = Float.NaN }
        drawMundo(
            def, camadas, periodo, t, CENARIO_CICLO_S, cam, frente, reduzirMovimento,
            ganchoFundo = mundo?.ganchoFundo, ganchoFrente = mundo?.ganchoFrente, estacoes = cena,
        )
    }
}
