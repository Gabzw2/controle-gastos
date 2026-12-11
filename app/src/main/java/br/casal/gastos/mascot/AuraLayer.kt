package br.casal.gastos.mascot

import androidx.compose.foundation.Canvas
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.luminance
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

private val NO_LIFT: () -> Float = { 0f }

/**
 * Aura do mascote desenhada em Canvas do Compose ATRÁS do Scene 3D (o SurfaceView do SceneView fica por cima,
 * com fundo transparente). Um único loop [withFrameNanos] por aura atualiza [AuraSim] e só invalida o desenho
 * (state de tempo lido dentro do Canvas): sem recomposição por quadro, sem alocação por partícula.
 *
 * - [mood] regula intensidade e velocidade (HAPPY mais forte e rápida; SAD mais fraca e lenta).
 * - [pulse]: chame `pulse.trigger()` ao tocar/pular para dar um clarão.
 * - [lift]: elevação do mascote em unidades do mundo (a aura sobe junto, em parte).
 * - [compact]: versão menor (cartão do Resumo), com menos partículas.
 * - [active] = false pausa o loop (mascote fora da tela).
 * - [additive]: null = automático (aditivo/BlendMode.Plus no tema escuro; no tema claro Plus some no fundo claro,
 *   então usa SrcOver com tons mais fechados).
 * - Com [reducedMotion] (animações do sistema desligadas) desenha um quadro estático, sem loop.
 *
 * Centro e tamanho vêm do [MascotStage] (mesmo enquadramento da sombra de contato do [MascotView]).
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
    additive: Boolean? = null,
    reducedMotion: Boolean = rememberReducedMotion(),
) {
    if (aura.tipo == AuraTipo.NENHUMA) return
    val useAdditive = additive ?: (MaterialTheme.colorScheme.surface.luminance() < 0.5f)
    AuraCanvas(aura, modifier, mood, pulse, lift, compact, active, useAdditive, reducedMotion)
}

@Composable
private fun AuraCanvas(
    aura: MascotAura,
    modifier: Modifier,
    mood: MascotMood,
    pulse: AuraPulse?,
    lift: () -> Float,
    compact: Boolean,
    active: Boolean,
    additive: Boolean,
    reducedMotion: Boolean,
) {
    val capacity = if (compact) 24 else AURA_MAX_PARTICLES
    val sim = remember(aura.tipo, capacity, reducedMotion) {
        AuraSim(aura.tipo, capacity, seed = aura.tipo.ordinal * 31 + 7)
            .also { it.settle(AuraDynamics.forMood(mood), freezeBolts = reducedMotion) }
    }
    val path = remember { Path() }
    val tick = remember { mutableLongStateOf(0L) }

    LaunchedEffect(sim, active, reducedMotion, mood) {
        val dyn = AuraDynamics.forMood(mood)
        if (reducedMotion) {
            sim.settle(dyn, freezeBolts = true)
            tick.longValue = tick.longValue + 1
            return@LaunchedEffect
        }
        if (!active) return@LaunchedEffect
        sim.setTargets(dyn)
        var last = 0L
        while (true) {
            withFrameNanos { now ->
                val dt = if (last == 0L) 0f else (now - last) / 1_000_000_000f
                last = now
                val p = pulse?.consume() ?: 0f
                if (p > 0f) sim.triggerPulse(p)
                sim.update(dt)
                tick.longValue = now
            }
        }
    }

    Canvas(modifier) {
        if (tick.longValue < 0L) return@Canvas // lê o state: é ele que invalida só o desenho
        drawAura(sim, aura.cor, additive, lift(), path)
    }
}

// ---------------------------------------------------------------------------------------------- cores

private fun lum(argb: Int): Float =
    (0.299f * AuraColors.red(argb) + 0.587f * AuraColors.green(argb) + 0.114f * AuraColors.blue(argb)) / 255f

/** Cor do corpo da aura: a principal; no tema claro, cores quase brancas usam a de borda para aparecer. */
private fun bodyArgb(cor: AuraCor, t: Float, ph: Float, additive: Boolean): Int {
    val m = cor.mainAt(t, ph)
    return if (!additive && lum(m) > 0.8f) cor.edgeAt(t, ph) else m
}

/** Cor do "núcleo quente": a de brilho no modo aditivo; senão igual ao corpo. */
private fun hotArgb(cor: AuraCor, t: Float, ph: Float, additive: Boolean): Int =
    if (additive && !cor.dark) cor.glowAt(t, ph) else bodyArgb(cor, t, ph, additive)

// ---------------------------------------------------------------------------------------------- desenho

private fun DrawScope.glowDot(x: Float, y: Float, rad: Float, argb: Int, alpha: Float, bm: BlendMode) {
    if (rad < 0.5f || alpha <= 0.01f) return
    val c = Color(argb)
    val ctr = Offset(x, y)
    drawCircle(color = c, radius = rad, center = ctr, alpha = (alpha * 0.22f).coerceAtMost(1f), blendMode = bm)
    drawCircle(color = c, radius = rad * 0.6f, center = ctr, alpha = (alpha * 0.38f).coerceAtMost(1f), blendMode = bm)
    drawCircle(color = c, radius = rad * 0.28f, center = ctr, alpha = (alpha * 0.85f).coerceAtMost(1f), blendMode = bm)
}

private fun DrawScope.flame(
    path: Path, bx: Float, by: Float, w: Float, h: Float, lean: Float,
    argb: Int, alpha: Float, bm: BlendMode,
) {
    val tx = bx + lean
    path.rewind()
    path.moveTo(tx, by - h)
    path.cubicTo(bx + w * 0.25f + lean * 0.5f, by - h * 0.55f, bx + w, by - h * 0.25f, bx, by)
    path.cubicTo(bx - w, by - h * 0.25f, bx - w * 0.25f + lean * 0.5f, by - h * 0.55f, tx, by - h)
    path.close()
    drawPath(path = path, color = Color(argb), alpha = alpha.coerceIn(0f, 1f), blendMode = bm)
}

/** Estrela de 4 pontas (8 vértices) centrada em (x, y). */
private fun DrawScope.star4(path: Path, x: Float, y: Float, s: Float, rot: Float, argb: Int, alpha: Float, bm: BlendMode) {
    path.rewind()
    for (k in 0 until 8) {
        val a = rot + k * (Math.PI.toFloat() / 4f)
        val rr = if (k % 2 == 0) s else s * 0.38f
        val px = x + cos(a) * rr
        val py = y + sin(a) * rr
        if (k == 0) path.moveTo(px, py) else path.lineTo(px, py)
    }
    path.close()
    drawPath(path = path, color = Color(argb), alpha = alpha.coerceIn(0f, 1f), blendMode = bm)
}

private fun DrawScope.drawAura(sim: AuraSim, cor: AuraCor, additive: Boolean, liftWorld: Float, path: Path) {
    val w = size.width
    val h = size.height
    if (w <= 1f || h <= 1f) return
    // Enquadramento (mesma conta da sombra de contato): px por unidade do mundo, centro do corpo e raio da aura.
    val unit = min(w, h) / MascotStage.visibleHeight
    val r = 0.5f * MascotStage.MODEL_SIZE * unit / AURA_HEAD_Y
    val cx = w / 2f
    val groundY = h * MascotStage.groundScreenFraction()
    val cy = groundY - 0.5f * MascotStage.MODEL_SIZE * unit - liftWorld * unit * 0.8f

    val t = sim.time
    val pulse = sim.pulse
    val inten = sim.intensity * (1f + 0.5f * min(1f, pulse))
    val aMul = (if (additive) 1f else 1.3f) * inten
    val bmGlow = if (additive) BlendMode.Plus else BlendMode.SrcOver
    val bmBody = if (cor.dark) BlendMode.SrcOver else bmGlow
    val bmRim = if (cor.dark && !additive) BlendMode.SrcOver else bmGlow

    val body = bodyArgb(cor, t, 0f, additive)
    val hot = hotArgb(cor, t, 0f, additive)
    val rim = cor.edgeAt(t, 0f)
    val breath = 0.5f + 0.5f * sin(t * SIM_TAU / 2.8f)

    // ---- halo base (principal no BRILHO; discreto nos demais)
    val main = sim.tipo == AuraTipo.BRILHO
    val haloK = if (main) 1f else 0.5f
    val haloR = r * (0.92f + 0.07f * breath + 0.18f * min(1f, pulse))
    val haloA = ((0.34f + 0.16f * breath) * aMul * haloK).coerceIn(0f, 1f)
    val coreC = if (cor.dark) Color(body) else Color(hot)
    val brush = Brush.radialGradient(
        colors = listOf(
            coreC.copy(alpha = haloA),
            Color(body).copy(alpha = haloA * 0.55f),
            Color.Transparent,
        ),
        center = Offset(cx, cy),
        radius = haloR,
    )
    if (sim.tipo == AuraTipo.CHAMA) {
        // "aura de super guerreiro": halo alto e estreito subindo atrás do mascote
        scale(scaleX = 0.8f, scaleY = 1.3f, pivot = Offset(cx, cy)) {
            drawCircle(brush = brush, radius = haloR, center = Offset(cx, cy), blendMode = bmBody)
        }
    } else {
        drawCircle(brush = brush, radius = haloR, center = Offset(cx, cy), blendMode = bmBody)
    }
    if (main) {
        drawCircle(
            color = Color(rim),
            radius = haloR * 0.86f,
            center = Offset(cx, cy),
            alpha = (0.30f * aMul * (0.7f + 0.3f * breath)).coerceIn(0f, 1f),
            style = Stroke(width = r * 0.02f),
            blendMode = bmRim,
        )
    }

    // ---- anel do pulso (toque/pulo)
    if (pulse > 0.03f) {
        val p = min(1f, pulse)
        drawCircle(
            color = Color(rim),
            radius = r * (0.75f + 0.5f * (1f - p)),
            center = Offset(cx, cy),
            alpha = (p * 0.55f).coerceIn(0f, 1f),
            style = Stroke(width = r * 0.025f),
            blendMode = bmRim,
        )
    }

    val pool = sim.pool
    when (sim.tipo) {
        AuraTipo.CHAMA -> for (i in 0 until pool.capacity) {
            if (!pool.alive[i]) continue
            val u = pool.age[i] / pool.life[i]
            val env = sim.envelope(i)
            val ph = pool.seed[i]
            val fw = pool.size[i] * r * (1f - 0.7f * u)
            val fh = fw * 3.4f * (1f - 0.2f * u)
            val bx = cx + sim.px(i) * r
            val by = cy - sim.py(i) * r
            val lean = pool.vx[i] * r * 0.6f
            flame(path, bx, by, fw, fh, lean, bodyArgb(cor, t, ph, additive), env * 0.55f * aMul, bmBody)
            flame(path, bx, by - fh * 0.04f, fw * 0.55f, fh * 0.62f, lean * 0.6f, hotArgb(cor, t, ph, additive), env * 0.75f * aMul, bmGlow)
        }

        AuraTipo.FAISCAS -> for (i in 0 until pool.capacity) {
            if (!pool.alive[i]) continue
            val ph = pool.seed[i]
            val s = max(0f, sin(t * 8f + ph * SIM_TAU))
            val b = 0.25f + 0.75f * s * s
            val a = sim.envelope(i) * b * aMul
            val x = cx + sim.px(i) * r
            val y = cy - sim.py(i) * r
            val rad = pool.size[i] * r * (1f + 0.5f * b)
            glowDot(x, y, rad * 2.2f, hotArgb(cor, t, ph, additive), a, bmGlow)
            if (additive && b > 0.7f) drawCircle(Color.White, rad * 0.45f, Offset(x, y), alpha = (a * 0.8f).coerceIn(0f, 1f), blendMode = bmGlow)
        }

        AuraTipo.RAIOS -> {
            val s1 = Stroke(width = r * 0.075f, cap = StrokeCap.Round, join = StrokeJoin.Round)
            val s2 = Stroke(width = r * 0.032f, cap = StrokeCap.Round, join = StrokeJoin.Round)
            val s3 = Stroke(width = r * 0.012f, cap = StrokeCap.Round, join = StrokeJoin.Round)
            val coreArgb = if (additive) 0xFFFFFFFF.toInt() else cor.edgeAt(t, 0.1f)
            for (b in 0 until AURA_MAX_BOLTS) {
                val life = sim.boltLife[b]
                if (life <= 0f) continue
                val fade = min(1f, life / sim.boltMax[b])
                val flick = if (((t * 40f).toInt() % 3) == 0) 0.6f else 1f
                val a = (0.35f + 0.65f * fade) * flick * aMul
                path.rewind()
                val base = b * AURA_BOLT_POINTS * 2
                for (k in 0 until AURA_BOLT_POINTS) {
                    val x = cx + sim.boltPts[base + k * 2] * r
                    val y = cy - sim.boltPts[base + k * 2 + 1] * r
                    if (k == 0) path.moveTo(x, y) else path.lineTo(x, y)
                }
                drawPath(path, Color(body), alpha = (a * 0.30f).coerceIn(0f, 1f), style = s1, blendMode = bmGlow)
                drawPath(path, Color(hot), alpha = (a * 0.65f).coerceIn(0f, 1f), style = s2, blendMode = bmGlow)
                drawPath(path, Color(coreArgb), alpha = a.coerceIn(0f, 1f), style = s3, blendMode = bmGlow)
            }
        }

        AuraTipo.ESTRELAS -> for (i in 0 until pool.capacity) {
            if (!pool.alive[i]) continue
            val ph = pool.seed[i]
            val d = sim.depth(i)
            val tw = 0.65f + 0.35f * sin(t * 5f + ph * SIM_TAU)
            val x = cx + sim.px(i) * r
            val y = cy - sim.py(i) * r
            val s = pool.size[i] * r * (1f + 0.35f * d) * (0.9f + 0.2f * tw)
            val a = (0.55f + 0.45f * tw) * aMul * (0.75f + 0.25f * d)
            glowDot(x, y, s * 2.2f, hotArgb(cor, t, ph, additive), a * 0.6f, bmGlow)
            star4(path, x, y, s, t * 0.8f + ph * SIM_TAU, hotArgb(cor, t, ph, additive), a, bmGlow)
        }

        AuraTipo.BOLHAS -> {
            val sw = Stroke(width = r * 0.012f)
            for (i in 0 until pool.capacity) {
                if (!pool.alive[i]) continue
                val u = pool.age[i] / pool.life[i]
                val env = sim.envelope(i)
                val ph = pool.seed[i]
                val x = cx + sim.px(i) * r
                val y = cy - sim.py(i) * r
                val rad = pool.size[i] * r * (0.75f + 0.45f * u)
                drawCircle(Color(bodyArgb(cor, t, ph, additive)), rad, Offset(x, y), alpha = (env * 0.16f * aMul).coerceIn(0f, 1f), blendMode = bmBody)
                drawCircle(Color(cor.edgeAt(t, ph)), rad, Offset(x, y), alpha = (env * 0.75f * aMul).coerceIn(0f, 1f), style = sw, blendMode = bmRim)
                drawCircle(Color.White, rad * 0.2f, Offset(x - rad * 0.35f, y - rad * 0.35f), alpha = (env * 0.8f).coerceIn(0f, 1f))
            }
        }

        AuraTipo.FUMACA -> {
            val sw = Stroke(width = r * 0.008f)
            for (i in 0 until pool.capacity) {
                if (!pool.alive[i]) continue
                val u = pool.age[i] / pool.life[i]
                val env = sim.envelope(i)
                val ph = pool.seed[i]
                val x = cx + sim.px(i) * r
                val y = cy - sim.py(i) * r
                val rad = pool.size[i] * r * (1f + 1.2f * u)
                val c = Color(bodyArgb(cor, t, ph, additive))
                val a = (env * 0.30f * aMul).coerceIn(0f, 1f)
                drawCircle(c, rad, Offset(x, y), alpha = a)
                drawCircle(c, rad * 0.7f, Offset(x, y), alpha = a)
                drawCircle(c, rad * 0.4f, Offset(x, y), alpha = (a * 0.8f).coerceIn(0f, 1f))
                drawCircle(Color(cor.edgeAt(t, ph)), rad, Offset(x, y), alpha = (env * 0.22f * aMul).coerceIn(0f, 1f), style = sw, blendMode = bmRim)
            }
        }

        else -> Unit // BRILHO: só o halo base; NENHUMA nem chega aqui
    }
}

private const val SIM_TAU = AuraSim.TAU
