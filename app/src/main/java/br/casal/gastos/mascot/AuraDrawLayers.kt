package br.casal.gastos.mascot

import androidx.compose.ui.graphics.BlendMode
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.math.sqrt

private const val TAU = (2.0 * PI).toFloat()

private fun AuraPen.cx(xB: Float): Int = (xB * B).roundToInt()

/** Camada TRASEIRA (atrás do sprite). */
internal fun AuraPen.drawBack(sim: AuraSim) {
    when (sim.tipo) {
        AuraTipo.FOGO -> fogoBack(sim)
        AuraTipo.TROVAO -> trovaoBack(sim)
        AuraTipo.GELO -> geloBack(sim)
        AuraTipo.LUZ -> luzBack(sim)
        AuraTipo.TREVAS -> trevasBack(sim)
        AuraTipo.VENTO -> ventoBack(sim)
        AuraTipo.COSMICO -> cosmicoBack(sim)
        AuraTipo.NENHUMA -> return
    }
    particles(sim, front = false)
}

/** Camada FRONTAL (na frente do sprite). */
internal fun AuraPen.drawFront(sim: AuraSim) {
    when (sim.tipo) {
        AuraTipo.TROVAO -> { crackle(sim, front = true); bolts(sim, front = true) }
        AuraTipo.TREVAS -> { vortex(sim, front = true); bolts(sim, front = true) }
        AuraTipo.VENTO -> { ribbons(sim, front = true); gusts(sim, front = true) }
        AuraTipo.GELO -> frontMist(sim)
        AuraTipo.FOGO -> frontFlicker(sim)
        else -> {}
    }
    particles(sim, front = true)
}

// =====================================================================================================
// FOGO
// =====================================================================================================

/** Uma língua de fogo: gota afunilada com ondulação, miolo quente no pé e ponta escura. */
private fun AuraPen.flameTongue(x: Float, y0: Int, h: Float, w0: Float, sway: Float, ph: Float, core: Boolean, a: Float) {
    val hc = h.toInt()
    if (hc < 3) return
    val outline = c(AuraPalette.OUTLINE)
    val shade = c(AuraPalette.SHADE)
    val mainC = c(AuraPalette.MAIN)
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)
    for (r in 0 until hc) {
        val u = r.toFloat() / hc
        val prof = (1f - u.pow(1.8f)).pow(0.8f) * (0.55f + 0.45f * sin(min(1f, u * 3.5f) * PI.toFloat() / 2f))
        val half = (w0 * prof).roundToInt()
        val bend = sway * u.pow(1.5f) * sin(t * 3.2f + ph - u * 4.2f) * B * 0.20f
        val cxr = (x + bend).roundToInt()
        rect(cxr - half - 1, y0 + r, 2 * half + 3, 1, outline, 0.9f * a)
        rect(cxr - half, y0 + r, 2 * half + 1, 1, if (u < 0.12f) shade else mainC, a)
        val h2 = (half * 0.62f).roundToInt()
        if (u < 0.92f && h2 >= 1) rect(cxr - h2, y0 + r, 2 * h2 + 1, 1, if (u > 0.7f) hot else light, a)
        val h3 = (half * 0.30f).roundToInt()
        if (core && u < 0.5f && h3 >= 1) rect(cxr - h3, y0 + r, 2 * h3 + 1, 1, hot, a)
    }
}

private fun AuraPen.fogoBack(sim: AuraSim) {
    val pulse = min(1f, sim.pulse)
    val flash = sim.flash
    bloom(0, cx(0.42f * vs), B * 0.66f, B * 0.9f * vs, 0.030f + 0.03f * pulse + 0.02f * flash, bands = n(5, 3))
    val count = n(7, 5)
    for (pass in 0 until count) {
        val i = if (pass % 2 == 0) pass / 2 else count - 1 - pass / 2
        val f = if (count == 1) 0.5f else i.toFloat() / (count - 1)
        val d = abs(2f * f - 1f)
        val x = (2f * f - 1f) * B * 0.56f + (hash(i + 5) - 0.5f) * 4f
        val ph = hash(i * 17 + 3) * TAU
        val flick = 0.82f + 0.18f * sin(t * (4.5f + hash(i + 40) * 3.5f) + ph) * sin(t * 1.3f + ph)
        val hF = (1.35f - 0.6f * d.pow(1.2f)) * (0.85f + 0.3f * hash(i + 60)) * flick * (1f + 0.30f * pulse)
        val h = B * hF * vs
        val w0 = B * (0.105f + 0.035f * hash(i + 9)) * (1f - 0.25f * d)
        val y0 = (B * 0.04f * (1f - d)).roundToInt()
        flameTongue(x, y0, h, w0, 1f, ph, core = true, a = 0.97f)
    }
}

/** Línguas baixas na frente dos pés (pequenas) para dar profundidade. */
private fun AuraPen.frontFlicker(sim: AuraSim) {
    val count = n(4, 2)
    for (i in 0 until count) {
        val f = (i + 0.5f) / count
        val x = (2f * f - 1f) * B * 0.40f
        val ph = hash(i * 5 + 77) * TAU
        val h = B * (0.17f + 0.07f * sin(t * (5f + i) + ph)) * (1f + 0.3f * sim.pulse)
        flameTongue(x, (-B * 0.03f).roundToInt(), h, B * 0.05f, 0.5f, ph, core = false, a = 0.9f)
    }
}

// =====================================================================================================
// TROVAO
// =====================================================================================================

private fun AuraPen.bolts(sim: AuraSim, front: Boolean) {
    val flick = if (((sim.time * 40f).toInt() % 3) == 0) 0.65f else 1f
    val halo = c(if (sim.tipo == AuraTipo.TREVAS) AuraPalette.MAIN else AuraPalette.SHADE)
    val outline = c(AuraPalette.OUTLINE)
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)
    val thick = if (sim.tipo == AuraTipo.TREVAS) 3 else 2
    for (b in 0 until AURA_MAX_BOLTS) {
        if (sim.boltLife[b] <= 0f) continue
        if ((sim.boltZ[b] > 0f) != front) continue
        val fade = min(1f, sim.boltLife[b] / (sim.boltMax[b] * 0.5f))
        val a = (0.4f + 0.6f * fade) * flick
        val base = b * AURA_BOLT_SEGMENTS
        val n = sim.boltN[b]
        // halo aditivo
        for (s in 0 until n) {
            val i = (base + s) * 4
            val lvl = sim.boltLvl[base + s]
            line(sim.boltSeg[i] * B, sim.boltSeg[i + 1] * B * 1f, sim.boltSeg[i + 2] * B, sim.boltSeg[i + 3] * B * 1f,
                if (lvl == 0) thick + 4 else 3, halo, 0.22f * a, BlendMode.Plus)
        }
        for (s in 0 until n) {
            val i = (base + s) * 4
            val lvl = sim.boltLvl[base + s]
            line(sim.boltSeg[i] * B, sim.boltSeg[i + 1] * B, sim.boltSeg[i + 2] * B, sim.boltSeg[i + 3] * B,
                if (lvl == 0) thick + 2 else 3, outline, 0.85f * a)
        }
        for (s in 0 until n) {
            val i = (base + s) * 4
            val lvl = sim.boltLvl[base + s]
            line(sim.boltSeg[i] * B, sim.boltSeg[i + 1] * B, sim.boltSeg[i + 2] * B, sim.boltSeg[i + 3] * B,
                if (lvl == 0) thick else 1, light, a)
        }
        for (s in 0 until n) {
            val i = (base + s) * 4
            if (sim.boltLvl[base + s] != 0) continue
            line(sim.boltSeg[i] * B, sim.boltSeg[i + 1] * B, sim.boltSeg[i + 2] * B, sim.boltSeg[i + 3] * B, 1, hot, a)
        }
    }
}

/** Arcos curtos que "crepitam" ao redor do corpo (refeitos ~14x por segundo). */
private fun AuraPen.crackle(sim: AuraSim, front: Boolean) {
    val step = if (reduced) 3 else (sim.time * 14f).toInt()
    val arcs = n(4, 2)
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)
    val shade = c(AuraPalette.SHADE)
    for (k in 0 until arcs) {
        if ((k % 2 == 0) == front) continue // metade atrás, metade na frente
        if (hash(step * 7 + k * 3) > 0.62f) continue
        val th0 = TAU * hash(step * 13 + k)
        val span = 0.5f + 0.7f * hash(step * 5 + k + 100)
        val rad = B * (0.52f + 0.16f * hash(step + k * 9))
        var lx = rad * cos(th0)
        var ly = B * 0.42f + rad * sin(th0) * 0.95f
        val segs = 7
        for (s in 1..segs) {
            val th = th0 + span * s / segs
            val jr = rad + (hash(step * 31 + k * 11 + s) - 0.5f) * B * 0.10f
            val x = jr * cos(th)
            val y = B * 0.42f + jr * sin(th) * 0.95f
            line(lx, ly, x, y, 3, shade, 0.5f, BlendMode.Plus)
            line(lx, ly, x, y, 1, light, 0.95f)
            if (s % 3 == 0) cell(x.roundToInt(), y.roundToInt(), hot, 1f)
            lx = x; ly = y
        }
    }
}

private fun AuraPen.trovaoBack(sim: AuraSim) {
    val flash = sim.flash
    bloom(0, cx(0.42f * vs), B * 0.60f, B * 0.80f * vs, 0.045f + 0.11f * flash + 0.02f * sim.pulse, bands = n(4, 3))
    // colunas de carga estática nas laterais
    val step = if (reduced) 2 else (sim.time * 16f).toInt()
    val light = c(AuraPalette.LIGHT)
    for (side in 0 until 2) {
        val x0 = (if (side == 0) -1f else 1f) * B * 0.56f
        var lx = x0
        var ly = 0f
        val segs = n(9, 6)
        for (s in 1..segs) {
            val y = s * B * 0.95f * vs / segs
            val x = x0 + (hash(step * 17 + s * 5 + side * 50) - 0.5f) * B * 0.10f
            line(lx, ly, x, y, 1, light, 0.55f * (1f - s.toFloat() / (segs + 2)))
            lx = x; ly = y
        }
    }
    crackle(sim, front = false)
    bolts(sim, front = false)
}

// =====================================================================================================
// GELO
// =====================================================================================================

/** Cristal hexagonal: prisma reto com ponta, duas faces (clara/escura), brilho e contorno. */
private fun AuraPen.crystal(x: Float, y0: Int, h: Float, halfW: Int, lean: Float, a: Float) {
    val hc = h.toInt()
    if (hc < 6) return
    val outline = c(AuraPalette.OUTLINE)
    val left = c(AuraPalette.LIGHT)
    val right = c(AuraPalette.MAIN)
    val hot = c(AuraPalette.HOT)
    val shade = c(AuraPalette.SHADE)
    val xi = x.roundToInt()
    val bodyH = (hc * 0.70f).toInt()
    // corpo reto (um retângulo por face) com leve inclinação em degraus
    val tiers = 3
    for (tr in 0 until tiers) {
        val ya = y0 + bodyH * tr / tiers
        val yb = y0 + bodyH * (tr + 1) / tiers
        val sx = xi + (lean * (tr + 0.5f) / tiers * hc).roundToInt()
        rect(sx - halfW - 1, ya, 2 * halfW + 3, yb - ya, outline, 0.9f * a)
        rect(sx - halfW, ya, halfW + 1, yb - ya, left, a)
        rect(sx + 1, ya, halfW, yb - ya, right, a)
        rect(sx - halfW, ya, 1, yb - ya, hot, 0.9f * a)
        rect(sx - halfW + 2, ya + 1, 1, max(1, yb - ya - 3), hot, 0.55f * a)
        rect(sx + halfW, ya, 1, yb - ya, shade, a)
    }
    // ponta
    val tipH = hc - bodyH
    for (r in 0 until tipH) {
        val u = r.toFloat() / tipH
        val half = (halfW * (1f - u)).roundToInt()
        val sx = xi + (lean * (bodyH + r).toFloat()).roundToInt()
        rect(sx - half - 1, y0 + bodyH + r, 2 * half + 3, 1, outline, 0.9f * a)
        rect(sx - half, y0 + bodyH + r, half + 1, 1, if (u > 0.6f) hot else left, a)
        rect(sx + 1, y0 + bodyH + r, half, 1, right, a)
    }
    cell(xi + (lean * hc).roundToInt(), y0 + hc, outline, 0.7f * a)
}

private fun AuraPen.geloBack(sim: AuraSim) {
    val pulse = min(1f, sim.pulse)
    // névoa fria rente ao chão e bloom
    bloom(0, cx(0.40f * vs), B * 0.58f, B * 0.75f * vs, 0.040f + 0.03f * pulse, bands = n(4, 3))
    val light = c(AuraPalette.LIGHT)
    val mainC = c(AuraPalette.MAIN)
    for (k in 0 until n(3, 2)) {
        val dx = sin(t * 0.30f + k * 2.1f) * B * 0.22f
        val dy = B * (0.06f + 0.05f * k)
        fillEllipse(dx.roundToInt(), dy.roundToInt(), B * (0.80f - 0.1f * k), B * (0.12f + 0.02f * k), mainC, 0.06f)
        fillEllipse(dx.roundToInt(), dy.roundToInt(), B * (0.70f - 0.1f * k), B * (0.09f + 0.02f * k), light, 0.07f, BlendMode.Plus)
    }
    // cristais crescendo do chão, em arco atrás do mascote
    val count = n(9, 6)
    for (pass in 0 until count) {
        val i = if (pass % 2 == 0) pass / 2 else count - 1 - pass / 2
        val f = if (count == 1) 0.5f else i.toFloat() / (count - 1)
        val d = abs(2f * f - 1f)
        val x = (2f * f - 1f) * B * 0.60f
        val ph = hash(i * 11 + 5) * TAU
        val grow = 0.93f + 0.07f * sin(t * 0.9f + ph) + 0.20f * pulse
        val h = B * (0.38f + 0.55f * hash(i + 21)) * (1f - 0.38f * d) * grow * vs
        val halfW = if (hash(i + 33) > 0.5f) 4 else 3
        val y0 = (B * 0.07f * (1f - d) + hash(i) * 2f).roundToInt()
        crystal(x, y0, h, halfW, (2f * f - 1f) * 0.10f, 0.97f)
    }
    // estilhaços flutuando
    val shards = n(6, 3)
    for (k in 0 until shards) {
        val th = TAU * (k.toFloat() / shards) + t * 0.22f
        if (sin(th) > 0.15f) { // lado de trás aqui; o da frente em frontMist()
            shard(th, k)
        }
    }
}

private fun AuraPen.shard(th: Float, k: Int) {
    val x = (cos(th) * B * 0.78f).roundToInt()
    val y = (B * (0.44f + 0.14f * sin(t * 0.7f + k * 1.7f) + 0.25f * sin(th))).roundToInt()
    val outline = c(AuraPalette.OUTLINE)
    val left = c(AuraPalette.LIGHT)
    val right = c(AuraPalette.MAIN)
    val hot = c(AuraPalette.HOT)
    // losango 5 de altura x 3 de largura
    rect(x - 1, y - 3, 3, 1, outline, 0.9f); rect(x - 2, y - 2, 5, 5, outline, 0.9f); rect(x - 1, y + 3, 3, 1, outline, 0.9f)
    rect(x, y - 2, 1, 5, left, 1f); rect(x - 1, y - 1, 1, 3, left, 1f); rect(x + 1, y - 1, 1, 3, right, 1f)
    cell(x, y + 1, hot, 1f)
}

private fun AuraPen.frontMist(sim: AuraSim) {
    val light = c(AuraPalette.LIGHT)
    val mainC = c(AuraPalette.MAIN)
    val dx = sin(t * 0.37f + 1f) * B * 0.2f
    fillEllipse(dx.roundToInt(), (-B * 0.03f).roundToInt(), B * 0.75f, B * 0.07f, mainC, 0.05f)
    fillEllipse(dx.roundToInt(), (-B * 0.03f).roundToInt(), B * 0.62f, B * 0.05f, light, 0.06f, BlendMode.Plus)
    val shards = n(6, 3)
    for (k in 0 until shards) {
        val th = TAU * (k.toFloat() / shards) + t * 0.22f
        if (sin(th) <= 0.15f) shard(th, k)
    }
}

// =====================================================================================================
// LUZ
// =====================================================================================================

private fun AuraPen.featherSegments(x0: Float, y0: Float, ang: Float, len: Float, a: Float) {
    val outline = c(AuraPalette.OUTLINE)
    val mainC = c(AuraPalette.MAIN)
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)
    val dx = cos(ang)
    val dy = sin(ang)
    val p1x = x0 + dx * len * 0.42f; val p1y = y0 + dy * len * 0.42f
    val p2x = x0 + dx * len * 0.78f; val p2y = y0 + dy * len * 0.78f
    val p3x = x0 + dx * len; val p3y = y0 + dy * len
    line(x0, y0, p1x, p1y, 7, outline, 0.8f * a)
    line(p1x, p1y, p2x, p2y, 5, outline, 0.8f * a)
    line(p2x, p2y, p3x, p3y, 3, outline, 0.8f * a)
    line(x0, y0, p1x, p1y, 5, mainC, a)
    line(x0, y0, p1x, p1y, 3, light, a)
    line(p1x, p1y, p2x, p2y, 3, light, a)
    line(p2x, p2y, p3x, p3y, 1, hot, a)
}

private fun AuraPen.wing(side: Float, pulse: Float) {
    val nF = n(6, 4)
    val sx = side * B * 0.13f
    val sy = B * 0.56f * vs.coerceAtLeast(0.85f)
    val flap = sin(t * 1.6f) // abre/fecha devagar
    for (k in 0 until nF) {
        val f = k.toFloat() / (nF - 1)
        // do mais baixo (quase horizontal) ao mais alto (quase vertical)
        val deg = 8f + f * 78f + flap * 7f * (0.4f + 0.6f * f) + pulse * 10f
        val ang = Math.toRadians(deg.toDouble()).toFloat()
        val dirx = if (side > 0f) cos(ang) else -cos(ang)
        val len = B * (0.42f + 0.34f * sin(f * 2.4f + 0.35f)) * (1f + 0.15f * pulse)
        val a2 = atan2f(sin(ang), dirx)
        featherSegments(sx, sy, a2, len, 0.88f)
    }
}

private fun atan2f(y: Float, x: Float): Float = kotlin.math.atan2(y, x)

private fun AuraPen.luzBack(sim: AuraSim) {
    val pulse = min(1f, sim.pulse)
    bloom(0, cx(0.5f * vs), B * 0.62f, B * 0.9f * vs, 0.050f + 0.04f * pulse, bands = n(4, 3))
    // feixes celestiais descendo
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)
    val mainC = c(AuraPalette.MAIN)
    val beams = n(7, 5)
    val hgt = (1.25f * B * vs).toInt()
    val segs = 8
    for (k in 0 until beams) {
        val f = if (beams == 1) 0.5f else k.toFloat() / (beams - 1)
        val ph = hash(k * 7 + 2) * TAU
        val bx = ((2f * f - 1f) * B * 0.78f + sin(t * 0.25f + ph) * B * 0.04f).roundToInt()
        val bw = (B * (0.025f + 0.03f * hash(k + 60))).roundToInt().coerceAtLeast(2)
        val shimmer = 0.55f + 0.45f * sin(t * 1.2f + ph)
        val tilt = 0.10f * (1f - 2f * f)
        for (sgi in 0 until segs) {
            val y = (hgt * sgi.toFloat() / segs).roundToInt()
            val hh = (hgt / segs) + 1
            val u = (sgi + 1f) / segs // mais forte no alto
            val a = (0.03f + 0.12f * u * u) * shimmer * (if (u > 0.8f) (1f - u) / 0.2f else 1f)
            val x = bx + (-tilt * y).roundToInt()
            rect(x - bw, y, 2 * bw + 1, hh, mainC, a * 0.9f, quant = false)
            rect(x - bw, y, 2 * bw + 1, hh, light, a, BlendMode.Plus, quant = false)
            rect(x - bw / 2, y, bw + 1, hh, hot, a * 1.1f, BlendMode.Plus, quant = false)
        }
    }
    // asas etéreas
    val flapPulse = pulse
    wing(1f, flapPulse)
    wing(-1f, flapPulse)
    // halo dourado sobre a cabeça
    val hy = (B * 1.02f * vs.coerceAtLeast(0.9f)).roundToInt()
    ring(0, hy, B * 0.17f, B * 0.055f, 0, 1f, 0f, 3, c(AuraPalette.OUTLINE), 0.8f)
    ring(0, hy, B * 0.17f, B * 0.055f, 0, 1f, 0f, 1, hot, 0.95f)
    ring(0, hy, B * 0.17f, B * 0.055f, 0, 1f, 0f, 3, light, 0.25f, BlendMode.Plus)
}

// =====================================================================================================
// TREVAS
// =====================================================================================================

private fun AuraPen.blob(x: Int, y: Int, r: Int, a: Float) {
    val body = c(if (dark) AuraPalette.SHADE else AuraPalette.OUTLINE)
    val rim = c(if (dark) AuraPalette.OUTLINE else AuraPalette.LIGHT)
    disc(x, y, r, rim, a * 0.9f)
    disc(x + 1, y - 1, max(1, r - 1), body, a)
}

/** Braços do vórtice: espirais de fumaça sombria subindo em funil. */
private fun AuraPen.vortex(sim: AuraSim, front: Boolean) {
    val arms = n(3, 3)
    val steps = n(26, 16)
    val dir = 1f
    for (arm in 0 until arms) {
        for (s in 0 until steps) {
            val f = s.toFloat() / steps
            val th = TAU * (arm.toFloat() / arms) + t * 1.1f * dir + f * 5.2f
            val z = sin(th)
            if ((z > 0f) != front) continue
            val rad = B * (0.11f + 0.64f * f.pow(0.85f))
            val x = (rad * cos(th)).roundToInt()
            val y = (B * (0.03f + 0.86f * f) * vs).roundToInt()
            val env = sin(f * PI.toFloat()).pow(0.7f)
            val r = 1 + (f * 3.2f).toInt()
            blob(x, y, r, 0.9f * env)
        }
    }
}

private fun AuraPen.trevasBack(sim: AuraSim) {
    val flash = sim.flash
    val pulse = min(1f, sim.pulse)
    val body = c(if (dark) AuraPalette.SHADE else AuraPalette.OUTLINE)
    // massa escura central + brilho arroxeado por baixo
    fillEllipse(0, cx(0.42f), B * 0.36f, B * 0.50f * vs, body, 0.30f)
    fillEllipse(0, cx(0.42f), B * 0.24f, B * 0.36f * vs, body, 0.30f)
    bloom(0, cx(0.42f * vs), B * 0.62f, B * 0.82f * vs, 0.040f + 0.10f * flash + 0.02f * pulse, bands = n(4, 3))
    vortex(sim, front = false)
    bolts(sim, front = false)
}

// =====================================================================================================
// VENTO
// =====================================================================================================

/** Fitas de vento em hélice em volta do corpo. */
private fun AuraPen.ribbons(sim: AuraSim, front: Boolean) {
    val nR = n(4, 3)
    val steps = n(30, 20)
    val outline = c(AuraPalette.OUTLINE)
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)
    for (j in 0 until nR) {
        var lx = 0f
        var ly = 0f
        var lz = 0f
        for (s in 0..steps) {
            val f = s.toFloat() / steps
            val th = TAU * (j.toFloat() / nR) + t * 1.5f + f * TAU * 1.15f
            val rad = B * (0.50f + 0.10f * sin(f * PI.toFloat())) + sin(t * 2f + j) * B * 0.02f
            val x = rad * cos(th)
            val y = B * (0.02f + 1.0f * f) * vs
            val z = sin(th)
            if (s > 0 && ((z + lz) > 0f) == front) {
                val env = sin(f * PI.toFloat())
                val a = 0.95f * env
                val th2 = if (env > 0.55f) 2 else 1
                line(lx, ly, x, y, th2 + 2, outline, 0.55f * a)
                line(lx, ly, x, y, th2, if (f > 0.5f) hot else light, a)
            }
            lx = x; ly = y; lz = z
        }
    }
}

/** Rajadas horizontais (traços finos) cruzando o quadro. */
private fun AuraPen.gusts(sim: AuraSim, front: Boolean) {
    val count = n(6, 3)
    val hot = c(AuraPalette.HOT)
    val light = c(AuraPalette.LIGHT)
    for (k in 0 until count) {
        if ((k % 2 == 0) == front) continue
        val sp = 0.9f + 0.9f * hash(k + 70)
        val u = (t * sp * 0.35f + hash(k * 3 + 1)).let { it - floor(it) }
        val x = (-1.3f + 2.6f * u) * B
        val y = B * (0.10f + 0.85f * hash(k * 9 + 4)) + sin(t * 3f + k) * 1.5f
        val len = (B * (0.14f + 0.12f * hash(k + 2))).roundToInt()
        val env = sin(u * PI.toFloat())
        line(x - len, y, x, y, 1, light, 0.8f * env)
        line(x - len / 3, y, x, y, 1, hot, env)
    }
}

private fun AuraPen.ventoBack(sim: AuraSim) {
    bloom(0, cx(0.45f * vs), B * 0.58f, B * 0.72f * vs, 0.035f + 0.03f * sim.pulse, bands = n(4, 3))
    ribbons(sim, front = false)
    gusts(sim, front = false)
}

// =====================================================================================================
// COSMICO
// =====================================================================================================

private val CONST_A = floatArrayOf(-0.78f, 0.62f, -0.55f, 0.95f, -0.36f, 0.78f, -0.20f, 1.12f, -0.62f, 0.38f, -0.88f, 0.22f)
private val CONST_B = floatArrayOf(0.80f, 0.42f, 0.56f, 0.80f, 0.34f, 0.60f, 0.62f, 1.10f, 0.92f, 0.78f)

private fun AuraPen.constellation(pts: FloatArray, seedOff: Int, a: Float) {
    val light = c(AuraPalette.LIGHT, 0.1f * seedOff)
    val hot = c(AuraPalette.HOT, 0.1f * seedOff)
    val n = pts.size / 2
    val dx = sin(t * 0.12f + seedOff) * B * 0.03f
    var lx = 0f
    var ly = 0f
    for (i in 0 until n) {
        val x = pts[i * 2] * B + dx
        val y = pts[i * 2 + 1] * B * min(1f, vs + 0.1f)
        if (i > 0) { // linha pontilhada
            val steps = (max(abs(x - lx), abs(y - ly))).toInt()
            var k = 0
            while (k <= steps) {
                val f = if (steps == 0) 0f else k.toFloat() / steps
                cell((lx + (x - lx) * f).roundToInt(), (ly + (y - ly) * f).roundToInt(), light, 0.55f * a)
                k += 3
            }
        }
        val tw = 0.5f + 0.5f * sin(t * 2.6f + i * 1.9f + seedOff)
        sparkle(x.roundToInt(), y.roundToInt(), if (tw > 0.6f) 2 else 1, light, hot, a * (0.6f + 0.4f * tw))
        lx = x; ly = y
    }
}

private fun AuraPen.cosmicoBack(sim: AuraSim) {
    val pulse = min(1f, sim.pulse)
    // nebulosa em duas cores
    bloom(0, cx(0.45f * vs), B * 0.70f, B * 0.85f * vs, 0.045f + 0.03f * pulse, bands = n(4, 3))
    fillEllipse(cx(-0.32f), cx(0.62f * vs), B * 0.34f, B * 0.28f, c(AuraPalette.LIGHT, 0.30f), 0.060f, BlendMode.Plus)
    fillEllipse(cx(0.34f), cx(0.28f * vs), B * 0.30f, B * 0.30f, c(AuraPalette.MAIN, 0.62f), 0.070f, BlendMode.Plus)
    // roda arcana vertical atrás do corpo
    val wr = B * 0.64f
    val wy = cx(0.50f * vs)
    val outline = c(AuraPalette.OUTLINE)
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)
    val mainC = c(AuraPalette.MAIN)
    val rot = t * 0.035f
    ring(0, wy, wr, wr, 40, 0.70f, rot, 3, outline, 0.7f)
    ring(0, wy, wr, wr, 40, 0.70f, rot, 1, mainC, 0.95f)
    ring(0, wy, wr * 0.82f, wr * 0.82f, 0, 1f, 0f, 1, light, 0.55f)
    ring(0, wy, wr * 0.60f, wr * 0.60f, 18, 0.55f, -rot * 1.6f, 1, light, 0.8f)
    val glyphs = n(10, 7)
    for (i in 0 until glyphs) {
        val th = TAU * (i.toFloat() / glyphs - rot * 1.3f)
        val gx = (wr * 0.91f * cos(th)).roundToInt()
        val gy = wy + (wr * 0.91f * sin(th)).roundToInt()
        glyph(gx, gy, i * 5 + 3, hot, 0.8f)
    }
    starPoly(0, wy, wr * 0.58f, wr * 0.58f, 7, 3, -rot * 2f, 1, light, 0.7f)
    constellation(CONST_A, 0, 0.9f)
    if (!compact) constellation(CONST_B, 3, 0.9f)
}

// =====================================================================================================
// Partículas (todas as camadas)
// =====================================================================================================

private fun AuraPen.particles(sim: AuraSim, front: Boolean) {
    val pool = sim.pool
    val tipo = sim.tipo
    for (i in 0 until pool.capacity) {
        if (!pool.alive[i]) continue
        if ((pool.z[i] > 0f) != front) continue
        val env = sim.envelope(i)
        if (env < 0.04f) continue
        val x = (pool.x[i] * B).roundToInt()
        val y = (pool.y[i] * B).roundToInt()
        val ph = pool.seed[i]
        val lf = sim.lifeFrac(i)
        when (tipo) {
            AuraTipo.FOGO -> {
                val tone = when {
                    lf < 0.25f -> AuraPalette.HOT
                    lf < 0.55f -> AuraPalette.LIGHT
                    lf < 0.8f -> AuraPalette.MAIN
                    else -> AuraPalette.SHADE
                }
                val big = pool.size[i] > 0.5f
                val n1 = if (big) 2 else 1
                rect(x - 1, y - 1, n1 + 2, n1 + 2, c(AuraPalette.OUTLINE), 0.45f * env)
                rect(x, y, n1, n1, c(tone, ph), env)
            }
            AuraTipo.TROVAO -> {
                val flick = if (((t * 30f).toInt() + i) % 3 == 0) 0.5f else 1f
                cell(x, y, c(AuraPalette.HOT), env * flick)
                if (pool.size[i] > 0.5f) {
                    cell(x + 1, y, c(AuraPalette.LIGHT), env * flick); cell(x - 1, y, c(AuraPalette.LIGHT), env * flick)
                    cell(x, y + 1, c(AuraPalette.LIGHT), env * flick); cell(x, y - 1, c(AuraPalette.LIGHT), env * flick)
                }
            }
            AuraTipo.GELO -> if (pool.kind[i] == 0) {
                val big = pool.size[i] > 0.5f
                val shadeC = c(AuraPalette.OUTLINE)
                if (big) {
                    for (d in 1..2) { cell(x + d, y - 1, shadeC, 0.4f * env); }
                    sparkle(x, y, 2, c(AuraPalette.LIGHT), c(AuraPalette.HOT), env)
                    cell(x - 1, y - 1, c(AuraPalette.MAIN), env); cell(x + 1, y - 1, c(AuraPalette.MAIN), env)
                    cell(x - 1, y + 1, c(AuraPalette.MAIN), env); cell(x + 1, y + 1, c(AuraPalette.MAIN), env)
                } else {
                    cell(x + 1, y - 1, shadeC, 0.4f * env)
                    sparkle(x, y, 1, c(AuraPalette.LIGHT), c(AuraPalette.HOT), env)
                }
            } else {
                val tw = 0.5f + 0.5f * sin(pool.age[i] * 9f + ph * TAU)
                cell(x, y, c(AuraPalette.HOT), env * tw)
            }
            AuraTipo.LUZ -> if (pool.kind[i] == 0) {
                val ang = (-60f + 40f * sin(pool.age[i] * 1.2f + ph * TAU)) * PI.toFloat() / 180f
                val len = 7f + 3f * pool.size[i]
                val tx = x + cos(ang) * len
                val ty = y + sin(ang) * len
                line(x.toFloat(), y.toFloat(), tx, ty, 4, c(AuraPalette.OUTLINE), 0.55f * env)
                line(x.toFloat(), y.toFloat(), tx, ty, 2, c(AuraPalette.LIGHT), env)
                line(x + (tx - x) * 0.5f, y + (ty - y) * 0.5f, tx, ty, 1, c(AuraPalette.HOT), env)
            } else {
                val tw = 0.5f + 0.5f * sin(pool.age[i] * 6f + ph * TAU)
                sparkle(x, y, if (pool.size[i] > 0.5f && tw > 0.6f) 2 else 1, c(AuraPalette.LIGHT), c(AuraPalette.HOT), env * (0.4f + 0.6f * tw))
            }
            AuraTipo.TREVAS -> if (pool.kind[i] == 0) {
                val r = 2 + (pool.size[i] * 2.4f).toInt() + (lf * 3f).toInt()
                blob(x, y, r, 0.8f * env)
            } else {
                val flick = if (((t * 20f).toInt() + i) % 4 == 0) 0.5f else 1f
                cell(x, y, c(AuraPalette.OUTLINE), 0.6f * env)
                cell(x, y + 1, c(AuraPalette.HOT), env * flick)
                if (pool.size[i] > 0.5f) cell(x + 1, y + 1, c(AuraPalette.LIGHT), env * flick)
            }
            AuraTipo.VENTO -> {
                val v = ((pool.age[i] * 5f + ph * 4f).toInt()) and 3
                val body = c(AuraPalette.MAIN, ph)
                val tip = c(AuraPalette.HOT, ph)
                val ol = c(AuraPalette.OUTLINE, ph)
                val thick = if (pool.size[i] > 0.5f) 2 else 1
                when (v) {
                    0 -> { rect(x - 2, y - 1, 5, thick + 2, ol, 0.5f * env); rect(x - 1, y, 3, thick, body, env); cell(x + 2, y, tip, env) }
                    1 -> { for (d in -1..1) cell(x + d, y + d, if (d == 1) tip else body, env); cell(x, y + 1, body, env) }
                    2 -> { rect(x - 1, y - 2, 3, 5, ol, 0.5f * env); rect(x, y - 1, thick, 3, body, env); cell(x, y + 1, tip, env) }
                    else -> { for (d in -1..1) cell(x + d, y - d, if (d == -1) tip else body, env); cell(x, y - 1, body, env) }
                }
            }
            AuraTipo.COSMICO -> if (pool.kind[i] == 0) {
                val tw = 0.5f + 0.5f * sin(t * 3f + ph * TAU * 2f)
                val r = if (pool.size[i] > 0.7f && tw > 0.5f) 3 else if (tw > 0.55f) 2 else 1
                sparkle(x, y, r, c(AuraPalette.LIGHT, ph), c(AuraPalette.HOT, ph), (0.45f + 0.55f * tw))
            } else {
                // estrela cadente: cabeça quente e rastro que se apaga
                val vx = pool.vx[i]
                val vy = pool.vy[i]
                val l = sqrt(vx * vx + vy * vy).coerceAtLeast(0.01f)
                val ux = vx / l
                val uy = vy / l
                for (k in 0 until 16) {
                    val f = k / 16f
                    val tx = x - ux * k * 1.6f
                    val ty = y - uy * k * 1.6f
                    cell(tx.roundToInt(), ty.roundToInt(), if (k < 4) c(AuraPalette.HOT) else c(AuraPalette.LIGHT, ph), env * (1f - f))
                }
                rect(x, y, 2, 2, c(AuraPalette.HOT), env)
            }
            AuraTipo.NENHUMA -> {}
        }
    }
}
