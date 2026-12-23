package br.casal.gastos.cenario

import androidx.compose.animation.core.animate
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Spacer
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.draw.drawWithCache
import androidx.compose.ui.graphics.CompositingStrategy
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import br.casal.gastos.mascot.RitmoQuadros
import br.casal.gastos.mascot.rememberReducedMotion
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** Carrega a textura do fundo quando a cena muda (mascote, ambiente, período ou tema do app) e troca com um fade curto. */
@Composable
fun CarregarFundo(cena: CenaDoFundo, temaEscuro: Boolean) {
    val context = LocalContext.current
    val tema = cena.tema ?: return
    val ambiente = cena.ambiente
    val periodo = cena.periodo
    LaunchedEffect(tema, ambiente, periodo, temaEscuro) {
        val camadas = CenarioAssets.carregar(context, tema, ambiente) ?: return@LaunchedEffect
        val nova = withContext(Dispatchers.Default) { montarFundo(camadas, periodo, temaEscuro) }
        cena.anterior = cena.textura
        cena.mistura = 0f
        cena.textura = nova
        animate(0f, 1f, animationSpec = tween(450)) { v, _ -> cena.mistura = v }
        cena.anterior = null
    }
}

/** Continuação da cena atrás dos cartões. Ponha logo abaixo do palco, no tamanho da área de conteúdo. */
@Composable
fun FundoDoMundo(cena: CenaDoFundo, modifier: Modifier = Modifier) {
    val reduzido = rememberReducedMotion()
    // camada própria: redesenhar o fundo não redesenha os cartões
    Canvas(modifier.graphicsLayer { clip = true }) {
        cena.mundo.rev // a câmera segue o mascote: os dois lados da emenda andam juntos
        cena.anterior?.let { drawFundoAbaixo(it, cena.mundo.camera, cena.alturaPalco) }
        cena.textura?.let { drawFundoAbaixo(it, cena.mundo.camera, cena.alturaPalco, cena.mistura) }
    }
    ParticulasDoFundo(cena, reduzido, modifier)
}

@Composable
private fun ParticulasDoFundo(cena: CenaDoFundo, reduzido: Boolean, modifier: Modifier) {
    val def = CenarioCatalogo.def(cena.tema ?: return, cena.ambiente)
    var t by remember { mutableFloatStateOf(0f) }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    LaunchedEffect(reduzido, lifecycle) {
        if (reduzido) return@LaunchedEffect
        lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            while (true) withFrameNanos { ns ->
                if (RitmoQuadros.palco.desenhar(ns)) t = ((ns / 1_000_000_000.0) % CENARIO_CICLO_S).toFloat()
            }
        }
    }
    Spacer(
        modifier.graphicsLayer { clip = true }.drawWithCache {
            val alturaArte = size.height / (size.width / CenarioGeom.ARTE)
            val ems = emissoresDoFundo(def, alturaArte)
            onDrawBehind {
                if (cena.textura != null) drawParticulasFundo(ems, alturaArte, t, cena.rolado, reduzido, cena.mistura)
            }
        },
    )
}

/**
 * Faixa que tira o foco da arte no pé do palco ([noPalco] = true) ou que faz os cartões sumirem macio ao rolar para
 * baixo do palco (false, no topo da área de conteúdo). Só esta faixa pequena usa camada fora da tela.
 */
@Composable
fun FaixaEmenda(cena: CenaDoFundo, noPalco: Boolean, modifier: Modifier = Modifier) {
    Spacer(
        modifier.clipToBounds().graphicsLayer { compositingStrategy = CompositingStrategy.Offscreen }.drawWithCache {
            val pincel = pincelEmenda(size.height, descendo = noPalco)
            onDrawBehind {
                cena.mundo.rev
                val cam = cena.mundo.camera
                val h = cena.alturaPalco
                val ant = cena.anterior
                val tex = cena.textura
                if (noPalco) {
                    if (ant != null) drawFaixaEmenda(ant, cam, h)
                    if (tex != null) drawFaixaEmenda(tex, cam, h, cena.mistura)
                } else {
                    if (ant != null) drawFundoAbaixo(ant, cam, h)
                    if (tex != null) drawFundoAbaixo(tex, cam, h, cena.mistura)
                }
                if (noPalco && h > 0f) mascaraEmenda(pincel, alturaFaixa(cam.y, size.width, h, 18.dp.toPx(), size.height))
                else mascaraEmenda(pincel)
            }
        },
    )
}
