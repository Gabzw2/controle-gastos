package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.withTransform
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

/** Achatamento do círculo do chão (perspectiva 2.5D): altura/largura da elipse. */
internal const val GROUND_FLAT = 0.32f

private fun spinA(t: AuraTipo) = when (t) {
    AuraTipo.FOGO -> 0.05f
    AuraTipo.TROVAO -> 0.11f
    AuraTipo.GELO -> 0.02f
    AuraTipo.LUZ -> 0.04f
    AuraTipo.TREVAS -> -0.04f
    AuraTipo.VENTO -> 0.12f
    AuraTipo.COSMICO -> 0.03f
    AuraTipo.DRACONICA -> 0.06f
    AuraTipo.NENHUMA -> 0f
}

private fun spinB(t: AuraTipo) = when (t) {
    AuraTipo.FOGO -> -0.09f
    AuraTipo.TROVAO -> -0.17f
    AuraTipo.GELO -> -0.035f
    AuraTipo.LUZ -> -0.07f
    AuraTipo.TREVAS -> 0.10f
    AuraTipo.VENTO -> -0.2f
    AuraTipo.COSMICO -> -0.06f
    AuraTipo.DRACONICA -> -0.11f
    AuraTipo.NENHUMA -> 0f
}

internal fun wavePeriod(t: AuraTipo) = when (t) {
    AuraTipo.FOGO -> 1.5f
    AuraTipo.TROVAO -> 1.1f
    AuraTipo.GELO -> 3.2f
    AuraTipo.LUZ -> 2.4f
    AuraTipo.TREVAS -> 2.8f
    AuraTipo.VENTO -> 1.9f
    AuraTipo.COSMICO -> 3.6f
    AuraTipo.DRACONICA -> 2.2f
    AuraTipo.NENHUMA -> 2f
}

/** Acrescenta ao [pa] o trecho [th0]..[th1] (rad) do anel de raio [r], em perspectiva, centrado em (0,0) do chão. */
private fun AuraPen.arcSeg(pa: Path, r: Float, th0: Float, th1: Float) {
    val steps = max(2, ((th1 - th0) / 0.12f).toInt() + 1)
    for (i in 0..steps) {
        val th = th0 + (th1 - th0) * i / steps
        val x = ox + r * cos(th)
        val y = oy + r * sin(th) * GROUND_FLAT
        if (i == 0) pa.moveTo(x, y) else pa.lineTo(x, y)
    }
}

/** Anel completo em um traço contínuo. */
private fun AuraPen.ringFull(pa: Path, r: Float) {
    pa.reset()
    arcSeg(pa, r, 0f, TAU)
}

/** Polígono/estrela {n/skip} de raio [r], girado [rot] voltas, em perspectiva. */
private fun AuraPen.starPath(pa: Path, r: Float, n: Int, skip: Int, rot: Float) {
    pa.reset()
    var seen = 0
    for (s in 0 until n) {
        if ((seen shr s) and 1 != 0) continue
        var k = s
        var first = true
        do {
            seen = seen or (1 shl k)
            val th = TAU * (rot + k.toFloat() / n) - TAU / 4f
            val x = ox + r * cos(th)
            val y = oy + r * sin(th) * GROUND_FLAT
            if (first) { pa.moveTo(x, y); first = false } else pa.lineTo(x, y)
            k = (k + skip) % n
        } while (k != s)
        pa.close()
    }
}

/** Círculo mágico do chão: anéis concêntricos em perspectiva, runas em sentidos opostos, figura interna, ondas. */
internal fun AuraPen.drawGround(sim: AuraSim) {
    if (tipo == AuraTipo.DRACONICA) return drawGroundDraconica(sim)
    val tp = tipo
    val lf = 1f / (1f + lift * 1.6f)
    val flash = sim.flash
    val pulse = min(1f, sim.pulse)
    var rr = min(0.70f * B, halfW - 3f)
    rr = min(rr, (down - 2f) / GROUND_FLAT)
    rr = max(rr, 0.28f * B)
    rr *= lf * (1f + 0.05f * pulse)
    val tt = t
    val ra = spinA(tp) * tt
    val rb = spinB(tp) * tt
    val breath = organic(2f, 0.9f)
    val boost = (1f + 0.55f * flash + 0.45f * pulse) * lf
    val wLine = max(hair * 1.5f, rr * 0.006f)
    val pa = path

    // 1) brilho pulsante do chão + sombra de contato (sob os pés)
    glow(ox, oy, rr * 1.32f, rr * 1.32f * GROUND_FLAT, p(AuraPalette.MAIN, (0.44f + 0.14f * breath) * boost))
    if (tp == AuraTipo.DRACONICA) glow(ox, oy, rr * 0.9f, rr * 0.9f * GROUND_FLAT, s(AuraPalette.MAIN, 0.14f * (0.6f + 0.4f * breath) * boost))
    glow(ox, oy, rr * 0.46f, rr * 0.46f * GROUND_FLAT, black(0.5f * lf), plus = false)

    // 2) placa do círculo: disco escuro translúcido, mais forte na borda (realça as runas)
    run {
        val c1 = p(AuraPalette.OUTLINE, 0.34f * lf)
        val br = Brush.radialGradient(
            0f to c1.copy(alpha = 0f), 0.62f to c1.copy(alpha = c1.alpha * 0.45f), 0.93f to c1, 1f to c1.copy(alpha = 0f),
            center = Offset.Zero, radius = rr * 1.02f,
        )
        scope.withTransform({ translate(ox, oy); scale(1f, GROUND_FLAT, Offset.Zero) }) { drawCircle(br, rr * 1.02f, Offset.Zero) }
    }

    // 3) anel externo: fio + brilho + marcas girando para um lado
    ringFull(pa, rr * 0.985f)
    stroke(pa, s(AuraPalette.LIGHT, 0.30f * boost), wLine * 3.2f, plus = true)
    stroke(pa, s(AuraPalette.HOT, 0.95f * lf), wLine)
    pa.reset()
    val ticks = n(60, 40)
    for (i in 0 until ticks) {
        val th0 = TAU * (ra * 1.2f + i.toFloat() / ticks)
        arcSeg(pa, rr * 1.0f, th0, th0 + TAU / ticks * (if (i % 5 == 0) 0.7f else 0.22f))
    }
    stroke(pa, s(AuraPalette.LIGHT, 0.75f * lf), wLine * 1.6f, cap = StrokeCap.Butt)

    // 4) faixa das runas: dois fios e glifos girando para o outro lado
    ringFull(pa, rr * 0.915f)
    stroke(pa, p(AuraPalette.LIGHT, 0.85f * lf), wLine * 0.8f)
    ringFull(pa, rr * 0.745f)
    stroke(pa, p(AuraPalette.LIGHT, 0.85f * lf), wLine * 0.8f)
    val glyphs = n(14, 10)
    val gc = rr * 0.83f
    val gs = rr * 0.074f
    pa.reset()
    val rn = runes
    for (i in 0 until glyphs) {
        val th = TAU * (i.toFloat() / glyphs + rb)
        val cth = cos(th); val sth = sin(th)
        val cnt = rn.build(tp, i * 5 + 1)
        var pen = false
        var k = 0
        while (k < cnt) {
            val u = rn.out[k]; val v = rn.out[k + 1]
            k += 2
            if (u.isNaN()) { pen = false; continue }
            val lx = u * gs * 0.62f
            val ly = -v * gs
            val gx = gc * cth + lx * (-sth) + ly * cth
            val gy = gc * sth + lx * cth + ly * sth
            val px = ox + gx
            val py = oy + gy * GROUND_FLAT
            if (!pen) { pa.moveTo(px, py); pen = true } else pa.lineTo(px, py)
        }
    }
    stroke(pa, s(AuraPalette.LIGHT, 0.30f * boost), wLine * 3.4f, plus = true)
    stroke(pa, s(AuraPalette.HOT, 0.95f * lf), wLine * 1.25f)

    // 5) anel de segmentos grossos girando (sentido de ra), com pontas brilhantes
    pa.reset()
    val segs = 5
    for (i in 0 until segs) {
        val th0 = TAU * (ra * 1.7f + i.toFloat() / segs)
        arcSeg(pa, rr * 0.665f, th0, th0 + TAU / segs * 0.62f)
    }
    stroke(pa, p(AuraPalette.OUTLINE, 0.8f * lf), wLine * 3.4f, cap = StrokeCap.Butt)
    stroke(pa, p(AuraPalette.LIGHT, 0.95f * lf), wLine * 1.6f, cap = StrokeCap.Butt)
    stroke(pa, s(AuraPalette.LIGHT, 0.22f * boost), wLine * 5f, plus = true, cap = StrokeCap.Butt)

    // 6) figura interna do elemento
    innerFigure(rr, ra, rb, boost, lf, wLine)

    // 7) núcleo
    glow(ox, oy, rr * 0.2f, rr * 0.2f * GROUND_FLAT, s(AuraPalette.HOT, (0.7f + 0.3f * breath) * boost))
    ringFull(pa, rr * (0.1f + 0.02f * breath))
    stroke(pa, s(AuraPalette.HOT, 0.9f * lf), wLine)

    // 8) ondas pulsando do centro para fora (para dentro nas Trevas)
    val period = wavePeriod(tp)
    val waves = n(2, 1)
    for (k in 0 until waves) {
        val u0 = tt / period + k.toFloat() / waves
        val u = u0 - floor(u0)
        val pr = if (tp == AuraTipo.TREVAS) 1f - u else u
        val a = (1f - u) * (1f - u) * 0.85f * boost
        val rw = rr * (0.12f + 0.88f * pr)
        ringFull(pa, rw)
        stroke(pa, s(AuraPalette.LIGHT, a * 0.55f), wLine * 3f, plus = true)
        stroke(pa, s(AuraPalette.HOT, a), wLine)
    }
    if (pulse > 0.04f) {
        val rw = rr * (0.25f + 0.85f * (1f - pulse))
        ringFull(pa, rw)
        stroke(pa, s(AuraPalette.LIGHT, pulse * 0.7f), wLine * 5f, plus = true)
        stroke(pa, s(AuraPalette.HOT, pulse), wLine * 1.6f)
    }

    ornaments(rr, ra, boost, lf)
}

/** Figura central do círculo mágico: cada elemento tem a sua geometria. */
private fun AuraPen.innerFigure(rr: Float, ra: Float, rb: Float, boost: Float, lf: Float, wLine: Float) {
    val pa = path
    val r0 = 0.56f * rr
    val hot = s(AuraPalette.HOT, 0.95f * lf)
    val light = s(AuraPalette.LIGHT, 0.8f * lf)
    val glowC = s(AuraPalette.LIGHT, 0.26f * boost)
    when (tipo) {
        AuraTipo.FOGO -> {
            starPath(pa, r0, 8, 3, ra * 2f)
            stroke(pa, glowC, wLine * 3.2f, plus = true); stroke(pa, hot, wLine)
        }
        AuraTipo.TROVAO -> {
            val j = if (reduced) 0f else floor(t * 14f) * 0.37f
            starPath(pa, r0, 6, 2, ra * 3f + 0.02f * sin(j))
            stroke(pa, glowC, wLine * 3.2f, plus = true); stroke(pa, hot, wLine)
            ringFull(pa, r0 * 0.55f); stroke(pa, light, wLine * 0.8f)
        }
        AuraTipo.GELO -> {
            starPath(pa, r0, 6, 2, ra * 2f)
            stroke(pa, glowC, wLine * 3.2f, plus = true); stroke(pa, hot, wLine)
            pa.reset()
            for (i in 0 until 6) {
                val th = TAU * (ra * 2f + i / 6f)
                pa.moveTo(ox, oy); pa.lineTo(ox + r0 * cos(th), oy + r0 * sin(th) * GROUND_FLAT)
            }
            stroke(pa, light, wLine * 0.8f)
        }
        AuraTipo.LUZ -> {
            starPath(pa, r0, 8, 3, ra * 2f)
            stroke(pa, glowC, wLine * 3.2f, plus = true); stroke(pa, hot, wLine)
            ringFull(pa, r0 * 0.45f); stroke(pa, light, wLine * 0.8f)
        }
        AuraTipo.TREVAS -> {
            starPath(pa, r0, 5, 2, ra * 2f + 0.25f)
            stroke(pa, glowC, wLine * 3.2f, plus = true); stroke(pa, hot, wLine)
        }
        AuraTipo.VENTO -> {
            pa.reset()
            for (arm in 0 until 3) {
                for (sIdx in 0..20) {
                    val f = sIdx / 20f
                    val th = TAU * (arm / 3f + ra * 3f) + f * 3.4f
                    val x = ox + r0 * f * cos(th)
                    val y = oy + r0 * f * sin(th) * GROUND_FLAT
                    if (sIdx == 0) pa.moveTo(x, y) else pa.lineTo(x, y)
                }
            }
            stroke(pa, glowC, wLine * 3.2f, plus = true); stroke(pa, hot, wLine)
        }
        AuraTipo.COSMICO -> {
            starPath(pa, r0, 3, 1, ra * 2f)
            stroke(pa, glowC, wLine * 3.2f, plus = true); stroke(pa, light, wLine)
            starPath(pa, r0, 3, 1, ra * 2f + 0.5f)
            stroke(pa, light, wLine * 0.8f)
            for (k in 0 until 3) {
                val th = TAU * (rb * 2f + k / 3f)
                dot(ox + rr * 0.7f * cos(th), oy + rr * 0.7f * sin(th) * GROUND_FLAT, rr * 0.022f, glowC, hot)
            }
        }
        AuraTipo.DRACONICA -> {
            starPath(pa, r0, 7, 3, ra * 2f)
            stroke(pa, glowC, wLine * 3.4f, plus = true); stroke(pa, hot, wLine)
            starPath(pa, r0 * 0.5f, 3, 1, -ra * 3f + 0.1f)
            stroke(pa, p(AuraPalette.LIGHT, 0.9f * lf), wLine * 1.2f)
        }
        AuraTipo.NENHUMA -> {}
    }
}

/** Detalhes que fazem cada círculo "viver": chamas, arcos curtos, espinhos, feixes de luz nos nós do anel. */
private fun AuraPen.ornaments(rr: Float, ra: Float, boost: Float, lf: Float) {
    val tp = tipo
    val pa = path
    val count = n(8, 6)
    val ts = t
    for (k in 0 until count) {
        val th = TAU * (k.toFloat() / count + ra)
        val nx = ox + rr * 0.985f * cos(th)
        val ny = oy + rr * 0.985f * sin(th) * GROUND_FLAT
        val hh = rr * (0.095f + 0.05f * hash(k * 13 + (ts * 5f).toInt()))
        val wv = sin(ts * 3f + k * 1.7f)
        when (tp) {
            AuraTipo.FOGO -> {
                pa.reset()
                pa.moveTo(nx - hh * 0.2f, ny)
                pa.cubicTo(nx - hh * 0.3f, ny - hh * 0.5f, nx + wv * hh * 0.2f, ny - hh * 0.7f, nx + wv * hh * 0.25f, ny - hh * 1.4f)
                pa.cubicTo(nx + hh * 0.1f, ny - hh * 0.6f, nx + hh * 0.3f, ny - hh * 0.4f, nx + hh * 0.2f, ny)
                pa.close()
                fill(pa, p(AuraPalette.MAIN, 0.62f * lf)); fill(pa, s(AuraPalette.HOT, 0.4f * lf), plus = true)
                glow(nx, ny - hh * 0.5f, hh * 0.9f, hh * 0.9f, p(AuraPalette.LIGHT, 0.3f * boost))
            }
            AuraTipo.TROVAO -> {
                val nx2 = ox + rr * 0.985f * cos(th + TAU / count)
                val ny2 = oy + rr * 0.985f * sin(th + TAU / count) * GROUND_FLAT
                if (AuraArcs.hash(k * 7 + (ts / 0.11f).toInt() * 31) < 0.55f) {
                    pa.reset(); pa.moveTo(nx, ny)
                    for (q in 1..5) {
                        val f = q / 6f
                        val jx = (AuraArcs.hash(k * 5 + q + (ts / 0.11f).toInt() * 17) - 0.5f) * rr * 0.07f
                        val jy = (AuraArcs.hash(k * 9 + q + (ts / 0.11f).toInt() * 13) - 0.5f) * rr * 0.1f
                        pa.lineTo(nx + (nx2 - nx) * f + jx, ny + (ny2 - ny) * f - abs(jy))
                    }
                    pa.lineTo(nx2, ny2)
                    stroke(pa, s(AuraPalette.LIGHT, 0.45f * boost), hair * 3.4f, plus = true)
                    stroke(pa, s(AuraPalette.HOT, 0.95f * lf), hair * 1.3f)
                }
                sparkle(nx, ny, rr * 0.05f * (0.6f + 0.4f * abs(wv)), s(AuraPalette.HOT, 0.9f * lf))
            }
            AuraTipo.GELO -> {
                pa.reset()
                pa.moveTo(nx - hh * 0.16f, ny); pa.lineTo(nx - hh * 0.1f, ny - hh * 0.7f); pa.lineTo(nx, ny - hh * 1.25f)
                pa.lineTo(nx + hh * 0.1f, ny - hh * 0.7f); pa.lineTo(nx + hh * 0.16f, ny); pa.close()
                fill(pa, p(AuraPalette.LIGHT, 0.7f * lf)); stroke(pa, s(AuraPalette.HOT, 0.9f * lf), hair)
            }
            AuraTipo.LUZ -> {
                val len = B * (0.2f + 0.12f * (0.5f + 0.5f * wv))
                pa.reset(); pa.moveTo(nx - hair * 1.4f, ny); pa.lineTo(nx + hair * 1.4f, ny); pa.lineTo(nx, ny - len); pa.close()
                val a = s(AuraPalette.HOT, 0.8f * lf)
                fillBrush(pa, Brush.verticalGradient(0f to a.copy(alpha = 0f), 1f to a, startY = ny - len, endY = ny), plus = true)
                sparkle(nx, ny, rr * 0.05f, s(AuraPalette.HOT, 0.9f * lf))
            }
            AuraTipo.TREVAS -> {
                pa.reset(); pa.moveTo(nx, ny)
                pa.cubicTo(nx + wv * hh * 0.5f, ny - hh * 0.5f, nx - wv * hh * 0.5f, ny - hh, nx + wv * hh * 0.3f, ny - hh * 1.6f)
                stroke(pa, p(AuraPalette.OUTLINE, 0.7f * lf), hair * 3f); stroke(pa, p(AuraPalette.LIGHT, 0.55f * lf), hair)
            }
            AuraTipo.VENTO -> {
                pa.reset(); pa.moveTo(nx, ny)
                pa.quadraticBezierTo(nx + hh * 0.9f, ny - hh * 0.5f, nx + hh * 0.2f, ny - hh * 1.0f)
                stroke(pa, s(AuraPalette.HOT, 0.6f * lf), hair * 1.2f)
            }
            AuraTipo.COSMICO -> {
                val tw = 0.5f + 0.5f * wv
                sparkle(nx, ny - hh * 0.3f, rr * (0.035f + 0.04f * tw), s(AuraPalette.HOT, (0.5f + 0.5f * tw) * lf))
            }
            AuraTipo.DRACONICA -> {
                // espinho/garra escuro com fio ciano + fio de luz subindo
                val sw = if (wv > 0) 1f else -1f
                pa.reset()
                pa.moveTo(nx - hh * 0.2f, ny)
                pa.quadraticBezierTo(nx - hh * 0.1f, ny - hh * 0.9f, nx + sw * hh * 0.3f, ny - hh * 1.5f)
                pa.quadraticBezierTo(nx + hh * 0.12f, ny - hh * 0.6f, nx + hh * 0.2f, ny)
                pa.close()
                fill(pa, p(AuraPalette.OUTLINE, 0.92f * lf)); stroke(pa, s(AuraPalette.LIGHT, 0.85f * lf), hair * 1.1f)
                if (k % 2 == 0) {
                    val len = B * (0.16f + 0.12f * (0.5f + 0.5f * wv))
                    pa.reset(); pa.moveTo(nx - hair, ny); pa.lineTo(nx + hair, ny); pa.lineTo(nx, ny - len); pa.close()
                    val a = s(AuraPalette.LIGHT, 0.75f * lf)
                    fillBrush(pa, Brush.verticalGradient(0f to a.copy(alpha = 0f), 1f to a, startY = ny - len, endY = ny), plus = true)
                }
            }
            AuraTipo.NENHUMA -> {}
        }
    }
}
