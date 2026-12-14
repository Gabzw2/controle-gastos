package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.clipRect
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.math.sqrt

/*
 * Camadas traseira e frontal da aura. Ordem na traseira: brilho de fundo -> ondas de energia -> assinatura do elemento
 * (chamas, cristais, raios, fumaça, espirais, nebulosa) -> arcos elétricos -> raios fortes -> partículas de trás.
 * Frontal: assinatura da frente (névoa, labaredas baixas, espirais) -> arcos -> raios -> partículas da frente.
 * Coordenadas "B": alturas de corpo (X lateral, Y para cima); [AuraPen.X]/[AuraPen.Y] convertem para a tela.
 */

internal fun AuraPen.drawBack(sim: AuraSim) {
    if (tipo == AuraTipo.DRACONICA) return drawBackDraconica(sim)
    halo(sim)
    waves(sim)
    signatureBack(sim)
    arcs(sim, front = false)
    bolts(sim, front = false)
    particles(sim, front = false)
}

internal fun AuraPen.drawFront(sim: AuraSim) {
    if (tipo == AuraTipo.DRACONICA) return drawFrontDraconica()
    signatureFront(sim)
    arcs(sim, front = true)
    bolts(sim, front = true)
    particles(sim, front = true)
}

// ----------------------------------------------------------------------------------------------------- fundo

private fun AuraPen.halo(sim: AuraSim) {
    val breath = organic(0f)
    val boost = 1f + 0.5f * sim.flash + 0.4f * min(1f, sim.pulse)
    val cx = ox
    val cy = Y(0.5f)
    val r = 0.72f * B * (1f + 0.06f * (breath - 0.5f))
    if (tipo == AuraTipo.DRACONICA || tipo == AuraTipo.TREVAS) {
        glow(cx, cy, r * 1.2f * sx, r * 1.3f * sy, p(AuraPalette.OUTLINE, 0.7f), plus = false) // energia sombria
        // bancos de névoa sombria que sobem e giram devagar atrás do corpo
        for (k in 0 until n(4, 3)) {
            val th = t * 0.22f + k * 1.7f
            glow(ox + cos(th) * 0.36f * B * sx, Y(0.38f + 0.2f * sin(th * 1.3f)) , 0.38f * B * sx, 0.3f * B * sy, p(AuraPalette.SHADE, 0.4f), plus = false)
        }
        glow(cx, Y(0.1f), 0.7f * B * sx, 0.2f * B * sy, p(AuraPalette.MAIN, 0.3f * (0.7f + 0.3f * breath)))
    }
    glow(cx, cy, r * sx, r * 1.1f * sy, p(AuraPalette.MAIN, (0.20f + 0.08f * breath) * boost))
    glow(cx, cy, r * 0.5f * sx, r * 0.6f * sy, s(AuraPalette.LIGHT, (0.10f + 0.06f * breath) * boost))
}

private fun AuraPen.waves(sim: AuraSim) {
    val period = wavePeriod(tipo) * 1.25f
    val k = n(3, 2)
    val cx = ox
    val cy = Y(0.46f)
    val pulse = min(1f, sim.pulse)
    scope.clipRect(0f, 0f, w, oy + 0.03f * B) {
        for (i in 0 until k) {
            val u0 = t / period + i.toFloat() / k
            val u = u0 - floor(u0)
            val r = (0.26f + 0.78f * u) * B
            val a = (1f - u) * (1f - u) * (0.6f + 0.5f * pulse)
            ringPx(path, cx, cy, r * sx, r * sy)
            // atenuado: o anel expansivo sugere energia sem desenhar um aro branco grosso em volta do corpo
            stroke(path, s(AuraPalette.LIGHT, a * 0.14f), hair * (3f + 3f * (1f - u)), plus = true)
            stroke(path, s(AuraPalette.MAIN, a * 0.32f), hair * (0.9f + 0.8f * (1f - u)), plus = true)
        }
        if (pulse > 0.04f) {
            val r = (0.3f + 0.8f * (1f - pulse)) * B
            ringPx(path, cx, cy, r * sx, r * sy)
            stroke(path, s(AuraPalette.LIGHT, pulse * 0.4f), hair * 2f, plus = true)
        }
    }
}

/** Elipse de centro/raios em px, em 56 passos. */
internal fun AuraPen.ringPx(pa: Path, cx: Float, cy: Float, rx: Float, ry: Float) {
    pa.reset()
    val steps = 56
    for (i in 0..steps) {
        val th = TAU * i / steps
        val x = cx + rx * cos(th)
        val y = cy + ry * sin(th)
        if (i == 0) pa.moveTo(x, y) else pa.lineTo(x, y)
    }
}

// ----------------------------------------------------------------------------------------------------- assinatura

private fun AuraPen.signatureBack(sim: AuraSim) {
    when (tipo) {
        AuraTipo.FOGO -> flames(sim, dragon = false)
        AuraTipo.DRACONICA -> flames(sim, dragon = true)
        AuraTipo.GELO -> crystals(sim)
        AuraTipo.LUZ -> rays(sim)
        AuraTipo.TREVAS -> smoke(sim)
        AuraTipo.VENTO -> ribbons(sim, front = false)
        AuraTipo.COSMICO -> nebula(sim)
        AuraTipo.TROVAO -> plasma(sim)
        AuraTipo.NENHUMA -> {}
    }
}

private fun AuraPen.signatureFront(sim: AuraSim) {
    when (tipo) {
        AuraTipo.FOGO -> { mist(0.16f, 0.5f); lowFlames(sim, dragon = false) }
        AuraTipo.DRACONICA -> { mist(0.3f, 1f); lowFlames(sim, dragon = true) }
        AuraTipo.TREVAS -> mist(0.3f, 1f)
        AuraTipo.GELO -> mist(0.18f, 0.35f)
        AuraTipo.VENTO -> ribbons(sim, front = true)
        AuraTipo.COSMICO -> orbitFront()
        else -> {}
    }
}

/** Corpo de uma língua de chama: base centrada em (x0, y0) de meia largura [wd], altura [hh], ponta deslocada [sway]. */
private fun AuraPen.tongue(pa: Path, x0: Float, y0: Float, wd: Float, hh: Float, sway: Float, curl: Float) {
    pa.reset()
    pa.moveTo(x0 - wd * 0.9f, y0)
    pa.cubicTo(x0 - wd * 1.75f + sway * 0.12f + curl * 0.2f, y0 - hh * 0.28f, x0 + sway * 0.55f - wd * 1.0f + curl, y0 - hh * 0.64f, x0 + sway, y0 - hh)
    pa.cubicTo(x0 + sway * 0.75f + wd * 0.35f + curl, y0 - hh * 0.6f, x0 + wd * 1.7f + sway * 0.1f + curl * 0.2f, y0 - hh * 0.3f, x0 + wd * 0.9f, y0)
    pa.close()
}

private fun AuraPen.vgrad(y1: Float, y0: Float, top: Color, mid: Color, bottom: Color): Brush =
    Brush.verticalGradient(0f to top, 0.5f to mid, 1f to bottom, startY = y1, endY = y0)

/** Labaredas subindo atrás do corpo. [dragon]: chamas escuras (roxo) de contorno ciano. */
private fun AuraPen.flames(sim: AuraSim, dragon: Boolean) {
    val n = n(if (dragon) 7 else 8, 5)
    val pulse = min(1f, sim.pulse)
    val baseY = oy - 0.012f * B
    val hMax = 1.1f * B * sy
    val topY = baseY - hMax
    glow(ox, baseY, 0.62f * B * sx, 0.1f * B * sy, p(AuraPalette.MAIN, 0.34f))
    val b0 = if (dragon) vgrad(topY, baseY, p(AuraPalette.SHADE, 0f), p(AuraPalette.SHADE, 0.6f), p(AuraPalette.OUTLINE, 0.97f))
    else vgrad(topY, baseY, p(AuraPalette.MAIN, 0f), p(AuraPalette.MAIN, 0.42f), p(AuraPalette.SHADE, 0.72f))
    val b1 = if (dragon) vgrad(topY, baseY, p(AuraPalette.MAIN, 0f), p(AuraPalette.MAIN, 0.3f), p(AuraPalette.MAIN, 0.5f))
    else vgrad(topY, baseY, p(AuraPalette.LIGHT, 0f), p(AuraPalette.LIGHT, 0.4f), p(AuraPalette.LIGHT, 0.62f))
    val b2 = if (dragon) vgrad(topY, baseY, s(AuraPalette.LIGHT, 0f), s(AuraPalette.LIGHT, 0.3f), s(AuraPalette.HOT, 0.6f))
    else vgrad(topY, baseY, p(AuraPalette.HOT, 0f), p(AuraPalette.HOT, 0.42f), p(AuraPalette.HOT, 0.72f))
    val edge = if (dragon) vgrad(topY, baseY, s(AuraPalette.LIGHT, 0f), s(AuraPalette.LIGHT, 0.5f), s(AuraPalette.LIGHT, 0.85f)) else null
    for (layer in 0 until 3) {
        val ls = if (layer == 0) 1f else if (layer == 1) 0.7f else 0.4f
        val hs = if (layer == 0) 1f else if (layer == 1) 0.82f else 0.58f
        for (i in 0 until n) {
            val xn = (i + 0.5f) / n * 2f - 1f
            val prof = 1f - 0.5f * xn * xn
            val hb = (0.45f + 0.55f * hash(i * 7 + 3)) * prof
            val flick = 0.88f + 0.12f * sin(t * (3.1f + hash(i) * 2.3f) + i * 1.9f)
            val hh = B * sy * (0.34f + 0.56f * hb) * flick * (1f + 0.25f * pulse) * hs * (if (dragon) 0.98f else 0.9f)
            val wd = B * sx * (if (dragon) 0.098f else 0.086f) * (0.8f + 0.4f * hash(i * 5)) * ls
            val sway = sin(t * (2f + hash(i * 3) * 1.5f) + i * 2.4f) * wd * (if (dragon) 2.7f else 2.0f)
            val curl = if (dragon) (if (i % 2 == 0) 1f else -1f) * wd * 0.95f * (0.6f + 0.4f * sin(t * 1.3f + i)) else 0f
            val cx = ox + xn * (if (dragon) 0.64f else 0.5f) * B * sx
            tongue(path, cx, baseY - (0.02f + 0.03f * hash(i * 11)) * B * (1f - abs(xn)), wd, hh, sway, curl)
            when (layer) {
                0 -> { fillBrush(path, b0); if (edge != null) strokeBrush(path, edge, hair * 1.4f, plus = true) }
                1 -> fillBrush(path, b1, plus = true)
                else -> fillBrush(path, b2, plus = true)
            }
            if (layer == 0 && i % 2 == 0) { // língua menor ao lado (cria a labareda de dois lobos)
                val sgn = if (xn < 0f) -1f else 1f
                tongue(path, cx + sgn * wd * 1.9f, baseY, wd * 0.62f, hh * 0.55f, -sgn * wd * 1.1f + sway * 0.6f, -curl * 0.5f)
                fillBrush(path, b0)
                if (edge != null) strokeBrush(path, edge, hair * 1.2f, plus = true)
            }
        }
    }
}

private fun AuraPen.lowFlames(sim: AuraSim, dragon: Boolean) {
    val n = n(4, 2)
    val baseY = oy + 0.012f * B
    val hMax = 0.24f * B * sy
    val b0 = if (dragon) vgrad(baseY - hMax, baseY, p(AuraPalette.SHADE, 0f), p(AuraPalette.SHADE, 0.5f), p(AuraPalette.OUTLINE, 0.8f))
    else vgrad(baseY - hMax, baseY, p(AuraPalette.MAIN, 0f), p(AuraPalette.MAIN, 0.4f), p(AuraPalette.MAIN, 0.7f))
    val edge = vgrad(baseY - hMax, baseY, s(AuraPalette.LIGHT, 0f), s(AuraPalette.LIGHT, 0.5f), s(AuraPalette.HOT, 0.8f))
    for (i in 0 until n) {
        val side = if (i % 2 == 0) -1f else 1f
        val xn = side * (0.5f + 0.1f * (i / 2) + 0.05f * hash(i * 5))
        val hh = B * sy * (0.1f + 0.12f * hash(i * 17 + 2)) * (0.85f + 0.15f * sin(t * 3.7f + i * 2.1f))
        val wd = B * sx * 0.036f * (0.8f + 0.4f * hash(i * 3))
        val sway = sin(t * 2.6f + i * 1.7f) * wd * 2f
        tongue(path, ox + xn * B * sx, baseY, wd, hh, sway, if (dragon) wd * (if (i % 2 == 0) 0.7f else -0.7f) else 0f)
        fillBrush(path, b0)
        strokeBrush(path, edge, hair * 1.2f, plus = true)
    }
}

/** Névoa baixa em volta dos pés (passa na frente). [k] = força, [dark] 0..1 = quanto é sombria. */
private fun AuraPen.mist(k: Float, dark: Float) {
    val c = n(3, 2)
    for (i in 0 until c) {
        val cx = ox + sin(t * 0.35f + i * 2.1f) * 0.34f * B * sx
        val cy = oy - 0.005f * B + i * 0.01f * B
        if (dark > 0.4f) glow(cx, cy, 0.46f * B * sx, 0.07f * B * sy, p(AuraPalette.SHADE, k * dark), plus = false)
        glow(cx, cy, 0.44f * B * sx, 0.06f * B * sy, s(AuraPalette.LIGHT, k * 0.35f))
    }
}

/** Cristais de gelo subindo do chão atrás do corpo. */
private fun AuraPen.crystals(sim: AuraSim) {
    val n = n(7, 5)
    val pulse = min(1f, sim.pulse)
    val y0 = oy - 0.01f * B
    glow(ox, y0, 0.6f * B * sx, 0.1f * B * sy, s(AuraPalette.LIGHT, 0.26f))
    val pa = path
    for (i in 0 until n) {
        val xn = (i + 0.5f) / n * 2f - 1f
        val grow = 0.94f + 0.06f * sin(t * 1.1f + i * 1.7f) + 0.2f * pulse
        val hh = B * sy * (0.34f + 0.52f * hash(i * 7 + 1)) * (1f - 0.3f * abs(xn)) * grow
        val wd = B * sx * (0.045f + 0.035f * hash(i * 3 + 5))
        val lean = xn * 0.07f * B * sx + (hash(i * 13) - 0.5f) * 0.05f * B * sx
        val cx = ox + xn * 0.52f * B * sx
        val by = y0 - 0.02f * B * hash(i * 9)
        // contorno
        pa.reset()
        pa.moveTo(cx - wd, by)
        pa.lineTo(cx - wd * 0.85f + lean * 0.4f, by - hh * 0.62f)
        pa.lineTo(cx + lean, by - hh)
        pa.lineTo(cx + wd * 0.85f + lean * 0.4f, by - hh * 0.62f)
        pa.lineTo(cx + wd, by)
        pa.close()
        fill(pa, p(AuraPalette.SHADE, 0.92f))
        // faceta clara (esquerda)
        path2.reset()
        path2.moveTo(cx - wd, by)
        path2.lineTo(cx - wd * 0.85f + lean * 0.4f, by - hh * 0.62f)
        path2.lineTo(cx + lean, by - hh)
        path2.lineTo(cx + lean * 0.35f, by - hh * 0.5f)
        path2.lineTo(cx - wd * 0.1f, by)
        path2.close()
        fill(path2, p(AuraPalette.LIGHT, 0.85f))
        stroke(pa, p(AuraPalette.OUTLINE, 0.85f), hair * 1.1f)
        // fio de luz na aresta
        path2.reset()
        path2.moveTo(cx - wd * 0.85f + lean * 0.4f, by - hh * 0.62f); path2.lineTo(cx + lean, by - hh)
        stroke(path2, s(AuraPalette.HOT, 0.85f), hair * 1.1f, plus = true)
        val tw = sin(t * 2.4f + i * 2.9f)
        if (tw > 0.55f) sparkle(cx + lean, by - hh, B * 0.035f * (tw - 0.3f) * 1.6f, s(AuraPalette.HOT, 0.9f))
    }
}

/** Feixes de luz saindo do peito (God rays). */
private fun AuraPen.rays(sim: AuraSim) {
    val n = n(13, 8)
    val cx = ox
    val cy = Y(0.52f)
    val pulse = min(1f, sim.pulse)
    val rmax = 1.1f * B * min(sx, sy)
    val c = s(AuraPalette.LIGHT, 0.5f + 0.2f * pulse)
    val br = Brush.radialGradient(
        0f to c.copy(alpha = c.alpha * 0.9f), 0.5f to c.copy(alpha = c.alpha * 0.45f), 1f to c.copy(alpha = 0f),
        center = Offset(cx, cy), radius = rmax,
    )
    val cs = s(AuraPalette.LIGHT, 0.26f + 0.1f * pulse)
    val brSoft = Brush.radialGradient(
        0f to cs.copy(alpha = cs.alpha * 0.9f), 0.5f to cs.copy(alpha = cs.alpha * 0.4f), 1f to cs.copy(alpha = 0f),
        center = Offset(cx, cy), radius = rmax,
    )
    val rot = t * 0.06f
    for (i in 0 until n) {
        val th = TAU * (i.toFloat() / n) + rot + 0.1f * sin(t * 0.7f + i)
        // mais fortes para cima e para os lados
        val up = 0.5f + 0.5f * (-sin(th))
        val len = rmax * (0.55f + 0.45f * hash(i * 5 + 1)) * (0.75f + 0.25f * up) * (0.92f + 0.08f * sin(t * 1.9f + i * 2f))
        val hw = (0.034f + 0.03f * hash(i * 3)) * (if (i % 2 == 0) 1f else 0.6f)
        for (pass in 0 until 2) {
            val hwp = if (pass == 0) hw * 2.4f else hw * 0.8f
            path.reset()
            path.moveTo(cx, cy)
            path.lineTo(cx + len * cos(th - hwp), cy + len * sin(th - hwp) * (sy / sx).coerceAtMost(1f))
            path.lineTo(cx + len * cos(th + hwp), cy + len * sin(th + hwp) * (sy / sx).coerceAtMost(1f))
            path.close()
            fillBrush(path, if (pass == 0) brSoft else br, plus = true)
        }
    }
    // anel-halo fino
    ringPx(path, cx, cy, 0.46f * B * sx, 0.46f * B * sy)
    stroke(path, s(AuraPalette.HOT, 0.28f), hair * 1.5f, plus = true)
}

/** Fumaça sombria subindo + anel de vórtice. */
private fun AuraPen.smoke(sim: AuraSim) {
    val n = n(11, 7)
    for (i in 0 until n) {
        val u0 = t * 0.16f + i.toFloat() / n + hash(i) * 0.3f
        val u = u0 - floor(u0)
        val side = if (i % 2 == 0) 1f else -1f
        val x = side * (0.12f + 0.32f * hash(i * 3 + 1)) * sin(u * 2.2f + i) * 1.4f + side * 0.05f
        val y = 0.04f + u * 1.0f
        val r = (0.1f + 0.14f * u + 0.04f * hash(i * 7)) * B
        val a = sin(u * 3.1416f)
        val px = X(x); val py = Y(y)
        glow(px, py, r * sx, r * sy, p(AuraPalette.OUTLINE, 0.5f * a), plus = false)
        glow(px - r * 0.12f, py - r * 0.1f, r * 0.7f * sx, r * 0.7f * sy, p(AuraPalette.MAIN, 0.14f * a))
    }
    val cy = Y(0.52f)
    val pa = path
    for (k in 0 until 2) {
        pa.reset()
        val rot = t * (0.22f + 0.1f * k) * (if (k == 0) 1f else -1f)
        val rx = (0.62f - 0.12f * k) * B * sx
        val ry = (0.17f - 0.03f * k) * B * sy
        for (d in 0 until 7) {
            val th0 = TAU * (rot + d / 7f)
            for (q in 0..6) {
                val th = th0 + 0.55f * q / 6f
                val x = ox + rx * cos(th); val y = cy + ry * sin(th)
                if (q == 0) pa.moveTo(x, y) else pa.lineTo(x, y)
            }
        }
        stroke(pa, p(AuraPalette.LIGHT, 0.5f), hair * 1.6f, plus = true)
    }
}

/** Fitas de vento em espiral em volta do corpo: metade de trás na traseira, metade da frente na frontal. */
private fun AuraPen.ribbons(sim: AuraSim, front: Boolean) {
    val arms = n(3, 2)
    val segs = 26
    for (arm in 0 until arms) {
        val th0 = TAU * arm / arms + t * (0.9f + 0.15f * arm)
        var px = 0f; var py = 0f; var pz = 0f
        for (k in 0..segs) {
            val f = k.toFloat() / segs
            val th = th0 + f * 9.2f
            val rad = (0.38f + 0.2f * sin(f * 3.14f) + 0.04f * sin(t * 1.7f + arm)) * B * sx
            val x = ox + rad * cos(th)
            val z = sin(th)
            val y = oy - (0.02f + f * 1.0f * sy) * B + z * 0.03f * B
            if (k > 0) {
                val zz = (z + pz) * 0.5f
                if ((zz < 0f) == front) {
                    val taper = sin(f * 3.1416f).coerceAtLeast(0.05f)
                    // a metade da frente some perto do centro (nao cruza o rosto) e e mais discreta
                    val edge = if (front) (abs(cos(th)) - 0.35f).coerceIn(0f, 0.65f) / 0.65f else 1f
                    val a = taper * (0.55f + 0.35f * (if (front) -zz else zz)) * (0.8f + 0.2f * sim.intensity) * (if (front) 0.45f * edge else 0.7f)
                    val wdt = hair * (1f + 3.2f * taper) * (0.7f + 0.3f * abs(zz))
                    line(px, py, x, y, s(AuraPalette.MAIN, a * 0.4f), wdt * 2.2f, plus = true)
                    line(px, py, x, y, s(AuraPalette.LIGHT, a), wdt * 0.7f, plus = true)
                }
            }
            px = x; py = y; pz = z
        }
    }
}

/** Plasma do trovão: halo elétrico vibrante em volta do corpo. */
private fun AuraPen.plasma(sim: AuraSim) {
    val cy = Y(0.5f)
    val j = 0.9f + 0.1f * sin(t * 53f)
    ringPx(path, ox, cy, 0.52f * B * sx * j, 0.62f * B * sy * j)
    stroke(path, s(AuraPalette.MAIN, 0.1f + 0.15f * sim.flash), hair * 4f, plus = true)
    stroke(path, s(AuraPalette.LIGHT, 0.14f + 0.25f * sim.flash), hair * 1f, plus = true)
}

/** Nebulosa + órbita (metade de trás). */
private fun AuraPen.nebula(sim: AuraSim) {
    val cy = Y(0.5f)
    for (k in 0 until 3) {
        val th = t * 0.18f + k * 2.1f
        val cx = ox + cos(th) * 0.22f * B * sx
        val cyy = cy + sin(th) * 0.2f * B * sy
        val c = when (k) { 0 -> p(AuraPalette.MAIN, 0.24f); 1 -> p(AuraPalette.LIGHT, 0.16f, 0.33f); else -> p(AuraPalette.SHADE, 0.3f, 0.66f) }
        glow(cx, cyy, 0.5f * B * sx, 0.55f * B * sy, c, plus = k != 2)
    }
    orbit(front = false)
    // constelação: estrelas ligadas por fios acima da cabeça
    path.reset()
    var first = true
    for (k in 0 until n(6, 4)) {
        val x = X((hash(k * 5 + 1) - 0.5f) * 1.4f)
        val y = Y(0.9f + 0.4f * hash(k * 5 + 2))
        if (first) { path.moveTo(x, y); first = false } else path.lineTo(x, y)
    }
    stroke(path, s(AuraPalette.LIGHT, 0.2f), hair * 0.9f, plus = true)
    for (k in 0 until n(6, 4)) {
        val x = X((hash(k * 5 + 1) - 0.5f) * 1.4f)
        val y = Y(0.9f + 0.4f * hash(k * 5 + 2))
        val tw = 0.5f + 0.5f * sin(t * 3f + k * 1.9f)
        sparkle(x, y, B * (0.02f + 0.02f * tw), s(AuraPalette.HOT, 0.5f + 0.5f * tw))
    }
}

private fun AuraPen.orbitPoint(th: Float, out: FloatArray) {
    out[0] = ox + 0.8f * B * sx * cos(th)
    out[1] = Y(0.42f) - 0.2f * B * sy * sin(th) // z>0 (sin>0) = parte de trás = mais alta na tela
}

private val orbTmp = FloatArray(2)

private fun AuraPen.orbit(front: Boolean) {
    path.reset()
    var pen = false
    val steps = 40
    for (i in 0..steps) {
        val th = TAU * i / steps
        val z = sin(th)
        if ((z < 0f) != front) { pen = false; continue }
        orbitPoint(th, orbTmp)
        if (!pen) { path.moveTo(orbTmp[0], orbTmp[1]); pen = true } else path.lineTo(orbTmp[0], orbTmp[1])
    }
    stroke(path, s(AuraPalette.LIGHT, if (front) 0.22f else 0.2f), hair * (if (front) 1.0f else 0.9f), plus = true)
    val th = t * 0.7f
    if ((sin(th) < 0f) == front) {
        orbitPoint(th, orbTmp)
        dot(orbTmp[0], orbTmp[1], B * 0.018f * (if (front) 1.2f else 0.8f), s(AuraPalette.LIGHT, 0.6f), s(AuraPalette.HOT, 0.95f))
    }
}

private fun AuraPen.orbitFront() = orbit(front = true)

// ----------------------------------------------------------------------------------------------------- arcos

/** Arcos elétricos ramificados que se refazem a cada ~0.1-0.2 s. Slots pares atrás, ímpares na frente. */
private fun AuraPen.arcs(sim: AuraSim, front: Boolean) {
    val ns = AuraArcs.slots(tipo, compact)
    val pulseBoost = 1f + 0.4f * min(1f, sim.pulse)
    for (slot in 0 until ns) {
        if ((slot % 2 == 1) != front) continue
        var a = AuraArcs.alpha(tipo, slot, t)
        var st = AuraArcs.step(slot, t)
        if (reduced) { a = if (slot < 2) 0.8f else 0f; st = slot * 5 + 2 }
        if (a < 0.04f) continue
        a = min(1f, a * pulseBoost)
        AuraArcs.build(tipo, slot, st, trunk, branch)
        val wdt = max(hair * 1.1f, B * 0.0065f) * (if (tipo == AuraTipo.TROVAO) 1.15f else if (tipo == AuraTipo.DRACONICA) 1.35f else 1f)
        val pa = path
        pa.reset()
        for (k in 0 until AuraArcs.TRUNK_PTS) {
            val x = X(trunk[k * 2]); val y = Y(trunk[k * 2 + 1])
            if (k == 0) pa.moveTo(x, y) else pa.lineTo(x, y)
        }
        val path2b = path2
        path2b.reset()
        for (b in 0 until AuraArcs.BRANCHES) {
            val o = b * AuraArcs.BRANCH_PTS * 2
            for (q in 0 until AuraArcs.BRANCH_PTS) {
                val x = X(branch[o + q * 2]); val y = Y(branch[o + q * 2 + 1])
                if (q == 0) path2b.moveTo(x, y) else path2b.lineTo(x, y)
            }
        }
        stroke(pa, s(AuraPalette.MAIN, 0.22f * a), wdt * 7f, plus = true)
        stroke(path2b, s(AuraPalette.MAIN, 0.18f * a), wdt * 4.5f, plus = true)
        stroke(pa, s(AuraPalette.LIGHT, 0.6f * a), wdt * 2.6f, plus = true)
        stroke(path2b, s(AuraPalette.LIGHT, 0.5f * a), wdt * 1.6f, plus = true)
        stroke(pa, s(AuraPalette.HOT, 1f * a), wdt * 1.1f)
        stroke(path2b, s(AuraPalette.HOT, 0.85f * a), wdt * 0.7f)
        // clarão no ponto de impacto (fim do tronco)
        val ex = X(trunk[(AuraArcs.TRUNK_PTS - 1) * 2]); val ey = Y(trunk[(AuraArcs.TRUNK_PTS - 1) * 2 + 1])
        glow(ex, ey, B * 0.05f, B * 0.05f, s(AuraPalette.HOT, 0.6f * a))
    }
}

/** Descargas fortes do simulador (tronco + ramos), que também disparam o clarão do rim. */
private fun AuraPen.bolts(sim: AuraSim, front: Boolean) {
    if (!(tipo == AuraTipo.TROVAO || tipo == AuraTipo.TREVAS || tipo == AuraTipo.DRACONICA)) return
    for (b in 0 until AURA_MAX_BOLTS) {
        val life = sim.boltLife[b]
        if (life <= 0f) continue
        if ((sim.boltZ[b] > 0f) != front) continue
        val fade = (life / max(sim.boltMax[b], 1e-3f)).coerceIn(0f, 1f)
        val a = (0.35f + 0.65f * fade) * (if (life > 1e8f) 1f else 1f)
        val base = b * AURA_BOLT_SEGMENTS
        val cnt = sim.boltN[b]
        path.reset(); path2.reset()
        for (k in 0 until cnt) {
            val i = (base + k) * 4
            val tgt = if (sim.boltLvl[base + k] == 0) path else path2
            tgt.moveTo(X(sim.boltSeg[i]), Y(sim.boltSeg[i + 1]))
            tgt.lineTo(X(sim.boltSeg[i + 2]), Y(sim.boltSeg[i + 3]))
        }
        val wdt = max(hair * 1.3f, B * 0.008f)
        stroke(path, s(AuraPalette.MAIN, 0.25f * a), wdt * 7f, plus = true)
        stroke(path2, s(AuraPalette.MAIN, 0.2f * a), wdt * 4f, plus = true)
        stroke(path, s(AuraPalette.LIGHT, 0.7f * a), wdt * 2.8f, plus = true)
        stroke(path2, s(AuraPalette.LIGHT, 0.55f * a), wdt * 1.6f, plus = true)
        stroke(path, s(AuraPalette.HOT, a), wdt * 1.2f)
        stroke(path2, s(AuraPalette.HOT, 0.8f * a), wdt * 0.8f)
    }
}

// ----------------------------------------------------------------------------------------------------- partículas

private fun AuraPen.particles(sim: AuraSim, front: Boolean) {
    val pool = sim.pool
    for (i in 0 until pool.capacity) {
        if (!pool.alive[i]) continue
        val z = pool.z[i]
        if ((z > 0f) != front) continue
        // profundidade: as de trás são menores, mais fracas e andam mais devagar; as da frente, maiores e nítidas
        val dk = 0.72f + 0.34f * (z + 1f)
        val px = X(pool.x[i] * (1f + 0.1f * z))
        val py = Y(pool.y[i])
        val env = sim.envelope(i) * fadeAt(px, py) * (if (front) 1f else 0.82f)
        if (env < 0.03f) continue
        val u = B * 0.0125f * dk
        val life = sim.lifeFrac(i)
        val sd = pool.seed[i]
        val big = pool.size[i] > 0.5f
        val kind = pool.kind[i]
        when (tipo) {
            AuraTipo.FOGO -> ember(px, py, u * (1.1f + (if (big) 0.9f else 0f)), life, env, dragon = false, cyan = false, sd = sd)
            AuraTipo.DRACONICA -> if (kind == 0) ember(px, py, u * (1.1f + (if (big) 0.9f else 0f)), life, env, dragon = true, cyan = big, sd = sd)
            else if (!big) streak(px, py, pool.vx[i], pool.vy[i], u, env, 0.05f) else shard(px, py, u * 1.7f, t * 2f + sd * 6f, env, cyanEdge = true)
            AuraTipo.TROVAO -> streak(px, py, pool.vx[i], pool.vy[i], u * (if (big) 1.3f else 1f), env, 0.07f)
            AuraTipo.GELO -> if (kind == 0) shard(px, py, u * (1.5f + pool.size[i] * 0.9f), t * 1.4f + sd * 6f, env, cyanEdge = false)
            else dot(px, py, u * 0.9f, s(AuraPalette.LIGHT, 0.5f * env), s(AuraPalette.HOT, 0.9f * env))
            AuraTipo.LUZ -> if (kind == 0) sparkle(px, py, u * (2.4f + 1.6f * pool.size[i]), s(AuraPalette.HOT, 0.85f * env), thin = 0.1f)
            else { dot(px, py, u * 0.9f, s(AuraPalette.LIGHT, 0.5f * env), s(AuraPalette.HOT, 0.9f * env)); if (big) sparkle(px, py, u * 2.4f, s(AuraPalette.HOT, 0.8f * env)) }
            AuraTipo.TREVAS -> if (kind == 0) {
                val r = u * (4f + 4f * life)
                glow(px, py, r, r, p(AuraPalette.OUTLINE, 0.5f * env), plus = false)
                glow(px, py, r * 0.55f, r * 0.55f, p(AuraPalette.LIGHT, 0.12f * env))
            } else dot(px, py, u * 0.9f, p(AuraPalette.LIGHT, 0.5f * env), s(AuraPalette.HOT, 0.8f * env))
            AuraTipo.VENTO -> leaf(px, py, u * (2f + (if (big) 1.2f else 0f)), pool.a[i] + 1.57f, env)
            AuraTipo.COSMICO -> if (kind == 0) {
                val tw = 0.5f + 0.5f * sin(t * 3.4f + sd * 20f)
                sparkle(px, py, u * (1.6f + 2.2f * pool.size[i]) * (0.7f + 0.5f * tw), s(AuraPalette.HOT, (0.5f + 0.5f * tw) * env, sd))
                glow(px, py, u * 3f, u * 3f, s(AuraPalette.LIGHT, 0.2f * env, sd))
            } else {
                val dx = pool.vx[i]; val dy = pool.vy[i]
                val l = sqrt(dx * dx + dy * dy).coerceAtLeast(0.01f)
                for (q in 0 until 4) {
                    val f = q * 0.07f
                    line(px - dx / l * f * B * 1f, py + dy / l * f * B * 1f, px - dx / l * (f + 0.07f) * B, py + dy / l * (f + 0.07f) * B,
                        s(AuraPalette.HOT, env * (1f - q * 0.25f)), u * (1.4f - q * 0.3f), plus = true)
                }
            }
            AuraTipo.NENHUMA -> {}
        }
    }
}

private fun AuraPen.ember(px: Float, py: Float, r: Float, life: Float, env: Float, dragon: Boolean, cyan: Boolean, sd: Float) {
    val flick = 0.75f + 0.25f * sin(t * 17f + sd * 30f)
    if (dragon) {
        if (cyan) dot(px, py, r * 1.2f, s(AuraPalette.MAIN, 0.7f * env * flick), s(AuraPalette.LIGHT, 0.95f * env))
        else dot(px, py, r * 1.3f, p(AuraPalette.MAIN, 0.75f * env * flick), p(AuraPalette.LIGHT, 0.95f * env))
    } else {
        val tone = if (life < 0.35f) AuraPalette.HOT else if (life < 0.7f) AuraPalette.LIGHT else AuraPalette.MAIN
        dot(px, py, r, p(AuraPalette.MAIN, 0.6f * env * flick), p(tone, 0.95f * env))
    }
}

private fun AuraPen.streak(px: Float, py: Float, vx: Float, vy: Float, u: Float, env: Float, tail: Float) {
    val l = sqrt(vx * vx + vy * vy).coerceAtLeast(0.05f)
    val len = B * tail * (0.6f + l)
    val ex = px - vx / l * len
    val ey = py + vy / l * len
    line(px, py, ex, ey, s(AuraPalette.LIGHT, 0.4f * env), u * 2.4f, plus = true)
    line(px, py, ex, ey, s(AuraPalette.HOT, 0.95f * env), u * 0.9f, plus = true)
}

private fun AuraPen.shard(px: Float, py: Float, r: Float, ang: Float, env: Float, cyanEdge: Boolean) {
    val pa = path
    pa.reset()
    val c = cos(ang); val sn = sin(ang)
    // losango alongado girando
    pa.moveTo(px + c * r * 1.5f, py + sn * r * 1.5f)
    pa.lineTo(px - sn * r * 0.55f, py + c * r * 0.55f)
    pa.lineTo(px - c * r, py - sn * r)
    pa.lineTo(px + sn * r * 0.55f, py - c * r * 0.55f)
    pa.close()
    fill(pa, if (cyanEdge) p(AuraPalette.OUTLINE, 0.92f * env) else p(AuraPalette.LIGHT, 0.85f * env))
    stroke(pa, if (cyanEdge) s(AuraPalette.LIGHT, 0.9f * env) else s(AuraPalette.HOT, 0.9f * env), hair, plus = cyanEdge)
}

private fun AuraPen.leaf(px: Float, py: Float, r: Float, ang: Float, env: Float) {
    val pa = path
    pa.reset()
    val c = cos(ang); val sn = sin(ang)
    pa.moveTo(px - c * r * 1.4f, py - sn * r * 1.4f)
    pa.quadraticBezierTo(px - sn * r * 0.8f, py + c * r * 0.8f, px + c * r * 1.4f, py + sn * r * 1.4f)
    pa.quadraticBezierTo(px + sn * r * 0.8f, py - c * r * 0.8f, px - c * r * 1.4f, py - sn * r * 1.4f)
    pa.close()
    fill(pa, p(AuraPalette.LIGHT, 0.85f * env))
    stroke(pa, p(AuraPalette.OUTLINE, 0.7f * env), hair)
    line(px - c * r * 1.4f, py - sn * r * 1.4f, px - c * r * 3.4f, py - sn * r * 3.4f, s(AuraPalette.HOT, 0.3f * env), hair * 1.2f, plus = true)
}

@Suppress("unused")
private fun angleOf(dx: Float, dy: Float) = atan2(dy, dx)
