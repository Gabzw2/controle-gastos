package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Fill
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.lerp
import br.casal.gastos.cenario.GradienteUnitario
import br.casal.gastos.cenario.discoRadial
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

/*
 * Efeitos por estado do puppet, desenhados em Canvas (sem imagens): estrelas e raios, "Zzz", "!", chamas e fumaça,
 * veias de energia, gotas, balão de pensamento, rubor etc. Tudo é FUNÇÃO DO TEMPO (sem partículas guardadas): o mesmo
 * (estado, tempo) sempre dá o mesmo desenho, e o harness reproduz qualquer quadro. Só Compose (DrawScope), sem android.*.
 * Com "remover animações" nada é desenhado.
 */

/** O que os efeitos precisam saber do quadro. Objeto mutável reaproveitado pelo desenho. */
class PuppetFxCtx(val rig: PuppetRig, val accent: Color) {
    lateinit var g: PuppetGeometry
    lateinit var pose: PuppetPose
    var name: String = MascotClipNames.IDLE

    /** Tempo dentro do estado (s) e relógio contínuo (s). */
    var t = 0f
    var clock = 0f

    /** Abertura da boca 0..1 (fala). */
    var talk = 0f
    var reducedMotion = false

    /** Card pequeno: menos partículas. */
    var compact = false

    internal val path = Path()
    private val tmp = FloatArray(2)

    internal val meta get() = rig.meta
    private val eye: Pair<Float, Float> = rig.eyeCenter() ?: (meta.centroX + 0.12f * meta.caixa.width to meta.caixa.y0 + 0.25f * meta.altura)

    val u: Float get() = g.scale
    val h: Float get() = meta.altura.toFloat()
    val w: Float get() = meta.caixa.width.toFloat()
    val cx: Float get() = meta.centroX
    val peY: Float get() = meta.peY.toFloat()

    /** Sentido de "para a frente" do personagem na tela (+1 = direita; -1 quando espelhado). */
    val front: Float get() = g.flip

    /** Ponto de arte -> tela, acompanhando a deformação do corpo. */
    fun at(ax: Float, ay: Float): Offset {
        rig.mapPoint(ax, ay, pose, g, tmp)
        return Offset(tmp[0], tmp[1])
    }

    /** Ponto de arte -> tela SEM deformação (atmosfera, solo). */
    fun free(ax: Float, ay: Float): Offset = Offset(g.screenX(ax), g.screenY(ay))

    fun eyeAt(dx: Float, dy: Float): Offset = at(eye.first + dx * h, eye.second + dy * h)
    fun headTop(): Offset = at(eye.first + 0.02f * h, eye.second - 0.15f * h)
    fun chest(): Offset = at(cx + 0.03f * w, peY - 0.36f * h)
    fun mouth(): Offset = eyeAt(0.19f, 0.06f)

    /** Origem dos estouros (estrelas, raios): peito alto, na altura dos ombros. */
    fun burst(): Offset = at(cx + 0.02f * w, peY - 0.58f * h)
}

internal object PuppetFx {
    private const val TAU = (2.0 * PI).toFloat()

    private val WARM = Color(0xFFFFD866)
    private val WARM_DARK = Color(0xFF8A4B12)
    private val INK = Color(0xFF14101F)

    private fun hs(i: Int, salt: Int) = PuppetAnimator.hash01(i, salt)
    private fun frac(x: Float) = x - floor(x)
    private fun ramp(t: Float, a: Float, b: Float) = PuppetStates.ramp(t, a, b)

    private fun outBack(x: Float): Float = Ease.outBack(x)

    /** Atrás do personagem (raios, fumaça, chamas, partículas do idle). */
    fun DrawScope.back(c: PuppetFxCtx) {
        if (c.reducedMotion) return
        when (c.name) {
            MascotClipNames.HAPPY -> rays(c, 0.50f, 8, 0.75f)
            MascotClipNames.CELEBRATE -> {
                rays(c, 0.45f, 9, 0.85f)
                rays(c, 1.20f, 9, 0.9f)
            }
            MascotClipNames.ANGRY -> { smoke(c); flames(c) } // a fumaça fica ATRÁS: na frente escurecia o rosto
            MascotClipNames.WALK -> dust(c)
            MascotClipNames.FLY -> windStreaks(c)
            else -> {}
        }
        if (c.name == MascotClipNames.IDLE || c.name == MascotClipNames.WAVE || c.name == MascotClipNames.TALK) motes(c)
    }

    /** Na frente do personagem. */
    fun DrawScope.front(c: PuppetFxCtx) {
        if (c.reducedMotion) return
        when (c.name) {
            MascotClipNames.HAPPY -> stars(c, 0.58f, if (c.compact) 4 else 6, 0.9f, false)
            MascotClipNames.CELEBRATE -> {
                stars(c, 0.50f, if (c.compact) 4 else 7, 1.0f, true)
                stars(c, 1.26f, if (c.compact) 5 else 8, 1.05f, true)
            }
            MascotClipNames.SLEEP -> zzz(c)
            MascotClipNames.SURPRISED -> surprised(c)
            MascotClipNames.ANGRY -> veins(c)
            MascotClipNames.SAD -> tears(c)
            MascotClipNames.THINK -> thought(c)
            MascotClipNames.SHY -> shy(c)
            MascotClipNames.TALK -> soundArcs(c)
            MascotClipNames.WAVE -> waveArcs(c)
            MascotClipNames.ATTENTION -> alert(c)
            else -> {}
        }
    }

    // ---------------------------------------------------------------------------------------------------------------
    // primitivas
    // ---------------------------------------------------------------------------------------------------------------

    private fun DrawScope.glow(center: Offset, r: Float, color: Color, a: Float) {
        if (a <= 0.01f || r < 0.5f) return
        // brilho aditivo: 3 paradas (a, a*0,35, transparente) como gradiente unitário em cache (sem Brush novo por quadro)
        discoRadial(GLOW_GRAD, center.x, center.y, r, color, a, BlendMode.Plus)
    }

    private fun DrawScope.star(c: PuppetFxCtx, center: Offset, r: Float, rot: Float, color: Color, edge: Color, a: Float) {
        if (a <= 0.01f || r < 0.5f) return
        val p = c.path
        p.reset()
        for (i in 0 until 10) {
            val rr = if (i % 2 == 0) r else r * 0.42f
            val ang = rot + i * PI.toFloat() / 5f - PI.toFloat() / 2f
            val x = center.x + cos(ang) * rr
            val y = center.y + sin(ang) * rr
            if (i == 0) p.moveTo(x, y) else p.lineTo(x, y)
        }
        p.close()
        drawPath(p, edge.copy(alpha = a), style = Stroke(r * 0.28f, join = StrokeJoin.Round))
        drawPath(p, color.copy(alpha = a), style = Fill)
    }

    private fun DrawScope.teardrop(c: PuppetFxCtx, tip: Offset, r: Float, color: Color, a: Float) {
        if (a <= 0.01f) return
        val p = c.path
        p.reset()
        val cy = tip.y + r * 2.1f
        p.moveTo(tip.x, tip.y)
        p.quadraticBezierTo(tip.x + r * 1.05f, tip.y + r * 1.3f, tip.x + r, cy)
        p.quadraticBezierTo(tip.x + r * 0.7f, cy + r * 1.0f, tip.x, cy + r * 1.0f)
        p.quadraticBezierTo(tip.x - r * 0.7f, cy + r * 1.0f, tip.x - r, cy)
        p.quadraticBezierTo(tip.x - r * 1.05f, tip.y + r * 1.3f, tip.x, tip.y)
        p.close()
        drawPath(p, color.copy(alpha = a), style = Fill)
        drawCircle(Color.White.copy(alpha = a * 0.7f), r * 0.28f, Offset(tip.x - r * 0.35f, cy - r * 0.1f))
    }

    /** "!" centrado em [center] (altura [s]). */
    private fun DrawScope.bang(c: PuppetFxCtx, center: Offset, s: Float, color: Color, edge: Color, a: Float) {
        if (a <= 0.01f || s < 1f) return
        val top = center.y - s / 2f
        val p = c.path
        p.reset()
        p.moveTo(center.x - s * 0.17f, top)
        p.lineTo(center.x + s * 0.17f, top)
        p.lineTo(center.x + s * 0.09f, top + s * 0.62f)
        p.lineTo(center.x - s * 0.09f, top + s * 0.62f)
        p.close()
        val dotC = Offset(center.x, top + s * 0.86f)
        val dotR = s * 0.115f
        drawPath(p, edge.copy(alpha = a), style = Stroke(s * 0.12f, join = StrokeJoin.Round))
        drawCircle(edge.copy(alpha = a), dotR + s * 0.06f, dotC)
        drawPath(p, color.copy(alpha = a), style = Fill)
        drawCircle(color.copy(alpha = a), dotR, dotC)
    }

    private fun DrawScope.zGlyph(c: PuppetFxCtx, center: Offset, s: Float, color: Color, edge: Color, a: Float) {
        if (a <= 0.01f || s < 1f) return
        val p = c.path
        p.reset()
        val hw = s * 0.5f
        p.moveTo(center.x - hw, center.y - hw)
        p.lineTo(center.x + hw, center.y - hw)
        p.lineTo(center.x - hw, center.y + hw)
        p.lineTo(center.x + hw, center.y + hw)
        val sw = s * 0.30f
        drawPath(p, edge.copy(alpha = a), style = Stroke(sw + s * 0.16f, cap = StrokeCap.Round, join = StrokeJoin.Round))
        drawPath(p, color.copy(alpha = a), style = Stroke(sw, cap = StrokeCap.Round, join = StrokeJoin.Round))
    }

    // ---------------------------------------------------------------------------------------------------------------
    // atmosfera do idle
    // ---------------------------------------------------------------------------------------------------------------

    /** Poucas faíscas que sobem da ponta da cauda (o cristal) e acompanham o corpo: nada solto pela tela. */
    private fun DrawScope.motes(c: PuppetFxCtx) {
        val n = if (c.compact) 2 else 3
        for (i in 0 until n) {
            val period = 3.6f + 1.8f * hs(i, 1)
            val ph = frac(c.clock / period + hs(i, 2))
            val ax = c.meta.caixa.x0 + (0.13f + 0.07f * hs(i, 3)) * c.w
            val ay = c.meta.caixa.y0 + 0.60f * c.h
            val p0 = c.at(ax, ay)
            val rise = ph * 0.26f * c.h * c.u
            val p = Offset(p0.x + sin(c.clock * 1.3f + i * 2.1f) * 0.02f * c.h * c.u, p0.y - rise)
            val a = sin(PI.toFloat() * ph) * 0.7f
            val r = (1.0f + 1.0f * hs(i, 4)) * c.u
            glow(p, r * 4f, c.accent, a * 0.4f)
            drawCircle(lerp(c.accent, Color.White, 0.6f).copy(alpha = a), r, p, blendMode = BlendMode.Plus)
        }
    }

    // ---------------------------------------------------------------------------------------------------------------
    // feliz / comemorar
    // ---------------------------------------------------------------------------------------------------------------

    private fun DrawScope.rays(c: PuppetFxCtx, t0: Float, n: Int, power: Float) {
        val tau = c.t - t0
        if (tau < 0f || tau > 0.75f) return
        val center = c.burst()
        val grow = 1f - exp(-9f * tau)
        val a = (1f - ramp(tau, 0.25f, 0.75f)) * 0.8f
        for (i in 0 until n) {
            val ang = (-1.12f + 1.24f * (i + 0.5f * hs(i, 7)) / n) * PI.toFloat()
            val len = (0.20f + 0.20f * hs(i, 8)) * c.h * c.u * grow * power
            val r0 = (0.22f + 0.04f * tau) * c.h * c.u
            val dx = cos(ang); val dy = sin(ang)
            val wd = 0.026f * c.h * c.u * (1f - 0.5f * tau)
            val p = c.path
            p.reset()
            p.moveTo(center.x + dx * r0 - dy * wd, center.y + dy * r0 + dx * wd)
            p.lineTo(center.x + dx * (r0 + len), center.y + dy * (r0 + len))
            p.lineTo(center.x + dx * r0 + dy * wd, center.y + dy * r0 - dx * wd)
            p.close()
            drawPath(p, WARM.copy(alpha = a), style = Fill, blendMode = BlendMode.Plus)
        }
        glow(center, 0.38f * c.h * c.u * grow, WARM, 0.32f * a)
    }

    private fun DrawScope.stars(c: PuppetFxCtx, t0: Float, n: Int, size: Float, confetti: Boolean) {
        val tau = c.t - t0
        if (tau < 0f || tau > 1.05f) return
        val center = c.burst()
        for (i in 0 until n) {
            val ang = (-1.10f + 1.20f * (i + 0.7f * hs(i, 5)) / n) * PI.toFloat()
            val sp = (0.20f + 0.20f * hs(i, 6)) * c.h * c.u
            val life = 0.70f + 0.30f * hs(i, 9)
            if (tau > life) continue
            val k = 1f - exp(-4.2f * tau)
            val x = center.x + cos(ang) * sp * k * 1.15f
            val y = center.y + sin(ang) * sp * k * 1.15f + 0.5f * 0.55f * c.h * c.u * tau * tau
            val a = 1f - ramp(tau, life * 0.5f, life)
            val sz = (0.042f + 0.032f * hs(i, 10)) * c.h * c.u * size * (0.8f + 0.2f * (1f - tau))
            val rot = tau * (3f + 4f * hs(i, 11)) * (if (hs(i, 12) > 0.5f) 1f else -1f)
            val gold = if (i % 3 == 2) Color(0xFFFFF3B0) else WARM
            star(c, Offset(x, y), sz, rot, gold, WARM_DARK, a)
            glow(Offset(x, y), sz * 2.6f, WARM, 0.3f * a)
        }
        if (confetti) {
            for (i in 0 until n) {
                val life = 0.8f + 0.25f * hs(i, 13)
                if (tau > life) continue
                val ang = (-1.15f + 1.3f * (i + hs(i, 14)) / n) * PI.toFloat()
                val sp = (0.22f + 0.40f * hs(i, 15)) * c.h * c.u
                val k = 1f - exp(-3.5f * tau)
                val x = center.x + cos(ang) * sp * k
                val y = center.y + sin(ang) * sp * k + 0.5f * 0.8f * c.h * c.u * tau * tau
                val col = Color.hsv(360f * hs(i, 16), 0.65f, 1f)
                val a = 1f - ramp(tau, life * 0.5f, life)
                val s = 0.016f * c.h * c.u
                val flip = abs(cos(tau * 9f + i))
                drawRect(col.copy(alpha = a), Offset(x - s, y - s * 0.5f * flip), Size(s * 2f, s * flip.coerceAtLeast(0.15f)))
            }
        }
    }

    // ---------------------------------------------------------------------------------------------------------------
    // dormir / surpreso / atenção
    // ---------------------------------------------------------------------------------------------------------------

    private fun DrawScope.zzz(c: PuppetFxCtx) {
        val base = c.eyeAt(0.07f, -0.10f)
        for (k in 0 until 3) {
            val ph = frac(c.clock / 3.6f + k / 3f)
            val x = base.x + c.front * (ph * 0.17f * c.h * c.u) + sin(ph * 9f + k) * 0.012f * c.h * c.u
            val y = base.y - ph * 0.42f * c.h * c.u
            val s = (0.045f + 0.075f * ph) * c.h * c.u
            val a = (ramp(ph, 0f, 0.15f) * (1f - ramp(ph, 0.7f, 1f)))
            zGlyph(c, Offset(x, y), s, Color(0xFFDDEBFF), Color(0xFF28407A), a)
        }
    }

    private fun DrawScope.surprised(c: PuppetFxCtx) {
        val t = c.t
        val top = c.headTop()
        val pop = outBack(ramp(t, 0.02f, 0.2f))
        val a = ramp(t, 0.02f, 0.08f) * (1f - ramp(t, 1.05f, 1.35f))
        val s = 0.24f * c.h * c.u * pop
        val y = top.y - 0.12f * c.h * c.u - 0.012f * c.h * c.u * sin(t * 18f) * (1f - ramp(t, 0.3f, 0.7f))
        bang(c, Offset(top.x + c.front * 0.05f * c.h * c.u, y), s, Color(0xFFFFE066), Color(0xFF7A2E0E), a)
        // linhas de choque em volta da cabeça
        val ta = 1f - ramp(t, 0.15f, 0.7f)
        if (t > 0.02f && ta > 0f) {
            val ctr = c.eyeAt(0.02f, 0f)
            for (i in 0 until 5) {
                val ang = (-0.88f + i * 0.19f) * PI.toFloat()
                val r0 = (0.16f + 0.05f * ramp(t, 0f, 0.5f)) * c.h * c.u
                val r1 = r0 + 0.08f * c.h * c.u
                drawLine(
                    Color(0xFFFFF2B0).copy(alpha = ta), Offset(ctr.x + cos(ang) * r0, ctr.y + sin(ang) * r0),
                    Offset(ctr.x + cos(ang) * r1, ctr.y + sin(ang) * r1), strokeWidth = 0.012f * c.h * c.u, cap = StrokeCap.Round,
                )
            }
        }
    }

    private fun DrawScope.alert(c: PuppetFxCtx) {
        val t = c.t
        val top = c.headTop()
        val pop = outBack(ramp(t, 0.04f, 0.26f))
        val a = ramp(t, 0.04f, 0.1f) * (1f - ramp(t, 1.45f, 1.8f))
        val bounce = 0.015f * c.h * c.u * abs(sin(t * 6f))
        bang(c, Offset(top.x, top.y - 0.13f * c.h * c.u - bounce), 0.23f * c.h * c.u * pop, Color(0xFFFF9F43), Color(0xFF5A1D07), a)
        for (k in 0 until 2) {
            val ph = frac(c.clock / 1.1f + k * 0.5f)
            val ctr = c.eyeAt(0.02f, 0f)
            val r = (0.10f + 0.28f * ph) * c.h * c.u
            drawCircle(
                c.accent.copy(alpha = (1f - ph) * 0.55f * a), r, ctr, style = Stroke(0.012f * c.h * c.u), blendMode = BlendMode.Plus,
            )
        }
    }

    // ---------------------------------------------------------------------------------------------------------------
    // bravo
    // ---------------------------------------------------------------------------------------------------------------

    private fun DrawScope.flames(c: PuppetFxCtx) {
        val perSide = if (c.compact) 3 else 5
        for (side in 0 until 2) {
            val sgn = if (side == 0) -1f else 1f
            for (i in 0 until perSide) {
                val seed = side * 17 + i
                val ax = c.cx + sgn * (0.20f + 0.075f * i + 0.02f * hs(seed, 1)) * c.w
                val flick = 0.65f + 0.35f * sin(c.clock * (9f + 5f * hs(seed, 2)) + hs(seed, 3) * 6f)
                val hgt = (0.20f + 0.15f * hs(seed, 4)) * c.h * flick * (1f - 0.12f * i)
                val bw = (0.045f + 0.02f * hs(seed, 5)) * c.h
                val base = c.free(ax, c.peY - 0.01f * c.h)
                val sway = sin(c.clock * 5f + seed) * 0.03f * c.h * c.u
                flameTongue(c, base, bw * c.u, hgt * c.u, sway, Color(0xFF2A0F3A), 0.88f)
                flameTongue(c, base, bw * c.u * 0.68f, hgt * c.u * 0.74f, sway * 0.8f, Color(0xFFB3224A), 0.9f)
                flameTongue(c, base, bw * c.u * 0.36f, hgt * c.u * 0.46f, sway * 0.6f, Color(0xFFFF8A3C), 0.95f)
            }
        }
    }

    private fun DrawScope.flameTongue(c: PuppetFxCtx, base: Offset, bw: Float, hgt: Float, sway: Float, color: Color, a: Float) {
        val p = c.path
        p.reset()
        p.moveTo(base.x - bw, base.y)
        p.quadraticBezierTo(base.x - bw * 1.1f, base.y - hgt * 0.55f, base.x + sway, base.y - hgt)
        p.quadraticBezierTo(base.x + bw * 1.1f, base.y - hgt * 0.5f, base.x + bw, base.y)
        p.close()
        drawPath(p, color.copy(alpha = a), style = Fill)
    }

    private fun DrawScope.smoke(c: PuppetFxCtx) {
        val n = if (c.compact) 6 else 12
        for (i in 0 until n) {
            val side = if (i % 2 == 0) -1f else 1f
            val period = 2.4f + 1.4f * hs(i, 21)
            val ph = frac(c.clock / period + hs(i, 22))
            val ax = c.cx + side * (0.22f + 0.12f * hs(i, 23) + 0.10f * ph) * c.w + sin(c.clock * 1.5f + i) * 4f
            val ay = c.peY - (0.06f + ph * 0.72f) * c.h
            val p = c.free(ax, ay)
            val r = (0.04f + 0.085f * ph) * c.h * c.u
            val a = sin(PI.toFloat() * ph).coerceIn(0f, 1f) * 0.62f
            drawCircle(Color(0xFF150F1E).copy(alpha = a), r, p)
            drawCircle(Color(0xFF3A2A52).copy(alpha = a * 0.75f), r * 0.62f, Offset(p.x - r * 0.18f, p.y - r * 0.22f))
        }
    }

    /** Veias de energia: raios curtos que rastejam pelo tronco e mudam de forma 12 vezes por segundo. */
    private fun DrawScope.veins(c: PuppetFxCtx) {
        val step = floor(c.clock * 12f).toInt()
        val pulse = 0.55f + 0.45f * sin(c.clock * 7f)
        val nBolts = if (c.compact) 2 else 3
        for (b in 0 until nBolts) {
            val seed = step * 7 + b * 131
            if (hs(seed, 40) < 0.2f) continue
            var ax = c.cx + (hs(b, 41) - 0.35f) * 0.32f * c.w
            var ay = c.peY - (0.06f + 0.12f * hs(b, 42)) * c.h
            val segs = 6
            val path = c.path
            path.reset()
            val s0 = c.at(ax, ay)
            path.moveTo(s0.x, s0.y)
            for (k in 1..segs) {
                ax += (hs(seed + k, 43) - 0.5f) * 0.10f * c.w
                ay -= (0.07f + 0.04f * hs(seed + k, 44)) * c.h
                val pt = c.at(ax, ay)
                path.lineTo(pt.x, pt.y)
            }
            drawPath(path, c.accent.copy(alpha = 0.30f * pulse), style = Stroke(0.030f * c.h * c.u, cap = StrokeCap.Round, join = StrokeJoin.Round), blendMode = BlendMode.Plus)
            drawPath(path, lerp(c.accent, Color.White, 0.55f).copy(alpha = 0.95f * pulse), style = Stroke(0.010f * c.h * c.u, cap = StrokeCap.Round, join = StrokeJoin.Round), blendMode = BlendMode.Plus)
        }
    }

    // ---------------------------------------------------------------------------------------------------------------
    // triste / pensar / tímido
    // ---------------------------------------------------------------------------------------------------------------

    private fun DrawScope.tears(c: PuppetFxCtx) {
        val tearC = Color(0xFF9CD3FF)
        for (k in 0 until 2) {
            val ph = frac(c.clock / 2.0f + k * 0.5f)
            when {
                ph < 0.30f -> {
                    // escorre pela bochecha (acompanha o corpo)
                    val s = ph / 0.30f
                    val p = c.eyeAt(0.015f + 0.01f * s, 0.045f + 0.085f * s)
                    teardrop(c, p, 0.011f * c.h * c.u * (0.7f + 0.5f * s), tearC, 0.9f * (1f - 0.6f * ramp(s, 0.7f, 1f)))
                }
                ph < 0.80f -> {
                    // gota solta cai em frente ao corpo
                    val s = (ph - 0.30f) / 0.50f
                    val start = c.eyeAt(0.035f, 0.14f)
                    val fall = (c.free(c.cx, c.peY).y - start.y) * s * s
                    val x = start.x + c.front * 0.02f * c.h * c.u * s
                    teardrop(c, Offset(x, start.y + fall), 0.010f * c.h * c.u, tearC, 0.85f * (1f - ramp(s, 0.85f, 1f)))
                }
                else -> {
                    val s = (ph - 0.80f) / 0.20f
                    val start = c.eyeAt(0.035f, 0.14f)
                    val gy = c.free(c.cx, c.peY).y
                    val gx = start.x + c.front * 0.02f * c.h * c.u
                    val r = (0.02f + 0.07f * s) * c.h * c.u
                    drawOval(tearC.copy(alpha = 0.6f * (1f - s)), Offset(gx - r, gy - r * 0.28f), Size(r * 2f, r * 0.56f), style = Stroke(0.006f * c.h * c.u))
                }
            }
        }
        // chuvisco de gotículas pequenas ao redor da cabeça
        if (!c.compact) for (i in 0 until 5) {
            val ph = frac(c.clock / 1.6f + hs(i, 51))
            val ax = c.cx + (hs(i, 52) - 0.2f) * 0.55f * c.w
            val ay = c.peY - (0.78f - ph * 0.55f) * c.h
            val p = c.free(ax, ay)
            drawLine(tearC.copy(alpha = 0.35f * sin(PI.toFloat() * ph)), p, Offset(p.x - 0.004f * c.h * c.u, p.y + 0.03f * c.h * c.u), 0.005f * c.h * c.u, StrokeCap.Round)
        }
    }

    private fun DrawScope.thought(c: PuppetFxCtx) {
        val t = c.clock
        val r = 0.115f * c.h * c.u
        val top = c.headTop()
        val bob = sin(t * 1.8f) * 0.008f * c.h * c.u
        val center = Offset(top.x + c.front * 0.20f * c.h * c.u, top.y - 0.15f * c.h * c.u + bob)
        // bolhas que ligam a cabeça ao balão
        for (i in 0 until 3) {
            val k = (i + 1) / 4f
            val p = Offset(top.x + (center.x - top.x) * k * 0.8f, top.y + (center.y - top.y) * k * 0.8f + r * 0.5f * (1f - k))
            val rr = r * (0.10f + 0.07f * i)
            drawCircle(INK.copy(alpha = 0.55f), rr + 0.006f * c.h * c.u, p)
            drawCircle(Color.White.copy(alpha = 0.93f), rr, p)
        }
        val offs = NUVEM_OFFS
        for (pass in 0 until 2) for (o in offs) {
            val p = Offset(center.x + o[0] * r, center.y + o[1] * r)
            val rr = o[2] * r + if (pass == 0) 0.007f * c.h * c.u else 0f
            drawCircle(if (pass == 0) INK.copy(alpha = 0.55f) else Color.White.copy(alpha = 0.95f), rr, p)
        }
        for (i in 0 until 3) {
            val pulse = 0.5f + 0.5f * sin(t * 4.2f - i * 1.1f)
            val dr = r * (0.11f + 0.06f * pulse)
            drawCircle(Color(0xFF3B3552), dr, Offset(center.x + (i - 1) * r * 0.34f, center.y + r * 0.08f - pulse * r * 0.05f))
        }
    }

    private fun DrawScope.shy(c: PuppetFxCtx) {
        val env = PuppetStates.plateau(c.t, 0f, 0.35f, 1.6f, 2.2f)
        if (env <= 0.01f) return
        val pink = Color(0xFFFF5C93)
        val cheek = c.eyeAt(-0.015f, 0.065f)
        val r = 0.062f * c.h * c.u * (1f + 0.08f * sin(c.clock * 4f))
        drawCircle(
            Brush.radialGradient(listOf(pink.copy(alpha = 0.78f * env), pink.copy(alpha = 0.35f * env), Color.Transparent), cheek, r),
            radius = r, center = cheek,
        )
        val cheek2 = c.eyeAt(0.07f, 0.06f)
        val r2 = r * 0.7f
        drawCircle(
            Brush.radialGradient(listOf(pink.copy(alpha = 0.6f * env), Color.Transparent), cheek2, r2), radius = r2, center = cheek2,
        )
        // tracinhos de rubor
        for (i in 0 until 3) {
            val p = Offset(cheek.x + (i - 1) * r * 0.42f, cheek.y - r * 0.12f)
            drawLine(
                Color(0xFFFF3D7A).copy(alpha = 0.85f * env), Offset(p.x - r * 0.10f, p.y + r * 0.22f), Offset(p.x + r * 0.10f, p.y - r * 0.22f),
                0.007f * c.h * c.u, StrokeCap.Round,
            )
        }
        // gota de nervoso na testa
        val ph = frac(c.clock / 2.4f)
        val sweat = c.eyeAt(0.065f, -0.075f + 0.05f * ph)
        teardrop(c, sweat, 0.010f * c.h * c.u, Color(0xFFBFE6FF), 0.85f * env * (1f - ramp(ph, 0.75f, 1f)))
    }

    // ---------------------------------------------------------------------------------------------------------------
    // falar / acenar / andar
    // ---------------------------------------------------------------------------------------------------------------

    private fun DrawScope.soundArcs(c: PuppetFxCtx) {
        val m = c.mouth()
        val open = c.talk.coerceIn(0f, 1f)
        for (k in 0 until 3) {
            val ph = frac(c.clock / 0.7f + k / 3f)
            val rr = (0.05f + 0.13f * ph) * c.h * c.u
            val a = (1f - ph) * (0.45f + 0.55f * open) * ramp(ph, 0f, 0.1f)
            val ctr = Offset(m.x, m.y)
            val start = if (c.front > 0f) -38f else 142f
            drawArc(
                lerp(c.accent, Color.White, 0.5f).copy(alpha = a), start, 76f, false, Offset(ctr.x - rr + c.front * rr * 0.6f, ctr.y - rr), Size(rr * 2f, rr * 2f),
                style = Stroke(0.013f * c.h * c.u, cap = StrokeCap.Round), blendMode = BlendMode.Plus,
            )
        }
    }

    private fun DrawScope.waveArcs(c: PuppetFxCtx) {
        val env = PuppetStates.plateau(c.t, 0f, 0.28f, 1.85f, 2.2f)
        if (env <= 0.01f) return
        val w = sin(TAU * 2.4f * (c.t - 0.1f))
        val ctr = c.at(c.cx + 0.30f * c.w, c.peY - 0.52f * c.h)
        for (k in 0 until 2) {
            val rr = (0.10f + 0.06f * k) * c.h * c.u
            val a = (0.55f - 0.2f * k) * env * (0.5f + 0.5f * abs(w))
            val start = if (c.front > 0f) -60f + 22f * w else 120f - 22f * w
            drawArc(
                WARM.copy(alpha = a), start, 70f, false, Offset(ctr.x - rr, ctr.y - rr), Size(rr * 2f, rr * 2f),
                style = Stroke(0.010f * c.h * c.u, cap = StrokeCap.Round), blendMode = BlendMode.Plus,
            )
        }
        // brilhinho que pisca na mão
        val sp = Offset(ctr.x + c.front * 0.06f * c.h * c.u, ctr.y - 0.10f * c.h * c.u)
        val tw = 0.5f + 0.5f * sin(c.t * 9f)
        star(c, sp, 0.03f * c.h * c.u * (0.6f + 0.6f * tw), c.t * 2f, Color(0xFFFFF3B0), WARM_DARK, env * tw)
    }

    /**
     * Poeira dos passos: uma nuvenzinha a cada pouso de diagonal (2 por ciclo), PERIODICA no ciclo do passo (usa o tempo do
     * estado, não o relógio livre). Fica parada no mundo, então anda para trás em relação ao corpo na velocidade do chão.
     */
    private fun DrawScope.dust(c: PuppetFxCtx) {
        val pf = c.rig.skin?.perfil ?: PuppetPerfil.QUADRUPEDE
        if (pf.id == PuppetPerfil.SERPENTE_ID) return
        if (pf.isHop) { hopDust(c, pf); return }
        val half = pf.walkT / 2f
        val k = floor(c.t / half).toInt()
        val tau = c.t - k * half
        val s = tau / 0.55f
        if (s !in 0f..1f) return
        val slot = if (pf.id == PuppetPerfil.BIPEDE_ID) k % 2 else if (k % 2 == 0) 0 else 2
        val rest = c.rig.skin?.takeIf { it.hasLeg(slot) }?.footRest(slot)
        val fx0 = (rest?.first ?: (c.cx + 0.1f * c.w)) + pf.stride * 0.5f - pf.walkSpeed * tau
        val p = c.free(fx0, c.peY - 0.012f * c.h - 0.04f * c.h * s)
        val r = (0.018f + 0.030f * s) * c.h * c.u
        drawCircle(Color(0xFFD9CFC6).copy(alpha = 0.5f * (1f - s)), r, p)
        drawCircle(Color(0xFFD9CFC6).copy(alpha = 0.35f * (1f - s)), r * 0.7f, Offset(p.x - c.front * r * 0.9f, p.y - r * 0.2f))
    }

    /**
     * Pulinhos (sentado, coruja, slime): poeira no pouso (o slime deixa uma poça do tom dele e um fio que seca). O pouso
     * fica PARADO no mundo, então anda para trás em relação ao corpo na velocidade média; periódico no ciclo.
     */
    private fun DrawScope.hopDust(c: PuppetFxCtx, pf: PuppetPerfil) {
        val th = pf.walkT / pf.hops
        val k = floor(c.t / th).toInt()
        val ul = pf.hopPre + pf.hopAir
        val slime = pf.id == PuppetPerfil.SLIME_ID
        val reach = if (slime) 0.9f else 0.55f
        // o pouso deste pulo e o do anterior (a poça ainda está secando)
        for (j in 0..1) {
            val tau = c.t - (k - j) * th - ul * th
            val s = tau / reach
            if (s !in 0f..1f) continue
            val x = c.cx + pf.stride * (1f - ul) - pf.walkSpeed * tau
            val p = c.free(x, c.peY - 0.006f * c.h)
            val a = (1f - s)
            if (slime) {
                val col = c.accent
                val rw = (0.050f + 0.045f * min(1f, s * 4f)) * c.h * c.u
                drawOval(col.copy(alpha = 0.30f * a), Offset(p.x - rw, p.y - rw * 0.22f), Size(rw * 2f, rw * 0.44f))
                drawOval(Color.White.copy(alpha = 0.22f * a), Offset(p.x - rw * 0.55f, p.y - rw * 0.16f), Size(rw * 0.9f, rw * 0.18f))
            } else {
                val r = (0.014f + 0.026f * s) * c.h * c.u
                val q = Offset(p.x, p.y - 0.03f * c.h * c.u * s)
                drawCircle(Color(0xFFD9CFC6).copy(alpha = 0.45f * a), r, q)
                drawCircle(Color(0xFFD9CFC6).copy(alpha = 0.30f * a), r * 0.7f, Offset(q.x - c.front * r * 0.9f, q.y - r * 0.2f))
            }
        }
    }

    /**
     * Rastros de vento do voo, ATRÁS do corpo (nunca cruzam o rosto): fios finos que passam para trás na velocidade do
     * cenário, em alturas e comprimentos variados; periódicos no ciclo do voo (a distância do ciclo é múltipla do período).
     */
    private fun DrawScope.windStreaks(c: PuppetFxCtx) {
        val pf = c.rig.skin?.perfil ?: PuppetPerfil.QUADRUPEDE
        val period = pf.flyTravel
        val n = if (c.compact) 4 else 7
        for (i in 0 until n) {
            val y = c.peY - (0.10f + 0.80f * hs(i, 41)) * c.h
            val len = (0.16f + 0.20f * hs(i, 42)) * c.w
            val x0 = hs(i, 43) * period
            val pos = ((x0 - pf.flySpeed * c.t) % period + period) % period   // 0..period, anda para trás
            val ax = c.cx + c.w * 0.75f - pos                                           // 1:1 com o cenário, da frente para trás
            val a = 0.16f * sin(PI.toFloat() * (pos / period))
            val p0 = c.free(ax, y)
            val p1 = c.free(ax + len, y)
            drawLine(
                Brush.horizontalGradient(listOf(Color.Transparent, Color(0xFFBFD6FF).copy(alpha = a), Color.Transparent), startX = min(p0.x, p1.x), endX = max(p0.x, p1.x)),
                p0, p1, strokeWidth = max(1f, 0.006f * c.h * c.u), cap = StrokeCap.Round,
            )
        }
    }
}

/** Cor temática derivada da cor dos olhos: viva e clara o bastante para brilhar com BlendMode.Plus. */
private val GLOW_GRAD = GradienteUnitario(0.5f, 0.35f, fimPreto = true)

/** Bolas da nuvem de pensamento (dx, dy, raio relativos): constante, fora do laço de desenho. */
private val NUVEM_OFFS = arrayOf(floatArrayOf(-0.55f, 0.1f, 0.62f), floatArrayOf(-0.1f, -0.30f, 0.72f), floatArrayOf(0.42f, -0.18f, 0.66f), floatArrayOf(0.55f, 0.22f, 0.5f), floatArrayOf(0f, 0.22f, 0.7f))

fun puppetAccent(eye: Color): Color {
    val mx = max(eye.red, max(eye.green, eye.blue)).coerceAtLeast(0.01f)
    val k = 1f / mx
    return Color(min(1f, eye.red * k), min(1f, eye.green * k), min(1f, eye.blue * k))
}
