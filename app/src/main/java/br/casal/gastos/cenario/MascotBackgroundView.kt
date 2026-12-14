package br.casal.gastos.cenario

import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.rememberReducedMotion

/**
 * Inclinação/arrasto opcional do parallax (-1..1 por eixo). Compartilhado entre o fundo e a frente para as
 * camadas andarem juntas. Alimentado por [cenarioArrasto] (toque/arrasto) ou por um sensor, se quiserem.
 */
@Stable
class CenarioParallax {
    var alvo by mutableStateOf(Offset.Zero)
}

/** Observa o arrasto SEM consumir os eventos (o mascote e os botões continuam recebendo toques). */
fun Modifier.cenarioArrasto(parallax: CenarioParallax): Modifier = pointerInput(parallax) {
    awaitPointerEventScope {
        while (true) {
            val ev = awaitPointerEvent(PointerEventPass.Initial)
            val ch = ev.changes.firstOrNull { it.pressed }
            parallax.alvo = if (ch == null || size.width == 0 || size.height == 0) {
                Offset.Zero
            } else {
                Offset(
                    ((ch.position.x / size.width - 0.5f) * 2f).coerceIn(-1f, 1f),
                    ((ch.position.y / size.height - 0.5f) * 2f).coerceIn(-1f, 1f),
                )
            }
        }
    }
}

/**
 * Cenário HD-2D animado do ambiente atrás do mascote (camadas em paralaxe sutil, partículas ambientais e tingimento
 * por período). Use duas vezes na mesma caixa, com o mascote no meio: `frente = false` por baixo (bg, chão, meio) e
 * `frente = true` por cima (camada da frente e partículas próximas da câmera). Movimento reduzido do sistema = tudo parado.
 */
@Composable
fun MascotBackgroundView(
    ambiente: Ambiente,
    periodo: PeriodoDia,
    modifier: Modifier = Modifier,
    frente: Boolean = false,
    parallax: CenarioParallax? = null,
    reduzirMovimento: Boolean = rememberReducedMotion(),
) {
    val context = LocalContext.current
    val camadas by produceState<CenarioCamadas?>(initialValue = null, ambiente) {
        value = CenarioAssets.carregar(context, ambiente)
    }
    var t by remember { mutableFloatStateOf(0f) }
    var suave by remember { mutableStateOf(Offset.Zero) }
    LaunchedEffect(reduzirMovimento) {
        if (reduzirMovimento) return@LaunchedEffect
        var ultimo = 0L
        while (true) {
            withFrameNanos { ns ->
                // relógio global (mesmo valor para fundo e frente no mesmo quadro)
                t = ((ns / 1_000_000_000.0) % CENARIO_CICLO_S).toFloat()
                val dt = if (ultimo == 0L) 0.016f else ((ns - ultimo) / 1e9f).coerceIn(0f, 0.1f)
                ultimo = ns
                val alvo = parallax?.alvo ?: Offset.Zero
                suave += (alvo - suave) * (1f - kotlin.math.exp(-6f * dt))
            }
        }
    }
    val def = CenarioCatalogo.def(ambiente)
    Canvas(modifier.clipToBounds()) {
        drawCenario(def, camadas, periodo, t, CENARIO_CICLO_S, suave, frente, 1f, reduzirMovimento)
    }
}
