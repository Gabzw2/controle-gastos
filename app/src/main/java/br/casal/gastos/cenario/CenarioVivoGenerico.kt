package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import kotlin.math.PI
import kotlin.math.min
import kotlin.math.sin

/*
 * Elementos VIVOS genéricos dos temas (dados em [Vivo], ver MascotEnvironment.kt): desenhados em código por cima das camadas
 * WebP, no mesmo esquema do piloto (CenarioVivo.kt): funções puras do tempo, loop sem emenda (cic/osc do VCtx), culling pela
 * faixa x visível [v] da camada. O piloto "dragao_negro" não passa por aqui.
 */

private const val DPI = (2 * PI).toFloat()
private val GRAD_FEIXE = CacheBrush()

private fun Color.al(a: Float) = copy(alpha = a.coerceIn(0f, 1f))
private fun suave(x: Float, a: Float, b: Float): Float {
    val k = ((x - a) / (b - a)).coerceIn(0f, 1f)
    return k * k * (3f - 2f * k)
}
private fun envl(u: Float, a: Float, b: Float): Float = suave(u, 0f, a) * (1f - suave(u, b, 1f))

internal fun DrawScope.vivosGenericos(def: CenarioDef, plano: Plano?, c: VCtx, v: FloatArray?) {
    for (e in def.vivos) {
        if (plano == null) {
            if (!e.frente) continue
        } else if (e.frente || e.plano != plano) continue
        desenharVivo(e, c, v)
    }
}

private fun dentro(v: FloatArray?, x0: Float, x1: Float): Boolean = v == null || (x1 >= v[0] && x0 <= v[1])

private fun DrawScope.desenharVivo(e: Vivo, c: VCtx, v: FloatArray?) {
    val noite = min(1.3f, c.luzK)
    when (e.tipo) {
        TipoVivo.CHAMA -> if (dentro(v, e.x - 40f, e.x + 40f)) {
            chamaViva(c, e.x, e.y, e.a, e.b, e.seed * 1.7f, e.alfa, cor = e.cor, miolo = e.cor2)
        }
        TipoVivo.COLUNA -> if (dentro(v, e.x - e.b - 30f, e.x + e.b + 30f)) {
            coluna(c, e.x, e.y, e.a, e.b, e.n, e.periodo, e.cor, e.alfa, 3f, 8f + e.a * 0.07f, e.seed, e.plus)
        }
        TipoVivo.CRISTAL -> if (dentro(v, e.x, e.x + e.a)) {
            for (i in 0 until e.n) {
                val u = c.cic(e.periodo * (0.7f + 0.6f * h01(i, e.seed)), h01(i, e.seed + 1))
                val flash = suave(u, 0f, 0.16f) * (1f - suave(u, 0.16f, 0.42f))
                val a = flash * noite * e.alfa
                if (a < 0.03f) continue
                val x = e.x + e.a * h01(i, e.seed + 2)
                val y = e.y + e.b * h01(i, e.seed + 3)
                val r = 3.5f + 4.5f * h01(i, e.seed + 4)
                puff(x, y, r * 3.2f, e.cor, a * 0.4f, plus = true)
                brilhoEstrela(x, y, r * (0.5f + 0.5f * flash), e.cor2.al(a))
            }
        }
        TipoVivo.ESTRELAS -> if (dentro(v, e.x, e.x + e.a)) {
            for (i in 0 until e.n) {
                val x = e.x + e.a * h01(i, e.seed + 2)
                val y = e.y + e.b * h01(i, e.seed + 3)
                val tw = 0.5f + 0.5f * sin(DPI * c.cic(1.8f + 4f * h01(i, e.seed + 5), h01(i, e.seed + 6)))
                val a = (0.25f + 0.75f * tw * tw) * e.alfa * noite
                val r = 0.7f + 0.9f * h01(i, e.seed + 7)
                drawCircle((if (i % 3 == 0) e.cor2 else e.cor).al(a), r, Offset(x, y), blendMode = BlendMode.Plus)
                if (r > 1.3f && tw > 0.6f) {
                    drawLine(e.cor.al(a * 0.7f), Offset(x - r * 3f, y), Offset(x + r * 3f, y), strokeWidth = 0.5f, blendMode = BlendMode.Plus)
                    drawLine(e.cor.al(a * 0.7f), Offset(x, y - r * 3f), Offset(x, y + r * 3f), strokeWidth = 0.5f, blendMode = BlendMode.Plus)
                }
            }
        }
        TipoVivo.COMETA -> {
            // uma risca que cruza a cada [periodo] s (cada [n] uma diferente)
            val idx = c.cicIdx(e.periodo, h01(0, e.seed))
            val u = c.cic(e.periodo, h01(0, e.seed))
            val jx = (h01(idx, e.seed + 1) - 0.5f) * e.a * 0.5f
            val prog = (u / 0.28f).coerceIn(0f, 1f)
            if (u < 0.28f && dentro(v, e.x + jx, e.x + jx + e.a)) {
                val hx = e.x + jx + e.a * prog; val hy = e.y + e.b * prog
                val fade = 1f - suave(prog, 0.55f, 1f)
                for (k in 0 until 14) {
                    val t = k / 14f
                    val px = hx - e.a * 0.22f * t; val py = hy - e.b * 0.22f * t
                    puff(px, py, 3.5f * (1f - t) + 1f, e.cor, 0.7f * (1f - t) * fade * e.alfa, plus = true)
                }
                drawCircle(Color.White.al(fade * e.alfa), 1.4f, Offset(hx, hy), blendMode = BlendMode.Plus)
            }
        }
        TipoVivo.NUVENS -> for (i in 0 until e.n) {
            val span = 900f
            val u = c.lin(1000f / e.periodo, span, h01(i, e.seed) + i.toFloat() / e.n)
            val x = -120f + span * u
            if (!dentro(v, x - 100f, x + 100f)) continue
            val y = e.y + e.b * h01(i, e.seed + 3) + 1.6f * c.osc(0.15f, h01(i, e.seed + 4))
            val larg = e.a * (0.7f + 0.6f * h01(i, e.seed + 5))
            val topo = c.tingir(e.cor); val base = c.tingir(e.cor2)
            val a = e.alfa * (0.55f + 0.45f * c.sol)
            val pf = listOf(Triple(-0.30f, 0.05f, 0.20f), Triple(-0.10f, -0.08f, 0.27f), Triple(0.12f, -0.04f, 0.24f), Triple(0.32f, 0.04f, 0.18f), Triple(0.0f, 0.06f, 0.32f))
            for ((dx, dy, r) in pf) puff(x + dx * larg, y + dy * larg * 0.5f, r * larg * 1.15f, base, a * 0.8f, sy = 0.5f)
            for ((dx, dy, r) in pf) puff(x + dx * larg, y + (dy - 0.06f) * larg * 0.5f, r * larg * 0.9f, topo, a * 0.75f, sy = 0.5f)
        }
        TipoVivo.PASSAROS -> for (i in 0 until e.n) {
            val prof = 0.65f + 0.7f * h01(i, e.seed)
            val vel = 18f + 22f * prof
            val span = 1000f
            val dir = if (i % 2 == 0) 1f else -1f
            val u = c.lin(vel, span, h01(i, e.seed + 2))
            val x = if (dir > 0) -60f + span * u else 800f - span * u
            if (!dentro(v, x - 20f, x + 20f)) continue
            val y = e.y + e.b * h01(i, e.seed + 3) + 6f * sin(DPI * (u * 3f + h01(i, e.seed + 4)))
            passaroGen(x, y, e.a * prof, dir, c.t * (2.3f + 1.2f * h01(i, e.seed + 5)) + h01(i, e.seed + 6) * 6f, e.cor.al(0.55f + 0.3f * prof))
        }
        TipoVivo.FEIXE -> if (dentro(v, e.x - e.a - 20f, e.x + e.a + 20f)) {
            val br = 0.7f + 0.35f * c.org(e.seed.toFloat(), 0.4f)
            val p = caminhoA().apply { moveTo(e.x - 10f, e.y); lineTo(e.x + 10f, e.y); lineTo(e.x + e.a + 10f, e.y + e.b); lineTo(e.x - e.a - 10f, e.y + e.b); close() }
            val topo = e.cor.al(0.20f * br * e.alfa)
            val meio = e.cor.al(0.08f * br * e.alfa)
            val altura = (e.y.toRawBits().toLong() shl 32) or (e.b.toRawBits().toLong() and 0xFFFFFFFFL)
            val luz = GRAD_FEIXE.obter(topo.value.toLong(), meio.value.toLong(), altura) {
                Brush.verticalGradient(0f to topo, 0.6f to meio, 1f to e.cor.al(0f), startY = e.y, endY = e.y + e.b)
            }
            drawPath(p, luz, blendMode = BlendMode.Plus)
            for (i in 0 until e.n) {
                val u = c.cic(11f + 8f * h01(i, e.seed + 1), h01(i, e.seed + 2))
                val y = e.y + e.b * u
                val k = (y - e.y) / e.b
                val x = e.x + (e.a * k + 10f) * (2f * h01(i, e.seed + 3) - 1f) + 5f * sin(DPI * (u * 1.5f + h01(i, 4)))
                val tw = 0.55f + 0.45f * sin(DPI * c.cic(2.4f + 3f * h01(i, e.seed + 5), h01(i, e.seed + 6)))
                drawCircle(e.cor2.al(envl(u, 0.12f, 0.7f) * tw * 0.8f * e.alfa), 0.7f + h01(i, e.seed + 7), Offset(x, y), blendMode = BlendMode.Plus)
            }
        }
        TipoVivo.NEVE, TipoVivo.SOBE -> if (dentro(v, e.x - 30f, e.x + e.a + 30f)) {
            val sobe = e.tipo == TipoVivo.SOBE
            for (i in 0 until e.n) {
                val per = e.periodo * (0.75f + 0.5f * h01(i, e.seed))
                val u = c.cic(per, h01(i, e.seed + 1))
                val x = e.x + e.a * h01(i, e.seed + 2) + 7f * sin(DPI * (u * 1.3f + h01(i, e.seed + 3)))
                val y = if (sobe) e.y + e.b * (1f - u) else e.y + e.b * u
                val a = envl(u, 0.12f, 0.8f) * e.alfa * (0.55f + 0.45f * h01(i, e.seed + 4))
                val r = 0.8f + 1.5f * h01(i, e.seed + 5)
                if (e.plus) puff(x, y, r * 3.2f, e.cor, a * 0.45f, plus = true)
                drawCircle((if (i % 4 == 0) e.cor2 else e.cor).al(a), r, Offset(x, y), blendMode = if (e.plus) BlendMode.Plus else BlendMode.SrcOver)
            }
        }
    }
}

private fun DrawScope.brilhoEstrela(x: Float, y: Float, r: Float, cor: Color) {
    val k = r * 0.16f
    val p = caminhoA().apply {
        moveTo(x, y - r); lineTo(x + k, y - k); lineTo(x + r, y); lineTo(x + k, y + k); lineTo(x, y + r); lineTo(x - k, y + k); lineTo(x - r, y); lineTo(x - k, y - k); close()
    }
    drawPath(p, cor, blendMode = BlendMode.Plus)
}

private fun DrawScope.passaroGen(x: Float, y: Float, s: Float, dir: Float, ph: Float, cor: Color) {
    val flap = sin(DPI * ph)
    val tipY = -s * (1.6f * flap + 0.4f)
    val p = caminhoA().apply {
        moveTo(x - dir * s * 4f, y + tipY)
        quadraticBezierTo(x - dir * s * 2f, y - s * 1.2f + tipY * 0.2f, x, y)
        quadraticBezierTo(x + dir * s * 2f, y - s * 1.2f + tipY * 0.2f, x + dir * s * 4f, y + tipY)
        quadraticBezierTo(x + dir * s * 2f, y - s * 0.2f + tipY * 0.2f, x, y + s * 0.7f)
        quadraticBezierTo(x - dir * s * 2f, y - s * 0.2f + tipY * 0.2f, x - dir * s * 4f, y + tipY)
        close()
    }
    drawPath(p, cor)
}
