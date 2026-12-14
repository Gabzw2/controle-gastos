package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.clipPath
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.graphics.drawscope.withTransform
import br.casal.gastos.core.cenario.Ambiente
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.math.sqrt

/*
 * Elementos VIVOS dos cenários, desenhados em código por cima das camadas PNG (Compose puro: roda no app e no
 * harness JVM). Tudo é função pura do tempo: nada guarda estado. Coordenadas na ARTE 320x320.
 *
 * Cada ambiente tem 3 ganchos, desenhados dentro do transform de paralaxe do plano correspondente:
 *  - [vivoFundo]  (plano do bg: céu, parede, janela, lareira);
 *  - [vivoMeio]   (plano do chão/meio: bandeiras, braseiro, tela, caldeirão, mesa);
 *  - [vivoFrente] (plano da frente, por cima do mascote: poeira/bokeh na luz).
 * Os osciladores usam número inteiro de voltas por ciclo (loop sem emenda); nuvens e pássaros andam em linha reta
 * e só repetem quando saem da tela.
 */

private const val DOIS_PI = (2 * PI).toFloat()

internal class VCtx(val t: Float, val ciclo: Float, val luzK: Float, val reduzido: Boolean, val tinta: Color = Color.White) {
    /** Escurece/esfria uma cor de arte pelo período do dia (para o que é desenhado em SrcOver, como o resto do cenário). */
    fun tingir(c: Color): Color = Color(c.red * tinta.red, c.green * tinta.green, c.blue * tinta.blue, c.alpha)

    /** Força do sol/luz do céu: manhã ~1.1, tarde 1, noite ~0.45. */
    val sol: Float = (2f - luzK).coerceIn(0.35f, 1.15f)

    private fun voltas(hz: Float): Float = max(1, (hz * ciclo).roundToInt()).toFloat()

    /** Seno de [hz] (aprox.; inteiro de voltas por ciclo) com [fase] em voltas. */
    fun osc(hz: Float, fase: Float = 0f): Float = sin(DOIS_PI * (voltas(hz) * t / ciclo + fase))

    /** Oscilação orgânica 0..1 (três senoides incomensuráveis), fechada no ciclo. */
    fun org(seed: Float, hz: Float = 1f): Float {
        val v = 0.5f * osc(0.9f * hz, seed) + 0.3f * osc(2.1f * hz, seed * 1.7f + 0.3f) + 0.2f * osc(3.7f * hz, seed * 2.3f + 0.9f)
        return (0.5f + 0.5f * v).coerceIn(0f, 1f)
    }

    /** Progresso 0..1 de algo que se repete a cada ~[periodo] s (arredondado para caber inteiro no ciclo). */
    fun cic(periodo: Float, off: Float = 0f): Float {
        val k = max(1, (ciclo / periodo).roundToInt())
        val x = t * k / ciclo + off
        return x - floor(x)
    }

    /** Índice do período corrente (para sortear algo novo a cada volta). */
    fun cicIdx(periodo: Float, off: Float = 0f): Int {
        val k = max(1, (ciclo / periodo).roundToInt())
        return floor(t * k / ciclo + off).toInt()
    }

    /** Progresso 0..1 de movimento em linha reta com [vel] unidades/s numa faixa de [span] (não fecha no ciclo). */
    fun lin(vel: Float, span: Float, off: Float): Float {
        val x = t * vel / span + off
        return x - floor(x)
    }
}

internal fun h01(i: Int, salt: Int): Float {
    var x = i * 374761393 + salt * 668265263
    x = (x xor (x ushr 13)) * 1274126177
    x = x xor (x ushr 16)
    return (x and 0xFFFFFF) / 16777216f
}

private fun Color.a(alfa: Float) = copy(alpha = alfa.coerceIn(0f, 1f))
private fun sm(x: Float, a: Float, b: Float): Float {
    val k = ((x - a) / (b - a)).coerceIn(0f, 1f)
    return k * k * (3f - 2f * k)
}
private fun env(u: Float, a: Float, b: Float): Float = sm(u, 0f, a) * (1f - sm(u, b, 1f))
private fun mixC(a: Color, b: Color, k: Float): Color = Color(
    a.red + (b.red - a.red) * k, a.green + (b.green - a.green) * k, a.blue + (b.blue - a.blue) * k, a.alpha + (b.alpha - a.alpha) * k,
)

// ----------------------------------------------------------------------------------------------------- primitivas

/** Bolha de luz/fumaça macia (gradiente radial). */
internal fun DrawScope.puff(x: Float, y: Float, r: Float, c: Color, alfa: Float, plus: Boolean = false, sy: Float = 1f) {
    if (alfa < 0.01f || r < 0.3f) return
    val br = Brush.radialGradient(0f to c.a(alfa), 0.55f to c.a(alfa * 0.5f), 1f to c.a(0f), center = Offset(x, y), radius = r)
    if (sy == 1f) {
        drawCircle(br, r, Offset(x, y), blendMode = if (plus) BlendMode.Plus else BlendMode.SrcOver)
    } else {
        withTransform({ translate(0f, y * (1f - sy)); scale(1f, sy, Offset(0f, 0f)) }) {
            drawCircle(br, r, Offset(x, y), blendMode = if (plus) BlendMode.Plus else BlendMode.SrcOver)
        }
    }
}

/**
 * Chama viva: 3 línguas sobrepostas (laranja, amarela, núcleo claro) que tremem de forma orgânica, mais brilho aditivo.
 * [h] altura em repouso, [w] largura da base, [k] força.
 */
internal fun DrawScope.chamaViva(c: VCtx, x: Float, y: Float, h: Float, w: Float, seed: Float, k: Float = 1f) {
    val f = if (c.reduzido) 0.9f else 0.72f + 0.5f * c.org(seed * 3.1f, 3.2f)
    val sway = if (c.reduzido) 0f else (c.osc(1.7f, seed) * 0.18f + c.osc(3.9f, seed * 2.7f) * 0.08f) * w
    val hh = h * f
    puff(x, y - hh * 0.45f, max(h, w) * 1.9f, Color(0xFFFF8A30), 0.30f * k * min(1.3f, c.luzK), plus = true)
    fun lingua(ww: Float, alt: Float, sw: Float, c0: Color, c1: Color, c2: Color) {
        val p = Path()
        p.moveTo(x - ww * 0.5f, y)
        p.cubicTo(x - ww * 0.62f, y - alt * 0.35f, x + sw * 0.5f - ww * 0.25f, y - alt * 0.72f, x + sw, y - alt)
        p.cubicTo(x + sw * 0.5f + ww * 0.3f, y - alt * 0.66f, x + ww * 0.62f, y - alt * 0.32f, x + ww * 0.5f, y)
        p.close()
        drawPath(p, Brush.verticalGradient(0f to c2, 0.45f to c1, 1f to c0, startY = y - alt, endY = y))
    }
    lingua(w, hh, sway, Color(0xFFFF6A1C).a(0.95f * k), Color(0xFFFFA030).a(0.85f * k), Color(0xFFFFB040).a(0f))
    lingua(w * 0.62f, hh * 0.72f, sway * 0.75f, Color(0xFFFFB030).a(0.95f * k), Color(0xFFFFE070).a(0.9f * k), Color(0xFFFFF0A0).a(0f))
    lingua(w * 0.3f, hh * 0.42f, sway * 0.5f, Color(0xFFFFF4C0).a(0.95f * k), Color(0xFFFFFFE0).a(0.85f * k), Color(0xFFFFFFFF).a(0f))
}

/**
 * Coluna de vapor/fumaça: [n] bolhas macias subindo de (x0,y0) por [alt] px, balançando [deriva] px, com ciclo ~[periodo] s.
 */
internal fun DrawScope.coluna(
    c: VCtx, x0: Float, y0: Float, alt: Float, deriva: Float, n: Int, periodo: Float, cor: Color, alfa: Float,
    r0: Float, r1: Float, seed: Int, plus: Boolean = false,
) {
    for (i in 0 until n) {
        val per = periodo * (0.8f + 0.4f * h01(i, seed))
        val u = c.cic(per, i.toFloat() / n + h01(i, seed + 5))
        val ph = h01(i, seed + 9)
        val x = x0 + deriva * sin(DOIS_PI * (u * 1.15f + ph)) * (0.25f + 0.75f * u) + deriva * 0.35f * (c.osc(0.35f, ph) * u)
        val y = y0 - alt * u
        val a = env(u, 0.18f, 0.55f) * alfa
        puff(x, y, r0 + (r1 - r0) * u, cor, a, plus)
    }
}

// ----------------------------------------------------------------------------------------------------- ganchos

internal fun DrawScope.vivoFundo(amb: Ambiente, c: VCtx) {
    when (amb) {
        Ambiente.TRABALHO -> trabalhoFundo(c)
        Ambiente.LAZER -> lazerFundo(c)
        Ambiente.CASA -> casaFundo(c)
        Ambiente.COMER -> comerFundo(c)
    }
}

internal fun DrawScope.vivoMeio(amb: Ambiente, c: VCtx) {
    when (amb) {
        Ambiente.TRABALHO -> trabalhoMeio(c)
        Ambiente.LAZER -> lazerMeio(c)
        Ambiente.CASA -> casaMeio(c)
        Ambiente.COMER -> comerMeio(c)
    }
}

internal fun DrawScope.vivoFrente(amb: Ambiente, c: VCtx) {
    when (amb) {
        Ambiente.TRABALHO -> bokehFrente(c, Color(0xFFBFEFFF), 9, 0.18f, 11)
        Ambiente.LAZER -> {}
        Ambiente.CASA -> bokehFrente(c, Color(0xFF9FFFE8), 7, 0.14f, 23)
        Ambiente.COMER -> bokehFrente(c, Color(0xFFFFC890), 8, 0.16f, 37)
    }
}

/** Partículas grandes e desfocadas passando na frente (profundidade): poucas, lentas, sutis. */
private fun DrawScope.bokehFrente(c: VCtx, cor: Color, n: Int, alfa: Float, seed: Int) {
    for (i in 0 until n) {
        val u = c.cic(9f + 7f * h01(i, seed), h01(i, seed + 1))
        val x = 10f + 300f * h01(i, seed + 2) + 14f * sin(DOIS_PI * (u + h01(i, seed + 3)))
        val y = 330f - 250f * u
        val r = 6f + 12f * h01(i, seed + 4)
        puff(x, y, r, cor, alfa * env(u, 0.25f, 0.6f) * min(1.3f, c.luzK), plus = true)
    }
}

// ----------------------------------------------------------------------------------------------------- TRABALHO

private val CIANO_T = Color(0xFF6FE8FF)

private fun DrawScope.trabalhoFundo(c: VCtx) {
    val lua = 0.55f + 0.35f * c.org(1f, 0.6f)
    // brilho da janela e da lua pulsando devagar
    puff(160f, 104f, 82f, Color(0xFF7FB0FF), (0.12f + 0.10f * c.org(3f, 0.5f)) * lua * c.luzK, plus = true)
    puff(178f, 78f, 36f, Color(0xFFCFE4FF), 0.30f * lua * min(1.2f, c.luzK), plus = true)
    // cristais da janela
    for ((i, p) in listOf(Offset(137f, 146f), Offset(195f, 148f)).withIndex()) {
        puff(p.x, p.y, 20f, CIANO_T, (0.22f + 0.28f * c.org(i * 4f + 2f, 0.8f)) * c.luzK, plus = true)
    }
    // facho de luz que desce da janela até o chão (respira), com poeira dentro
    val br = 0.75f + 0.35f * c.org(7f, 0.4f)
    val beam = Path().apply {
        moveTo(122f, 104f); lineTo(198f, 104f); lineTo(252f, 236f); lineTo(70f, 236f); close()
    }
    drawPath(
        beam,
        Brush.verticalGradient(0f to Color(0xFF9FC8FF).a(0.20f * br), 0.5f to Color(0xFF8FB8FF).a(0.09f * br), 1f to Color(0xFF8FB8FF).a(0f), startY = 104f, endY = 236f),
        blendMode = BlendMode.Plus,
    )
    for (i in 0 until 30) {
        val u = c.cic(11f + 8f * h01(i, 31), h01(i, 32))
        val y = 108f + 124f * u
        val kk = (y - 104f) / 132f
        val xl = 122f - 52f * kk
        val xr = 198f + 54f * kk
        val fx = h01(i, 33)
        val x = xl + (xr - xl) * fx + 5f * sin(DOIS_PI * (u * 1.5f + h01(i, 34)))
        val tw = 0.55f + 0.45f * sin(DOIS_PI * (c.cic(2.4f + 3f * h01(i, 35), h01(i, 36))))
        val a = env(u, 0.12f, 0.7f) * tw * 0.8f
        val r = 0.7f + 1.0f * h01(i, 37)
        drawCircle(Color(0xFFDFF0FF).a(a), r, Offset(x, y), blendMode = BlendMode.Plus)
        puff(x, y, r * 4f, Color(0xFF9FD0FF), a * 0.25f, plus = true)
    }
}

private fun DrawScope.trabalhoMeio(c: VCtx) {
    // anel luminoso do chão: base respirando + cometa de luz que dá voltas (2 por ciclo)
    val cx = 160f; val cy = 262f; val rx = 106f; val ry = 24f
    val breath = 0.55f + 0.45f * c.org(2f, 0.7f)
    val head = c.cic(12f, 0f)
    val segs = 60
    for (i in 0 until segs) {
        val th0 = DOIS_PI * i / segs
        val th1 = DOIS_PI * (i + 1) / segs
        val d = ((head - (i + 0.5f) / segs) % 1f + 1f) % 1f
        val comet = if (d < 0.35f) (1f - d / 0.35f).let { it * it * it } else 0f
        val a = (0.16f * breath + 0.85f * comet) * min(1.4f, c.luzK)
        drawLine(
            Color(0xFF8FF0FF).a(a), Offset(cx + rx * cos(th0), cy + ry * sin(th0)), Offset(cx + rx * cos(th1), cy + ry * sin(th1)),
            strokeWidth = 1.6f + 1.4f * comet, cap = StrokeCap.Round, blendMode = BlendMode.Plus,
        )
        if (comet > 0.25f) puff(cx + rx * cos(th0), cy + ry * sin(th0), 9f, CIANO_T, comet * 0.35f, plus = true)
    }
    puff(cx, cy, 110f, CIANO_T, 0.10f * breath * c.luzK, plus = true, sy = 0.25f)
    // fagulhas ciano subindo do anel
    for (i in 0 until 14) {
        val u = c.cic(4.5f + 3f * h01(i, 41), h01(i, 42))
        val th = DOIS_PI * h01(i, 43)
        val x = cx + rx * 0.97f * cos(th) + 3f * sin(DOIS_PI * (u * 2f + h01(i, 44)))
        val y = cy + ry * 0.97f * sin(th) - 38f * u
        val a = env(u, 0.12f, 0.5f) * 0.9f * min(1.3f, c.luzK)
        drawCircle(Color(0xFFCFFAFF).a(a), 0.9f, Offset(x, y), blendMode = BlendMode.Plus)
        puff(x, y, 4f, CIANO_T, a * 0.35f, plus = true)
    }
    // tela holográfica sobre a mesa (direita): painel + linhas de varredura + barras que sobem e descem
    val px0 = 270f; val py0 = 186f; val pw = 30f; val ph = 19f
    val flick = 0.82f + 0.18f * c.osc(5.3f, 0.2f) * c.osc(1.3f)
    drawRect(CIANO_T.a(0.13f * flick), Offset(px0, py0), Size(pw, ph), blendMode = BlendMode.Plus)
    drawRect(CIANO_T.a(0.70f * flick), Offset(px0, py0), Size(pw, ph), style = Stroke(0.8f), blendMode = BlendMode.Plus)
    for (k in 0 until 4) {
        val bh = ph * (0.25f + 0.6f * c.org(k * 5f + 1f, 1.6f))
        drawRect(Color(0xFFB8F6FF).a(0.7f * flick), Offset(px0 + 3f + k * 6.5f, py0 + ph - 2f - bh), Size(4.2f, bh), blendMode = BlendMode.Plus)
    }
    val scan = c.cic(2.4f)
    drawRect(Color.White.a(0.35f * flick), Offset(px0, py0 + ph * scan), Size(pw, 1f), blendMode = BlendMode.Plus)
    puff(px0 + pw / 2f, py0 + ph / 2f, 34f, CIANO_T, 0.20f * flick * c.luzK, plus = true)
    // luz fraca da tela sobre a mesa
    puff(px0 + pw / 2f, py0 + ph + 14f, 30f, CIANO_T, 0.10f * flick * c.luzK, plus = true, sy = 0.5f)
}

// ----------------------------------------------------------------------------------------------------- LAZER

private fun DrawScope.lazerFundo(c: VCtx) {
    val sol = c.sol
    // sol: núcleo pulsando e raios em leque que respiram
    val pulse = 0.65f + 0.35f * c.org(1f, 0.45f)
    puff(165f, 150f, 92f, Color(0xFFFF9A50), 0.15f * pulse * sol, plus = true)
    puff(165f, 150f, 44f, Color(0xFFFFC880), 0.14f * pulse * sol, plus = true)
    clipRect(0f, 0f, 320f, 152f) {
        for (i in 0 until 11) {
            val ang = (-PI.toFloat()) * (0.04f + 0.92f * i / 10f) + 0.05f * c.osc(0.2f, i * 0.13f)
            val len = 120f + 70f * h01(i, 51)
            val wd = 0.06f + 0.05f * h01(i, 52)
            val k = 0.5f + 0.5f * c.osc(0.35f, h01(i, 53))
            val p = Path().apply {
                moveTo(165f, 150f)
                lineTo(165f + cos(ang - wd) * len, 150f + sin(ang - wd) * len)
                lineTo(165f + cos(ang + wd) * len, 150f + sin(ang + wd) * len)
                close()
            }
            drawPath(
                p,
                Brush.radialGradient(0f to Color(0xFFFFD090).a(0.20f * k * sol), 1f to Color(0xFFFFD090).a(0f), center = Offset(165f, 150f), radius = len),
                blendMode = BlendMode.Plus,
            )
        }
    }
    // nuvens em 3 faixas de profundidade (paralaxe própria: mais perto = maior e mais rápida)
    val faixas = listOf(
        Triple(30f, 0.55f, 3.2f), Triple(56f, 0.8f, 5.5f), Triple(86f, 1.15f, 9.0f),
    )
    for ((f, fx) in faixas.withIndex()) {
        val (yBase, esc, vel) = fx
        val n = 3
        val span = 460f
        for (i in 0 until n) {
            val u = c.lin(vel, span, h01(i, 60 + f) + i.toFloat() / n)
            val x = -70f + span * u
            val y = yBase + 12f * h01(i, 64 + f) + 1.6f * c.osc(0.15f, h01(i, 66))
            nuvem(x, y, esc * (46f + 40f * h01(i, 68 + f)), c, 0.55f + 0.1f * f)
        }
    }
    // pássaros
    for (i in 0 until 4) {
        val prof = 0.65f + 0.7f * h01(i, 71)
        val vel = 10f + 14f * prof
        val span = 420f
        val dir = if (i % 2 == 0) 1f else -1f
        val u = c.lin(vel, span, h01(i, 72))
        val x = if (dir > 0) -50f + span * u else 370f - span * u
        val y = 40f + 62f * h01(i, 73) + 5f * sin(DOIS_PI * (u * 3f + h01(i, 74)))
        passaro(x, y, 3.4f * prof, dir, c.t * (2.3f + 1.2f * h01(i, 75)) + h01(i, 76) * 6f, Color(0xFF2A1840).a(0.55f + 0.3f * prof))
    }
}

private fun DrawScope.nuvem(x: Float, y: Float, larg: Float, c: VCtx, alfa: Float) {
    val sol = c.sol
    val top = c.tingir(Color(0xFFFFD6B8))
    val base = c.tingir(Color(0xFFD27090))
    val a = alfa * (0.55f + 0.45f * sol)
    val puffs = listOf(
        Triple(-0.30f, 0.05f, 0.20f), Triple(-0.10f, -0.08f, 0.27f), Triple(0.12f, -0.04f, 0.24f), Triple(0.32f, 0.04f, 0.18f), Triple(0.0f, 0.06f, 0.32f),
    )
    for ((dx, dy, r) in puffs) {
        puff(x + dx * larg, y + dy * larg * 0.5f, r * larg * 1.15f, base, a * 0.8f, sy = 0.5f)
    }
    for ((dx, dy, r) in puffs) {
        puff(x + dx * larg, y + (dy - 0.06f) * larg * 0.5f, r * larg * 0.9f, top, a * 0.75f, sy = 0.5f)
    }
}

private fun DrawScope.passaro(x: Float, y: Float, s: Float, dir: Float, ph: Float, cor: Color) {
    val flap = sin(DOIS_PI * ph)
    val tipY = -s * (1.6f * flap + 0.4f)
    val p = Path().apply {
        moveTo(x - dir * s * 4f, y + tipY)
        quadraticBezierTo(x - dir * s * 2f, y - s * 1.2f + tipY * 0.2f, x, y)
        quadraticBezierTo(x + dir * s * 2f, y - s * 1.2f + tipY * 0.2f, x + dir * s * 4f, y + tipY)
        quadraticBezierTo(x + dir * s * 2f, y - s * 0.2f + tipY * 0.2f, x, y + s * 0.7f)
        quadraticBezierTo(x - dir * s * 2f, y - s * 0.2f + tipY * 0.2f, x - dir * s * 4f, y + tipY)
        close()
    }
    drawPath(p, cor)
}

private fun DrawScope.lazerMeio(c: VCtx) {
    // bandeiras ondulando (mastros assados na arte; o galhardete é desenhado aqui)
    bandeira(c, 24f, 114f, 1f, 0f)
    bandeira(c, 296f, 106f, -1f, 0.37f)
    // brilho vivo dos cristais ambar
    for ((i, p) in listOf(Offset(62f, 202f), Offset(74f, 208f), Offset(262f, 198f)).withIndex()) {
        val k = c.org(i * 3f + 1f, 0.9f)
        puff(p.x, p.y, 16f + 6f * k, Color(0xFFFFB040), (0.20f + 0.25f * k) * c.luzK, plus = true)
    }
    // reflexo quente do pôr do sol no chão rachado
    puff(165f, 270f, 100f, Color(0xFFFFA860), 0.10f * c.sol * (0.7f + 0.3f * c.org(5f, 0.4f)), plus = true, sy = 0.22f)
}

/** Galhardete de [fl]*34 px de comprimento ancorado no mastro em (px,py): malha de 10 colunas ondulando com a ponta mais solta. */
private fun DrawScope.bandeira(c: VCtx, px: Float, py: Float, fl: Float, fase: Float) {
    val cols = 12
    val comp = 36f
    val altura = 30f
    val vento = 0.75f + 0.25f * c.org(fase * 9f + 4f, 0.4f)
    val top = ArrayList<Offset>(cols + 1)
    val bot = ArrayList<Offset>(cols + 1)
    val shade = FloatArray(cols + 1)
    for (i in 0..cols) {
        val s = i.toFloat() / cols
        val w = c.osc(0.55f, fase - s * 0.95f) * 4.5f * s * vento + c.osc(1.35f, fase * 2f - s * 1.7f) * 1.4f * s
        val dw = c.osc(0.55f, fase - s * 0.95f + 0.04f) * 4.5f * s * vento - w
        val x = px + fl * (s * comp * (1f - 0.04f * abs(w)))
        val yt = py + 2f * s + w
        val yb = py + altura - 5f * s + w * 1.05f
        top.add(Offset(x, yt)); bot.add(Offset(x, yb))
        shade[i] = (dw * 9f).coerceIn(-1f, 1f)
    }
    // contorno: borda de cima, entalhe (rabo de andorinha) e borda de baixo
    val rabo = Path()
    rabo.moveTo(top[0].x, top[0].y)
    for (i in 1..cols) rabo.lineTo(top[i].x, top[i].y)
    val notch = Offset(top[cols].x - fl * comp * 0.22f, (top[cols].y + bot[cols].y) * 0.5f)
    rabo.lineTo(notch.x, notch.y)
    rabo.lineTo(bot[cols].x, bot[cols].y)
    for (i in cols - 1 downTo 0) rabo.lineTo(bot[i].x, bot[i].y)
    rabo.close()
    val corBase = c.tingir(Color(0xFFA81E34))
    drawPath(rabo, corBase)
    // sombreado por faixa (luz passando pelas dobras)
    for (i in 0 until cols) {
        val sh = shade[i]
        val p = Path().apply {
            moveTo(top[i].x, top[i].y); lineTo(top[i + 1].x, top[i + 1].y); lineTo(bot[i + 1].x, bot[i + 1].y); lineTo(bot[i].x, bot[i].y); close()
        }
        if (sh > 0f) drawPath(p, c.tingir(Color(0xFFFF8A60)).a(0.40f * sh * c.luzK.coerceAtMost(1.2f))) else drawPath(p, Color(0xFF30060E).a(-0.5f * sh))
    }
    // faixa dourada e losango
    val mid = cols / 3
    drawLine(c.tingir(Color(0xFFE0B050)), Offset((top[1].x + bot[1].x) / 2f, (top[1].y + bot[1].y) / 2f - 1f), Offset((top[cols - 2].x + bot[cols - 2].x) / 2f, (top[cols - 2].y + bot[cols - 2].y) / 2f - 1f), strokeWidth = 1.1f)
    val d = Offset((top[mid].x + bot[mid].x) / 2f, (top[mid].y + bot[mid].y) / 2f)
    val dm = Path().apply { moveTo(d.x, d.y - 5f); lineTo(d.x + 3.5f, d.y); lineTo(d.x, d.y + 5f); lineTo(d.x - 3.5f, d.y); close() }
    drawPath(dm, c.tingir(Color(0xFFF0C860)))
    puff(d.x, d.y, 16f, Color(0xFFFF6A30), 0.18f * c.luzK, plus = true)
}

// ----------------------------------------------------------------------------------------------------- CASA

private fun DrawScope.casaFundo(c: VCtx) {
    // luar da janela: halo que respira + facho frio fraco
    val k = c.org(2f, 0.5f)
    puff(152f, 38f, 62f, Color(0xFFAACCFF), (0.14f + 0.12f * k) * min(1.2f, c.luzK), plus = true)
    // reflexos dos cristais: brilhos que acendem em momentos diferentes, como luz correndo pelas faces
    val facetas = listOf(
        Offset(20f, 150f), Offset(38f, 138f), Offset(54f, 160f), Offset(266f, 152f), Offset(284f, 140f), Offset(300f, 158f),
        Offset(116f, 100f), Offset(206f, 96f),
    )
    for ((i, p) in facetas.withIndex()) {
        val u = c.cic(4.5f + 3.5f * h01(i, 81), h01(i, 82))
        val flash = (1f - sm(u, 0f, 0.16f)).let { 1f - it } * (1f - sm(u, 0.16f, 0.42f)) // sobe rápido, some mais devagar
        val a = flash * min(1.3f, c.luzK)
        if (a < 0.03f) continue
        val r = 4f + 5f * h01(i, 83)
        puff(p.x, p.y, r * 3.2f, Color(0xFF7FFFEE), a * 0.40f, plus = true)
        sparkle(p.x, p.y, r * (0.5f + 0.5f * flash), Color(0xFFE8FFFA).a(a))
    }
    // brilho de fundo dos cristais grandes (laterais)
    for ((i, x) in listOf(36f, 288f).withIndex()) {
        puff(x, 150f, 52f, Color(0xFF3CE0D0), (0.12f + 0.16f * c.org(i * 5f + 3f, 0.7f)) * c.luzK, plus = true)
    }
}

/** Estrela de 4 pontas (brilho de cristal). */
private fun DrawScope.sparkle(x: Float, y: Float, r: Float, cor: Color) {
    val k = r * 0.16f
    val p = Path().apply {
        moveTo(x, y - r); lineTo(x + k, y - k); lineTo(x + r, y); lineTo(x + k, y + k); lineTo(x, y + r); lineTo(x - k, y + k); lineTo(x - r, y); lineTo(x - k, y - k); close()
    }
    drawPath(p, cor, blendMode = BlendMode.Plus)
}

private fun DrawScope.casaMeio(c: VCtx) {
    // braseiro (direita): fumaça atrás, chama viva na frente
    val bx = 284f; val by = 242f
    coluna(c, bx, by - 6f, 96f, 16f, 7, 6.5f, Color(0xFF30283A), 0.34f, 4f, 15f, seed = 91)
    coluna(c, bx - 2f, by - 4f, 70f, 10f, 5, 4.2f, Color(0xFFFF9A50), 0.09f, 3f, 9f, seed = 93, plus = true)
    puff(bx, by - 8f, 46f, Color(0xFFFF8A30), 0.30f * (0.7f + 0.3f * c.org(6f, 2f)) * min(1.3f, c.luzK), plus = true)
    chamaViva(c, bx, by - 1f, 24f, 17f, 1.3f)
    chamaViva(c, bx + 2.5f, by - 1f, 13f, 8f, 2.9f, 0.8f)
    // vela do tripé
    chamaViva(c, 103f, 231f, 8f, 4.5f, 4.1f, 0.9f)
    // brilho do tesouro
    for (i in 0 until 6) {
        val u = c.cic(3.2f + 2.4f * h01(i, 101), h01(i, 102))
        val x = 36f + 70f * h01(i, 103)
        val y = 240f + 20f * h01(i, 104)
        val a = sm(u, 0f, 0.1f) * (1f - sm(u, 0.1f, 0.3f)) * min(1.3f, c.luzK)
        if (a > 0.03f) { puff(x, y, 9f, Color(0xFFFFD878), a * 0.4f, plus = true); sparkle(x, y, 2f + 3f * a, Color(0xFFFFF4C0).a(a)) }
    }
}

// ----------------------------------------------------------------------------------------------------- COMER

private fun DrawScope.comerFundo(c: VCtx) {
    // lareira: brilho que pulsa, chamas animadas recortadas na abertura, brasas subindo
    val k = 0.6f + 0.4f * c.org(1f, 1.3f)
    puff(160f, 146f, 132f, Color(0xFFFF6A18), 0.20f * k * min(1.3f, c.luzK), plus = true)
    clipRect(108f, 96f, 212f, 196f) {
        val bases = floatArrayOf(124f, 140f, 156f, 172f, 188f, 202f)
        for ((i, bxx) in bases.withIndex()) {
            chamaViva(c, bxx + 2f * c.osc(0.6f, i * 0.2f), 193f, 40f + 20f * h01(i, 111), 16f + 5f * h01(i, 112), 5f + i * 2.3f, 0.72f)
        }
    }
    for (i in 0 until 12) {
        val u = c.cic(3.4f + 2.2f * h01(i, 121), h01(i, 122))
        val x = 128f + 64f * h01(i, 123) + 10f * sin(DOIS_PI * (u * 1.4f + h01(i, 124))) * u
        val y = 190f - 90f * u
        val a = env(u, 0.1f, 0.4f) * (1f - u) * 1.2f
        drawCircle(Color(0xFFFFD890).a(a), 0.9f + 0.6f * h01(i, 125), Offset(x, y), blendMode = BlendMode.Plus)
        puff(x, y, 4.5f, Color(0xFFFF9A40), a * 0.4f, plus = true)
    }
}

private fun DrawScope.comerMeio(c: VCtx) {
    // vapor dos pratos (esquerda)
    coluna(c, 40f, 214f, 62f, 9f, 6, 4.6f, Color(0xFFFFF4E4), 0.20f, 3f, 11f, seed = 131)
    coluna(c, 58f, 212f, 54f, 8f, 5, 4.0f, Color(0xFFFFF4E4), 0.17f, 3f, 10f, seed = 133)
    // caldeirão: bolhas que estouram + vapor esverdeado
    val cx = 270f; val cy = 229f
    coluna(c, cx - 2f, cy - 2f, 92f, 16f, 7, 5.2f, Color(0xFFE4FFD0), 0.20f, 4f, 15f, seed = 141)
    for (i in 0 until 7) {
        val per = 1.4f + 1.6f * h01(i, 151)
        val u = c.cic(per, h01(i, 152))
        val x = cx - 17f + 34f * h01(i + (c.cicIdx(per, h01(i, 152)) * 7), 153)
        val y = cy + 0.6f * (h01(i + c.cicIdx(per, h01(i, 152)) * 5, 154) - 0.5f) * 5f
        val r = 0.8f + 2.8f * sm(u, 0f, 0.85f)
        if (u < 0.86f) {
            drawCircle(Color(0xFFB8F080).a(0.55f), r, Offset(x, y - r * 0.4f), style = Stroke(0.7f))
            drawCircle(Color(0xFFE8FFD0).a(0.35f), r * 0.35f, Offset(x - r * 0.3f, y - r * 0.7f), blendMode = BlendMode.Plus)
        } else {
            val k = (u - 0.86f) / 0.14f
            drawCircle(Color(0xFFD8FFB8).a(0.6f * (1f - k)), 3f + 5f * k, Offset(x, y - 1f), style = Stroke(0.6f), blendMode = BlendMode.Plus)
        }
    }
    puff(cx, cy, 38f, Color(0xFF90E060), (0.14f + 0.16f * c.org(8f, 1.5f)) * c.luzK, plus = true, sy = 0.5f)
    chamaViva(c, cx - 8f, 266f, 10f, 9f, 6.2f, 0.7f)
    chamaViva(c, cx + 8f, 266f, 9f, 8f, 7.7f, 0.7f)
    // reflexo na mesa: faixa de luz que varre o tampo + reflexo da vela
    val u = c.cic(7f, 0.2f)
    val xs = -30f + 190f * u
    val mesa = Path().apply { moveTo(0f, 214f); lineTo(116f, 214f); lineTo(110f, 236f); lineTo(0f, 238f); close() }
    clipPath(mesa) {
        val g = Path().apply { moveTo(xs, 210f); lineTo(xs + 16f, 210f); lineTo(xs + 4f, 240f); lineTo(xs - 12f, 240f); close() }
        drawPath(g, Brush.horizontalGradient(0f to Color(0xFFFFE0A0).a(0f), 0.5f to Color(0xFFFFE0A0).a(0.22f * c.luzK), 1f to Color(0xFFFFE0A0).a(0f), startX = xs - 12f, endX = xs + 16f), blendMode = BlendMode.Plus)
    }
    puff(6f, 240f, 16f, Color(0xFFFFC080), (0.15f + 0.1f * c.org(2f, 3f)) * c.luzK, plus = true, sy = 0.5f)
}
