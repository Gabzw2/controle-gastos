package br.casal.gastos.mascot

import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import kotlin.math.min

private val NO_LIFT: () -> Float = { 0f }

/**
 * Conveniência: desenha as 3 camadas da aura (chão, traseira e frontal) numa só Canvas, SEM sprite. Usada pelas
 * prévias da tela de escolha (e pelo [MascotView] antigo). O player de sprites usa [AuraFx] +
 * [drawAuraGround]/[drawAuraBack]/[drawAuraFront] diretamente, intercalando o sprite.
 *
 * Um único loop [withFrameNanos] por aura atualiza o [AuraFx] e só invalida o desenho (state de tempo lido dentro do
 * Canvas): sem recomposição por quadro.
 *
 * - [mood] regula intensidade e velocidade; [pulse] dá um clarão ao tocar/pular.
 * - [lift]: elevação do mascote em frações da altura do corpo (a traseira/frontal sobem junto).
 * - [compact]: card pequeno, com menos partículas e menos camadas.
 * - [active] = false pausa o loop. Com [reducedMotion] desenha um quadro estático e discreto, sem loop.
 * - [additive]: obsoleto (as cores já funcionam em tema claro e escuro); ignorado.
 * - [feet] / [bodyPx]: sobrescrevem o enquadramento padrão (pés a [DEFAULT_GROUND_FRACTION] da altura, corpo a
 *   [DEFAULT_BODY_FRACTION] do lado menor):
 *   recebem o tamanho do canvas e devolvem o ponto do chão e a altura do corpo em px.
 */
@Composable
fun MascotAuraLayer(
    aura: MascotAura,
    modifier: Modifier = Modifier,
    mood: MascotMood = MascotMood.NEUTRAL,
    pulse: AuraPulse? = null,
    lift: () -> Float = NO_LIFT,
    compact: Boolean = false,
    active: Boolean = true,
    @Suppress("UNUSED_PARAMETER") additive: Boolean? = null,
    reducedMotion: Boolean = rememberReducedMotion(),
    feet: ((Size) -> Offset)? = null,
    bodyPx: ((Size) -> Float)? = null,
) {
    if (aura.tipo == AuraTipo.NENHUMA) return
    val fx = remember(compact, reducedMotion) { AuraFx(aura, compact, reducedMotion, seed = 1) }
    val tick = remember { mutableLongStateOf(0L) }
    val bodyHolder = remember { FloatArray(1) } // altura do corpo (px) da última pintura: converte a elevação

    SideEffect {
        fx.aura = aura
        fx.mood = mood
    }

    val lifecycle = LocalLifecycleOwner.current.lifecycle
    LaunchedEffect(fx, active, reducedMotion, aura, mood, lifecycle) {
        if (reducedMotion) {
            fx.aura = aura
            fx.mood = mood
            fx.update(0f, 0f)
            tick.longValue = tick.longValue + 1
            return@LaunchedEffect
        }
        if (!active) return@LaunchedEffect
        // só anima com o app visível (STARTED): em segundo plano o laço de quadros fica suspenso
        lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            var last = 0L // zera ao voltar: o primeiro quadro não soma o tempo em que ficou parado
            while (true) {
                withFrameNanos { now ->
                    val dt = if (last == 0L) 0f else (now - last) / 1_000_000_000f
                    last = now
                    val p = pulse?.consume() ?: 0f
                    if (p > 0f) fx.pulse(p)
                    fx.update(dt, lift() * bodyHolder[0])
                    tick.longValue = now
                }
            }
        }
    }

    Canvas(modifier) {
        if (tick.longValue < 0L) return@Canvas // lê o state: é ele que invalida só o desenho
        bodyHolder[0] = drawAuraAll(fx, feet, bodyPx)
    }
}

private const val DEFAULT_GROUND_FRACTION = 0.86f
private const val DEFAULT_BODY_FRACTION = 0.72f

/** Enquadramento padrão e as 3 camadas em sequência. */
private fun DrawScope.drawAuraAll(fx: AuraFx, feetFn: ((Size) -> Offset)?, bodyFn: ((Size) -> Float)?): Float {
    val w = size.width
    val h = size.height
    if (w <= 1f || h <= 1f) return 0f
    val body = bodyFn?.invoke(size) ?: (min(w, h) * DEFAULT_BODY_FRACTION)
    val feet = feetFn?.invoke(size) ?: Offset(w / 2f, h * DEFAULT_GROUND_FRACTION)
    drawAuraGround(fx, feet, body)
    drawAuraBack(fx, feet, body)
    drawAuraFront(fx, feet, body)
    return body
}
