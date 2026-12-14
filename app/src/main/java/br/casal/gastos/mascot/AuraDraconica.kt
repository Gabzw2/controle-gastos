package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.lerp
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/*
 * Aura DRACONICA com profundidade (Compose puro, sem android.*). Tudo é função fechada do tempo da aura ([AuraPen.t]),
 * sem estado de simulação: as partículas têm trajetória analítica e nascem de novo a cada ciclo (hash do índice + ciclo).
 *
 * - TRASEIRA (atrás do sprite): halo escuro respirando (pulse orgânico = soma de senoides incomensuráveis, nunca
 *   periódico perceptível), coroa de chamas escuras que crescem e encolhem fora de fase, arcos elétricos curtos só nas
 *   BORDAS (anel ao redor da silhueta, nunca no centro), metade de trás das órbitas/espirais, borrada e menor.
 * - CHÃO: sombra em perspectiva, placa escura, feixe de luz girando, anéis/runas em sentidos opostos (a metade da frente
 *   do anel é mais forte que a de trás), núcleo que respira.
 * - FRENTE: metade da frente das órbitas elípticas e espirais, subidas de brasas, névoa baixa. Partículas pequenas,
 *   atenuadas sobre o rosto.
 *
 * Profundidade z (-1 atrás .. +1 na frente) controla tamanho, brilho e "foco": o que está longe é um brilho macio sem núcleo.
 */

/** Respiração orgânica 0..1: três senoides de frequências incomensuráveis (sem batida regular). */
internal fun AuraPen.organic(seed: Float, speed: Float = 1f): Float {
    val x = t * speed
    val v = 0.5f * sin(x * 1.9f + seed) + 0.3f * sin(x * 3.13f + seed * 1.7f + 1.3f) + 0.2f * sin(x * 0.71f + seed * 0.6f + 2.1f)
    return (0.5f + 0.5f * v).coerceIn(0f, 1f)
}

private fun sm(x: Float, a: Float, b: Float): Float {
    val k = ((x - a) / (b - a)).coerceIn(0f, 1f)
    return k * k * (3f - 2f * k)
}

/** Centro do corpo em alturas de corpo (X lateral, Y para cima). */
private const val CORPO_X = -0.02f
private const val CORPO_Y = 0.47f

internal fun AuraPen.drawBackDraconica(sim: AuraSim) {
    dracHalo(sim)
    dracFlames(sim)
    dracEdgeArcs()
    dracMotes(front = false)
}

internal fun AuraPen.drawFrontDraconica() {
    dracMist()
    dracMotes(front = true)
}

// ----------------------------------------------------------------------------------------------------- traseira

private fun AuraPen.dracHalo(sim: AuraSim) {
    val k = organic(0f)
    val k2 = organic(5f, 0.8f)
    val boost = 1f + 0.5f * sim.flash + 0.4f * min(1f, sim.pulse)
    val cx = ox + CORPO_X * B * sx
    val cy = Y(CORPO_Y)
    val grow = 1f + 0.07f * (k - 0.5f) + 0.06f * min(1f, sim.pulse)
    glow(cx, cy, 0.98f * B * sx * grow, 0.95f * B * sy * grow, p(AuraPalette.OUTLINE, 0.60f * (0.8f + 0.2f * k2)), plus = false)
    glow(cx, cy, 0.80f * B * sx * (1f + 0.05f * (k2 - 0.5f)), 0.76f * B * sy * grow, p(AuraPalette.SHADE, 0.36f), plus = false)
    glow(cx, cy, 0.68f * B * sx * grow, 0.64f * B * sy * grow, p(AuraPalette.MAIN, (0.22f + 0.18f * k) * boost))
    glow(cx, cy, 0.44f * B * sx, 0.42f * B * sy, s(AuraPalette.MAIN, (0.03f + 0.05f * k2) * boost))
}

/** Língua de chama: base em (bx,by), direção unitária (dx,dy) em tela, comprimento [len], largura [wid], curvatura [bend]. */
private fun AuraPen.flameTongue(bx: Float, by: Float, dx: Float, dy: Float, len: Float, wid: Float, bend: Float) {
    val px = -dy
    val py = dx
    val tx = bx + dx * len + px * bend * len
    val ty = by + dy * len + py * bend * len
    val pa = path
    pa.reset()
    pa.moveTo(bx - px * wid * 0.5f, by - py * wid * 0.5f)
    // borda de fora: sobe larga e curva para a ponta; borda de dentro: mais reta (forma de chama, não de folha)
    pa.cubicTo(
        bx + dx * len * 0.30f - px * wid * 0.80f + px * bend * len * 0.15f, by + dy * len * 0.30f - py * wid * 0.80f + py * bend * len * 0.15f,
        bx + dx * len * 0.72f - px * wid * 0.20f + px * bend * len * 0.80f, by + dy * len * 0.72f - py * wid * 0.20f + py * bend * len * 0.80f,
        tx, ty,
    )
    pa.cubicTo(
        bx + dx * len * 0.58f + px * wid * 0.30f + px * bend * len * 0.45f, by + dy * len * 0.58f + py * wid * 0.30f + py * bend * len * 0.45f,
        bx + dx * len * 0.26f + px * wid * 0.85f + px * bend * len * 0.05f, by + dy * len * 0.26f + py * wid * 0.85f + py * bend * len * 0.05f,
        bx + px * wid * 0.5f, by + py * wid * 0.5f,
    )
    pa.close()
}

private fun AuraPen.dracFlames(sim: AuraSim) {
    val cnt = n(13, 8)
    val cx = ox + CORPO_X * B * sx
    val boost = 1f + 0.35f * sim.flash + 0.25f * min(1f, sim.pulse)
    for (layer in 0..1) {
        for (i in 0 until cnt) {
            val h = hash(i * 17 + 3)
            val h2 = hash(i * 29 + 11)
            val a = PI.toFloat() * (-0.12f + 1.24f * (i + 0.5f) / cnt)
            val bx = cx + cos(a) * 0.50f * B * sx
            val by = Y(CORPO_Y + sin(a) * 0.45f)
            var dx = cos(a)
            var dy = -(sin(a) * 0.9f + 0.55f)
            val dl = sqrt(dx * dx + dy * dy)
            dx /= dl; dy /= dl
            val living = 0.72f + 0.55f * organic(i * 3.1f + layer * 1.7f, 0.9f)
            val scaleL = if (layer == 0) 1f else 0.6f
            val len = B * (0.18f + 0.17f * h) * living * scaleL * boost * min(sx, sy + 0.15f)
            val wid = B * (0.115f + 0.05f * h2) * (if (layer == 0) 1f else 0.55f) * sx
            val bend = 0.22f * sin(t * (0.8f + 0.5f * h) + i * 1.9f) + 0.10f * sin(t * 2.3f + i * 0.7f)
            flameTongue(bx, by, dx, dy, len, wid, bend)
            val tipX = bx + dx * len
            val tipY = by + dy * len
            if (layer == 0) {
                val br = Brush.linearGradient(
                    listOf(p(AuraPalette.OUTLINE, 0.88f), p(AuraPalette.SHADE, 0.55f), p(AuraPalette.MAIN, 0.0f)),
                    start = Offset(bx, by), end = Offset(tipX, tipY),
                )
                fillBrush(path, br)
            } else {
                val br = Brush.linearGradient(
                    listOf(p(AuraPalette.MAIN, 0.0f), p(AuraPalette.LIGHT, 0.55f * (0.7f + 0.3f * organic(i.toFloat()))), p(AuraPalette.LIGHT, 0.0f)),
                    start = Offset(bx, by), end = Offset(tipX, tipY),
                )
                fillBrush(path, br, plus = true)
            }
        }
    }
}

/** Arcos elétricos curtos num anel em volta da silhueta (só atrás e nas bordas; o centro é coberto pelo sprite). */
private fun AuraPen.dracEdgeArcs() {
    val slots = n(3, 2)
    val en = if (reduced) 0.5f else AuraArcs.energy(tipo, t, compact).coerceIn(0.25f, 1.1f)
    val cx = ox + CORPO_X * B * sx
    val cy = Y(CORPO_Y)
    for (slot in 0 until slots) {
        val period = 0.34f + 0.11f * slot
        val ph = t / period + slot * 0.37f
        val idx = floor(ph).toInt()
        val u = ph - idx
        if (hash(idx * 7 + slot * 131) > 0.62f && !reduced) continue
        val env = sin(PI.toFloat() * u).pow(0.6f)
        val a0 = PI.toFloat() * (0.06f + 0.9f * hash(idx * 3 + slot * 17 + 1)) // só topo e laterais
        val span = 0.30f + 0.35f * hash(idx * 5 + slot + 2)
        val rBase = 0.66f + 0.07f * hash(idx * 11 + slot + 3)
        val pts = 12
        val pa = path
        pa.reset()
        var mx = 0f; var my = 0f
        for (j in 0..pts) {
            val th = a0 - span * 0.5f + span * j / pts
            val jit = if (j == 0 || j == pts) 0f else (hash(idx * 41 + slot * 23 + j) - 0.5f) * 0.05f
            val r = (rBase + jit) * B
            val x = cx + cos(th) * r * sx
            val y = cy - sin(th) * r * sy * 0.94f
            if (j == 0) pa.moveTo(x, y) else pa.lineTo(x, y)
            if (j == pts / 2) { mx = x; my = y }
        }
        val fade = fadeAt(mx, my)
        val al = env * en * fade
        stroke(pa, s(AuraPalette.LIGHT, 0.42f * al), hair * 5f, plus = true)
        stroke(pa, s(AuraPalette.HOT, 1f * al), hair * 1.7f, plus = true)
        // ramo curto para fora
        val bth = a0
        val bx = mx; val by = my
        val ex = bx + cos(bth) * 0.06f * B * sx
        val ey = by - sin(bth) * 0.06f * B * sy
        line(bx, by, ex, ey, s(AuraPalette.HOT, 0.7f * al), hair * 1.1f, plus = true)
    }
}

// ----------------------------------------------------------------------------------------------------- partículas

private fun smoothEnv(u: Float, a: Float, b: Float): Float = sm(u, 0f, a) * (1f - sm(u, b, 1f))

/** Atenuação sobre o rosto (na frente): o dragão olha para a direita; rosto em x 0.12..0.58, y 0.45..0.97 alturas de corpo. */
private fun AuraPen.faceAtt(px: Float, py: Float): Float {
    val xb = (px - ox) / (B * sx)
    val yb = (oy - py) / (B * sy)
    val inX = sm(xb, 0.04f, 0.14f) * (1f - sm(xb, 0.56f, 0.68f))
    val inY = sm(yb, 0.38f, 0.5f) * (1f - sm(yb, 0.95f, 1.08f))
    return 1f - 0.82f * inX * inY
}

/**
 * Uma partícula com profundidade [z] (-1 longe .. 1 perto), raio base [r] (px), alfa [a] e mistura [cyan] 0 (violeta) .. 1
 * (ciano). Longe = brilho macio sem núcleo (desfoque); perto = núcleo e, às vezes, cintilação em cruz.
 */
private fun AuraPen.mote(px: Float, py: Float, r: Float, z: Float, a: Float, cyan: Float, twinkle: Boolean) {
    if (a < 0.02f) return
    val d01 = 0.5f + 0.5f * z
    val rr = max(r * (0.6f + 0.85f * d01), hair * 0.8f)
    val aa = a * (0.4f + 0.6f * d01)
    val halo = lerp(p(AuraPalette.LIGHT, aa * 0.55f), s(AuraPalette.LIGHT, aa * 0.6f), cyan)
    if (z < -0.25f) {
        glow(px, py, rr * 4.6f, rr * 4.6f, halo.copy(alpha = halo.alpha * 0.8f))
        return
    }
    glow(px, py, rr * 3.4f, rr * 3.4f, halo)
    val core = lerp(p(AuraPalette.HOT, aa * 0.9f), s(AuraPalette.HOT, aa), cyan)
    drawCoreDot(px, py, max(rr * 0.5f, hair * 0.7f), core)
    if (twinkle && z > 0.5f) sparkle(px, py, rr * 1.9f, core.copy(alpha = core.alpha * 0.45f), thin = 0.12f)
}

private fun AuraPen.drawCoreDot(px: Float, py: Float, r: Float, c: Color) {
    if (c.alpha < 0.02f) return
    drawCalls++
    scope.drawCircle(c, r, Offset(px, py), blendMode = androidx.compose.ui.graphics.BlendMode.Plus)
}

private fun AuraPen.dracMotes(front: Boolean) {
    val bs = B
    // --- órbitas elípticas em volta do corpo: passam atrás (z<0) e na frente (z>0)
    val nOrb = n(9, 4)
    for (i in 0 until nOrb) {
        val cyc = 26f + 14f * hash(i * 5 + 1)
        val ph = t / cyc + hash(i * 3 + 7)
        val c = floor(ph).toInt()
        val u = ph - c
        val sd = i * 131 + c * 977
        val env = smoothEnv(u, 0.10f, 0.88f)
        val aOrb = (0.56f + 0.30f * hash(sd + 1)) * bs * sx
        val bOrb = (0.09f + 0.11f * hash(sd + 2)) * bs * sy
        val cyB = 0.22f + 0.34f * hash(sd + 3)
        val tilt = (hash(sd + 4) - 0.5f) * 0.4f
        val dir = if (hash(sd + 5) < 0.5f) -1f else 1f
        val w = dir * (0.32f + 0.5f * hash(sd + 6)) * (if (i % 3 == 0) 1.5f else 1f)
        val th = w * t + hash(sd + 7) * TAU
        val rad = (0.010f + 0.012f * hash(sd + 8)) * bs
        val cyan = if (hash(sd + 9) < 0.45f) 1f else 0f
        for (tr in 0..2) {
            val thh = th - w * 0.07f * tr
            val z = sin(thh)
            if ((z >= 0f) != front) continue
            val xo = cos(thh) * aOrb
            val yo = z * bOrb
            val px = ox + CORPO_X * bs * sx + xo * cos(tilt) - yo * sin(tilt)
            val py = Y(cyB) + (yo * cos(tilt) + xo * sin(tilt)) + 0.012f * bs * sin(t * 1.3f + i)
            val trailK = if (tr == 0) 1f else 0.38f / tr
            var al = env * sm(abs(z), 0.0f, 0.35f).coerceAtLeast(0.25f) * trailK * fadeAt(px, py)
            if (front) al *= faceAtt(px, py)
            mote(px, py, rad * (1f - 0.16f * tr), z, al * 1.25f, cyan, tr == 0 && i % 2 == 0)
        }
    }
    // --- brasas que sobem de um anel em volta do corpo
    val nRis = n(17, 8)
    for (i in 0 until nRis) {
        val per = 3.6f + 3.6f * hash(i * 7 + 2)
        val ph = t / per + hash(i * 13 + 5)
        val c = floor(ph).toInt()
        val u = ph - c
        val sd = i * 211 + c * 1597
        val psi = hash(sd + 1) * TAU
        val z = sin(psi) * (0.55f + 0.45f * hash(sd + 9))
        if ((z >= 0f) != front) continue
        val rho = (0.30f + 0.42f * hash(sd + 2)) * bs * sx
        val x0 = ox + CORPO_X * bs * sx + cos(psi) * rho
        val vy = (0.05f + 0.10f * hash(sd + 3)) * bs * sy
        val px = x0 + 0.04f * bs * sx * sin(TAU * (u * (0.8f + 0.7f * hash(sd + 4)) + hash(sd + 5))) + 0.03f * bs * sx * u * (hash(sd + 6) - 0.5f)
        val py = Y(0.04f + 0.14f * hash(sd + 7)) - vy * u * per + z * 0.06f * bs * sy
        val env = smoothEnv(u, 0.22f, 0.55f)
        val cool = u
        var al = env * (0.55f + 0.45f * sin(TAU * (u * 2.6f + hash(sd + 8))).let { 0.5f + 0.5f * it }) * fadeAt(px, py)
        if (front) al *= faceAtt(px, py)
        val rad = (0.008f + 0.010f * hash(sd + 10)) * bs * (1f - 0.45f * cool)
        mote(px, py, rad, z, al * 1.2f, if (hash(sd + 11) < 0.3f) 1f - cool * 0.6f else 0f, hash(sd + 12) < 0.10f)
    }
    // --- espirais subindo
    val helixes = n(2, 1)
    val beads = n(6, 4)
    for (hx in 0 until helixes) {
        val hand = if (hx == 0) 1f else -1f
        val per = 11f + 4f * hx
        for (b in 0 until beads) {
            val sp = frac(t / per + b.toFloat() / beads + 0.31f * hx)
            val c = floor(t / per + b.toFloat() / beads + 0.31f * hx).toInt()
            val th = hand * (TAU * 1.35f * sp) + t * 0.55f * hand + hx * 2.2f
            val z = sin(th)
            if ((z >= 0f) != front) continue
            val radius = (0.60f - 0.22f * sp + 0.04f * hash(c * 3 + hx)) * bs * sx
            val px = ox + CORPO_X * bs * sx + cos(th) * radius
            val py = Y(0.03f + 0.85f * sp)
            val env = smoothEnv(sp, 0.15f, 0.6f)
            var al = env * fadeAt(px, py) * 0.85f
            if (front) al *= faceAtt(px, py)
            mote(px, py, (0.009f + 0.006f * (1f - sp)) * bs, z, al, if (hx == 0) 1f else 0f, false)
        }
    }
}

/** Névoa baixa, escura, em volta dos pés (passa na frente do sprite): poucos bancos, lentos. */
private fun AuraPen.dracMist() {
    val c = n(3, 2)
    val k = organic(3f, 0.6f)
    for (i in 0 until c) {
        val cx = ox + sin(t * 0.17f + i * 2.1f) * 0.40f * B * sx
        val cy = oy - 0.01f * B + i * 0.012f * B
        glow(cx, cy, 0.50f * B * sx, 0.075f * B * sy, p(AuraPalette.SHADE, 0.22f * (0.7f + 0.3f * k)), plus = false)
        glow(cx, cy, 0.40f * B * sx, 0.05f * B * sy, s(AuraPalette.LIGHT, 0.06f * (0.5f + 0.5f * k)))
    }
}

// ----------------------------------------------------------------------------------------------------- chão

internal fun AuraPen.drawGroundDraconica(sim: AuraSim) {
    val lf = 1f / (1f + lift * 1.6f)
    val flash = sim.flash
    val pulse = min(1f, sim.pulse)
    var rr = min(0.70f * B, halfW - 3f)
    rr = min(rr, (down - 2f) / GROUND_FLAT)
    rr = max(rr, 0.28f * B)
    rr *= lf * (1f + 0.05f * pulse)
    val ra = 0.055f * t
    val rb = -0.10f * t
    val k = organic(2f, 0.9f)
    val boost = (1f + 0.55f * flash + 0.45f * pulse) * lf
    val wLine = max(hair * 1.5f, rr * 0.0072f)
    val pa = path
    val near = 1f
    val far = 0.5f

    // 1) sombra em perspectiva + brilho que respira
    glow(ox, oy, rr * 1.30f, rr * 1.30f * GROUND_FLAT, black(0.45f * lf), plus = false)
    glow(ox, oy, rr * 1.35f, rr * 1.35f * GROUND_FLAT, p(AuraPalette.MAIN, (0.30f + 0.26f * k) * boost))
    glow(ox, oy, rr * 0.5f, rr * 0.5f * GROUND_FLAT, black(0.55f * lf), plus = false)

    // 2) placa escura
    run {
        val c1 = p(AuraPalette.OUTLINE, 0.36f * lf)
        val br = Brush.radialGradient(
            0f to c1.copy(alpha = 0f), 0.6f to c1.copy(alpha = c1.alpha * 0.45f), 0.94f to c1, 1f to c1.copy(alpha = 0f),
            center = Offset.Zero, radius = rr * 1.02f,
        )
        scope.withTransform({ translate(ox, oy); scale(1f, GROUND_FLAT, Offset.Zero) }) { drawCircle(br, rr * 1.02f, Offset.Zero) }
    }

    // 3) feixe de luz girando sobre a placa (cunha suave)
    run {
        val a = s(AuraPalette.LIGHT, (0.20f + 0.10f * k) * lf * (if (reduced) 0.6f else 1f))
        val br = Brush.sweepGradient(
            0f to a.copy(alpha = 0f), 0.22f to a.copy(alpha = a.alpha * 0.55f), 0.30f to a, 0.305f to a.copy(alpha = 0f), 1f to a.copy(alpha = 0f),
            center = Offset.Zero,
        )
        scope.withTransform({ translate(ox, oy); scale(1f, GROUND_FLAT, Offset.Zero); rotate(t * 21f, Offset.Zero) }) {
            drawCalls++
            drawCircle(br, rr * 0.9f, Offset.Zero, blendMode = androidx.compose.ui.graphics.BlendMode.Plus)
        }
    }

    // 4) anel externo: espessura (lado de baixo escuro), fio brilhante mais forte na metade da frente
    pa.reset(); arcSegG(pa, rr * 0.985f, 0f, TAU, dy = rr * 0.03f)
    stroke(pa, p(AuraPalette.OUTLINE, 0.8f * lf), wLine * 2.6f)
    for (half in 0..1) {
        pa.reset()
        val a0 = if (half == 0) PI.toFloat() else 0f // seno > 0 = frente (embaixo na tela)
        arcSegG(pa, rr * 0.985f, a0, a0 + PI.toFloat())
        val kk = if (half == 0) near else far
        stroke(pa, s(AuraPalette.LIGHT, 0.42f * boost * kk), wLine * 3.6f, plus = true)
        stroke(pa, s(AuraPalette.HOT, 0.92f * lf * kk), wLine)
    }
    pa.reset()
    val ticks = n(48, 32)
    for (i in 0 until ticks) {
        val th0 = TAU * (ra * 1.2f + i.toFloat() / ticks)
        arcSegG(pa, rr * 1.0f, th0, th0 + TAU / ticks * (if (i % 6 == 0) 0.7f else 0.2f))
    }
    stroke(pa, s(AuraPalette.LIGHT, 0.65f * lf), wLine * 1.5f, cap = StrokeCap.Butt)

    // 5) faixa das runas girando em sentido oposto
    pa.reset(); arcSegG(pa, rr * 0.915f, 0f, TAU)
    stroke(pa, p(AuraPalette.LIGHT, 0.7f * lf), wLine * 0.8f)
    pa.reset(); arcSegG(pa, rr * 0.745f, 0f, TAU)
    stroke(pa, p(AuraPalette.LIGHT, 0.7f * lf), wLine * 0.8f)
    val glyphs = n(12, 8)
    val gc = rr * 0.83f
    val gs = rr * 0.074f
    pa.reset()
    val rn = runes
    for (i in 0 until glyphs) {
        val th = TAU * (i.toFloat() / glyphs + rb)
        val cth = cos(th); val sth = sin(th)
        val cnt = rn.build(AuraTipo.DRACONICA, i * 5 + 1)
        var pen = false
        var q = 0
        while (q < cnt) {
            val u = rn.out[q]; val v = rn.out[q + 1]
            q += 2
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
    stroke(pa, s(AuraPalette.LIGHT, 0.40f * boost), wLine * 3.6f, plus = true)
    stroke(pa, s(AuraPalette.HOT, 0.95f * lf), wLine * 1.3f)

    // 6) arcos grossos internos + estrela {7/3}
    pa.reset()
    val segs = 4
    for (i in 0 until segs) {
        val th0 = TAU * (ra * 1.7f + i.toFloat() / segs)
        arcSegG(pa, rr * 0.64f, th0, th0 + TAU / segs * 0.6f)
    }
    stroke(pa, p(AuraPalette.OUTLINE, 0.8f * lf), wLine * 3.2f, cap = StrokeCap.Butt)
    stroke(pa, p(AuraPalette.LIGHT, 0.9f * lf), wLine * 1.5f, cap = StrokeCap.Butt)
    starG(pa, rr * 0.5f, 7, 3, -ra * 2f)
    stroke(pa, s(AuraPalette.LIGHT, 0.25f * boost), wLine * 3f, plus = true)
    stroke(pa, s(AuraPalette.HOT, 0.75f * lf), wLine * 0.9f)

    // 7) núcleo que respira + onda lenta do centro para fora
    glow(ox, oy, rr * 0.22f, rr * 0.22f * GROUND_FLAT, s(AuraPalette.HOT, (0.55f + 0.35f * k) * boost))
    val period = 3.6f
    val u0 = t / period
    val u = u0 - floor(u0)
    val a = (1f - u) * (1f - u) * 0.8f * boost
    pa.reset(); arcSegG(pa, rr * (0.12f + 0.88f * u), 0f, TAU)
    stroke(pa, s(AuraPalette.LIGHT, a * 0.5f), wLine * 3f, plus = true)
    stroke(pa, s(AuraPalette.HOT, a), wLine)
    if (pulse > 0.04f) {
        val rw = rr * (0.25f + 0.85f * (1f - pulse))
        pa.reset(); arcSegG(pa, rw, 0f, TAU)
        stroke(pa, s(AuraPalette.LIGHT, pulse * 0.7f), wLine * 5f, plus = true)
        stroke(pa, s(AuraPalette.HOT, pulse), wLine * 1.6f)
    }
}

/** Trecho de anel em perspectiva (como o do chão), com deslocamento vertical opcional [dy] (espessura da placa). */
private fun AuraPen.arcSegG(pa: androidx.compose.ui.graphics.Path, r: Float, th0: Float, th1: Float, dy: Float = 0f) {
    val steps = max(2, ((th1 - th0) / 0.12f).toInt() + 1)
    for (i in 0..steps) {
        val th = th0 + (th1 - th0) * i / steps
        val x = ox + r * cos(th)
        val y = oy + r * sin(th) * GROUND_FLAT + dy * GROUND_FLAT
        if (i == 0) pa.moveTo(x, y) else pa.lineTo(x, y)
    }
}

private fun AuraPen.starG(pa: androidx.compose.ui.graphics.Path, r: Float, n: Int, skip: Int, rot: Float) {
    pa.reset()
    var k = 0
    for (i in 0..n) {
        val th = TAU * (rot + k.toFloat() / n) - TAU / 4f
        val x = ox + r * cos(th)
        val y = oy + r * sin(th) * GROUND_FLAT
        if (i == 0) pa.moveTo(x, y) else pa.lineTo(x, y)
        k = (k + skip) % n
    }
    pa.close()
}
