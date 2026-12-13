package br.casal.gastos.mascot

import androidx.compose.ui.graphics.BlendMode
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

private const val TAU = (2.0 * PI).toFloat()
private const val FLAT = 0.34f

/** Giro (voltas/s) do anel externo (+) e interno (-) e período (s) das ondas do chão, por elemento. */
private fun spinA(t: AuraTipo) = when (t) {
    AuraTipo.FOGO -> 0.05f
    AuraTipo.TROVAO -> 0.11f
    AuraTipo.GELO -> 0.02f
    AuraTipo.LUZ -> 0.04f
    AuraTipo.TREVAS -> -0.04f
    AuraTipo.VENTO -> 0.12f
    AuraTipo.COSMICO -> 0.03f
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
    AuraTipo.NENHUMA -> 0f
}

private fun wavePeriod(t: AuraTipo) = when (t) {
    AuraTipo.FOGO -> 1.5f
    AuraTipo.TROVAO -> 1.1f
    AuraTipo.GELO -> 3.2f
    AuraTipo.LUZ -> 2.4f
    AuraTipo.TREVAS -> 2.8f
    AuraTipo.VENTO -> 1.9f
    AuraTipo.COSMICO -> 3.6f
    AuraTipo.NENHUMA -> 2f
}

/** Círculo mágico do chão: anéis achatados concêntricos, runas em sentidos opostos, figura interna e ondas. */
internal fun AuraPen.drawGround(sim: AuraSim) {
    val tipo = sim.tipo
    val lf = 1f / (1f + lift * 1.6f)
    val flash = sim.flash
    val pulse = min(1f, sim.pulse)
    val kFull = B / 0.72f
    var rr = min(0.66f * kFull, halfW - 4f)
    rr = min(rr, (down - 1f) / FLAT)
    rr = max(rr, 0.28f * kFull)
    rr *= lf * (1f + 0.05f * pulse)
    val ry = rr * FLAT
    val tt = if (reduced) 3.3f else t
    val ra = spinA(tipo) * tt
    val rb = spinB(tipo) * tt
    val boost = 1f + 0.5f * flash + 0.4f * pulse
    val aa = lf * boost

    val tubeTone = if (dark) AuraPalette.OUTLINE else AuraPalette.SHADE
    val outline = c(AuraPalette.OUTLINE)
    val shade = c(tubeTone)
    val mainC = c(AuraPalette.MAIN)
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)

    // 1) bloom do chão (por baixo de tudo)
    bloom(0, 0, rr * 1.12f, ry * 1.12f, (0.060f + 0.035f * flash + 0.03f * pulse) * lf, AuraPalette.MAIN, bands = n(4, 3))

    // 2) anel externo: tubo tracejado girando para um lado
    val dashesOuter = if (tipo == AuraTipo.TROVAO) 22 else 36
    ring(0, 0, rr * 0.985f, ry * 0.985f, dashesOuter, 0.74f, ra, 3, outline, 0.85f * aa)
    ring(0, 0, rr * 0.985f, ry * 0.985f, dashesOuter, 0.74f, ra, 1, mainC, aa)

    // 3) faixa das runas: dois filetes finos e glifos girando para o outro lado
    ring(0, 0, rr * 0.915f, ry * 0.915f, 0, 1f, 0f, 1, shade, 0.9f * aa)
    ring(0, 0, rr * 0.775f, ry * 0.775f, 0, 1f, 0f, 1, shade, 0.9f * aa)
    val glyphs = n(12, 8)
    val gr = 0.845f
    for (i in 0 until glyphs) {
        val th = TAU * (i.toFloat() / glyphs + rb)
        val gx = (rr * gr * cos(th)).let { floor(it + 0.5f).toInt() }
        val gy = (ry * gr * sin(th)).let { floor(it + 0.5f).toInt() }
        val behind = sin(th) > 0f
        val a = if (behind) 0.75f else 1f
        // contorno de 1 célula (sombra) + glifo claro
        glyph(gx, gy - 1, i * 3 + tipo.ordinal, outline, 0.55f * a * aa)
        glyph(gx, gy, i * 3 + tipo.ordinal, if (i % 3 == 0) hot else light, a * aa)
    }

    // 4) anel médio
    ring(0, 0, rr * 0.70f, ry * 0.70f, 6, 0.86f, rb * 1.5f, 3, outline, 0.85f * aa)
    ring(0, 0, rr * 0.70f, ry * 0.70f, 6, 0.86f, rb * 1.5f, 1, light, aa)

    // 5) figura interna, específica do elemento
    innerFigure(sim, rr, ry, ra, rb, aa)

    // 6) núcleo
    fillEllipse(0, 0, rr * 0.11f, ry * 0.11f, mainC, 0.9f * aa, BlendMode.SrcOver, quant = true)
    fillEllipse(0, 0, rr * 0.07f, ry * 0.07f, hot, 0.95f * aa, BlendMode.Plus, quant = true)

    // 7) ondas pulsando do centro para fora (para dentro nas Trevas)
    val period = wavePeriod(tipo)
    val waves = n(2, 1)
    for (k in 0 until waves) {
        val u0 = if (reduced) 0.35f + 0.3f * k else (sim.time / period + k.toFloat() / waves)
        val u = u0 - floor(u0)
        val p = if (tipo == AuraTipo.TREVAS) 1f - u else u
        val a = (1f - u) * (1f - u) * 0.85f * aa
        val rw = rr * (0.12f + 0.88f * p)
        ring(0, 0, rw, rw * FLAT, 0, 1f, 0f, 1, light, a, BlendMode.SrcOver)
        ring(0, 0, rw, rw * FLAT, 0, 1f, 0f, 1, hot, a * 0.8f, BlendMode.Plus)
    }
    if (pulse > 0.04f) {
        val p = 1f - pulse
        val rw = rr * (0.25f + 0.85f * p)
        ring(0, 0, rw, rw * FLAT, 0, 1f, 0f, 2, hot, pulse * 0.95f)
        ring(0, 0, rw, rw * FLAT, 0, 1f, 0f, 2, light, pulse * 0.8f, BlendMode.Plus)
    }

    ornaments(sim, rr, ry, aa)
}

/** Figura central do círculo mágico: cada elemento tem a sua geometria. */
private fun AuraPen.innerFigure(sim: AuraSim, rr: Float, ry: Float, ra: Float, rb: Float, aa: Float) {
    val light = c(AuraPalette.LIGHT)
    val hot = c(AuraPalette.HOT)
    val outline = c(AuraPalette.OUTLINE)
    val r0 = 0.60f
    when (sim.tipo) {
        AuraTipo.FOGO -> { // sol de 8 pontas {8/3}
            starPoly(0, 0, rr * r0, ry * r0, 8, 3, ra * 2f, 1, outline, 0.7f * aa)
            starPoly(0, 0, rr * r0, ry * r0, 8, 3, ra * 2f, 1, light, aa)
        }
        AuraTipo.TROVAO -> { // dois triângulos cruzados (hexagrama) + eixos que tremem
            val j = if (reduced) 0f else floor(sim.time * 14f) * 0.37f
            starPoly(0, 0, rr * r0, ry * r0, 6, 2, ra * 3f + 0.02f * sin(j), 1, outline, 0.7f * aa)
            starPoly(0, 0, rr * r0, ry * r0, 6, 2, ra * 3f + 0.02f * sin(j), 1, hot, aa)
        }
        AuraTipo.GELO -> { // floco: hexagrama + 6 raios
            starPoly(0, 0, rr * r0, ry * r0, 6, 2, ra * 2f, 1, light, aa)
            for (i in 0 until 6) {
                val th = TAU * (ra * 2f + i / 6f)
                line(0f, 0f, rr * r0 * cos(th), ry * r0 * sin(th), 1, hot, 0.8f * aa)
            }
        }
        AuraTipo.LUZ -> { // octagrama {8/3} dourado + 8 raios longos para fora do anel
            starPoly(0, 0, rr * r0, ry * r0, 8, 3, ra * 2f, 1, outline, 0.7f * aa)
            starPoly(0, 0, rr * r0, ry * r0, 8, 3, ra * 2f, 1, hot, aa)
            for (i in 0 until 8) {
                val th = TAU * (rb + i / 8f)
                val r1 = if (i % 2 == 0) 1.12f else 1.06f
                line(
                    rr * 0.99f * cos(th), ry * 0.99f * sin(th),
                    rr * r1 * cos(th), ry * r1 * sin(th), 1, hot, 0.9f * aa,
                )
            }
        }
        AuraTipo.TREVAS -> { // pentagrama invertido
            starPoly(0, 0, rr * r0, ry * r0, 5, 2, ra * 2f + 0.25f, 1, outline, 0.7f * aa)
            starPoly(0, 0, rr * r0, ry * r0, 5, 2, ra * 2f + 0.25f, 1, light, aa)
        }
        AuraTipo.VENTO -> { // espiral de 3 braços
            for (arm in 0 until 3) {
                var lx = 0f
                var ly = 0f
                val steps = 18
                for (s in 1..steps) {
                    val f = s / steps.toFloat()
                    val th = TAU * (arm / 3f + ra * 3f) + f * 3.4f
                    val rad = rr * r0 * f
                    val x = rad * cos(th)
                    val y = rad * FLAT * sin(th)
                    if (s > 1) line(lx, ly, x, y, 1, if (arm == 0) hot else light, aa * (0.5f + 0.5f * f))
                    lx = x; ly = y
                }
            }
        }
        AuraTipo.COSMICO -> { // triângulo arcano + planetas orbitando
            starPoly(0, 0, rr * r0, ry * r0, 3, 1, ra * 2f, 1, light, aa)
            starPoly(0, 0, rr * r0, ry * r0, 3, 1, ra * 2f + 0.5f, 1, light, 0.6f * aa)
            for (k in 0 until 3) {
                val th = TAU * (rb * 2f + k / 3f)
                val px = floor(rr * 0.70f * cos(th) + 0.5f).toInt()
                val py = floor(ry * 0.70f * sin(th) + 0.5f).toInt()
                disc(px, py, 1, outline, 0.9f * aa)
                cell(px, py, hot, aa)
            }
        }
        AuraTipo.NENHUMA -> {}
    }
}

/** Detalhes que fazem cada círculo "viver": chamas no anel, centelhas, cristais, raios de luz... */
private fun AuraPen.ornaments(sim: AuraSim, rr: Float, ry: Float, aa: Float) {
    val tipo = sim.tipo
    val ts = if (reduced) 1.7f else sim.time
    val count = n(16, 9)
    when (tipo) {
        AuraTipo.FOGO -> for (k in 0 until count) {
            val th = TAU * (k.toFloat() / count + spinA(tipo) * ts)
            val sx = rr * 0.985f * cos(th)
            val sy = ry * 0.985f * sin(th)
            val hgt = 2 + (hash(k * 13 + (ts * 9f).toInt()) * 5f).toInt()
            val bx = floor(sx + 0.5f).toInt()
            val by = floor(sy + 0.5f).toInt() + 1
            for (r in 0 until hgt) {
                val col = if (r < hgt - 2) c(AuraPalette.MAIN) else if (r < hgt - 1) c(AuraPalette.LIGHT) else c(AuraPalette.HOT)
                cell(bx, by + r, col, aa * (1f - r.toFloat() / (hgt + 1)))
            }
        }
        AuraTipo.TROVAO -> {
            val seedT = if (reduced) 5 else (ts * 12f).toInt()
            for (k in 0 until count) {
                if (hash(seedT * 31 + k) > 0.38f) continue
                val th = TAU * hash(k * 7 + seedT)
                val x = floor(rr * 0.985f * cos(th) + 0.5f).toInt()
                val y = floor(ry * 0.985f * sin(th) + 0.5f).toInt()
                sparkle(x, y, 1 + (hash(seedT + k) * 2f).toInt(), c(AuraPalette.LIGHT), c(AuraPalette.HOT), aa)
            }
        }
        AuraTipo.GELO -> for (k in 0 until n(10, 6)) { // espinhos de gelo no anel externo
            val th = TAU * (k.toFloat() / n(10, 6) + spinA(tipo) * ts)
            val x = floor(rr * 0.985f * cos(th) + 0.5f).toInt()
            val y = floor(ry * 0.985f * sin(th) + 0.5f).toInt()
            val hgt = 3 + (hash(k) * 3f).toInt()
            for (r in 0 until hgt) {
                val half = (hgt - r) / 3
                rect(x - half, y + 1 + r, 2 * half + 1, 1, if (r > hgt / 2) c(AuraPalette.HOT) else c(AuraPalette.LIGHT), aa)
            }
        }
        AuraTipo.LUZ -> {
            val sx = (0.5f + 0.5f * sin(ts * 3f)) // brilho cíclico nos nós
            for (k in 0 until 4) {
                val th = TAU * (k / 4f + spinA(tipo) * ts + 0.125f)
                val x = floor(rr * 0.985f * cos(th) + 0.5f).toInt()
                val y = floor(ry * 0.985f * sin(th) + 0.5f).toInt()
                sparkle(x, y, 2, c(AuraPalette.LIGHT), c(AuraPalette.HOT), aa * (0.6f + 0.4f * sx))
            }
        }
        AuraTipo.TREVAS -> for (k in 0 until n(8, 5)) { // lascas escuras subindo do anel
            val th = TAU * (k.toFloat() / n(8, 5) + spinA(tipo) * ts)
            val x = floor(rr * 0.985f * cos(th) + 0.5f).toInt()
            val y = floor(ry * 0.985f * sin(th) + 0.5f).toInt()
            val hgt = 3 + (hash(k + (ts * 2f).toInt()) * 4f).toInt()
            for (r in 0 until hgt) cell(x, y + 1 + r, if (r == hgt - 1) c(AuraPalette.LIGHT) else c(AuraPalette.SHADE), aa * (1f - r.toFloat() / (hgt + 1)))
        }
        AuraTipo.VENTO -> for (k in 0 until 3) { // fitas de vento rente ao chão
            val th = TAU * (k / 3f + spinA(tipo) * ts * 1.5f)
            var lx = floor(rr * 0.9f * cos(th) + 0.5f)
            var ly = floor(ry * 0.9f * sin(th) + 0.5f)
            for (s in 1..10) {
                val a2 = th + s * 0.09f
                val rad = 0.9f - s * 0.012f
                val x = floor(rr * rad * cos(a2) + 0.5f)
                val y = floor(ry * rad * sin(a2) + 0.5f)
                line(lx, ly, x, y, 1, c(AuraPalette.HOT), aa * (1f - s / 11f))
                lx = x; ly = y
            }
        }
        AuraTipo.COSMICO -> for (k in 0 until n(6, 4)) { // estrelas fixas piscando sobre o círculo
            val th = TAU * (hash(k * 5) + spinA(tipo) * ts * 0.5f)
            val rad = 0.55f + 0.4f * hash(k * 5 + 1)
            val x = floor(rr * rad * cos(th) + 0.5f).toInt()
            val y = floor(ry * rad * sin(th) + 0.5f).toInt()
            val tw = 0.5f + 0.5f * sin(ts * 4f + k * 1.9f)
            sparkle(x, y, if (tw > 0.7f) 2 else 1, c(AuraPalette.LIGHT, k / 6f), c(AuraPalette.HOT, k / 6f), aa * (0.5f + 0.5f * tw))
        }
        AuraTipo.NENHUMA -> {}
    }
}
