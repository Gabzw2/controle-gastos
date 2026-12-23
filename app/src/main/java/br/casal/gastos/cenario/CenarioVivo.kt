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
 * harness JVM). Tudo é função pura do tempo: nada guarda estado. Coordenadas do MUNDO (px de arte 1024x448).
 *
 * Cada ambiente tem 4 ganchos, desenhados dentro do transform do plano correspondente (coordenadas da camada):
 *  - [vivoLonge]  (plano longe, fator 0.25: céu, sol, lua, nuvens e pássaros distantes);
 *  - [vivoFundo]  (plano fundo, 0.6: feixes de janela, lareira, brilhos de cristal);
 *  - [vivoMeio]   (plano do palco, 1.0: bandeiras, braseiro, orbe, caldeirão, mesa);
 *  - [vivoFrente] (em px da JANELA, por cima do mascote: poeira/bokeh na luz).
 * Cada um recebe [v] = faixa x visível na camada (min, max) e só desenha o que cabe nela.
 * Os osciladores usam número inteiro de voltas por ciclo (loop sem emenda); nuvens e pássaros andam em linha reta
 * e só repetem quando saem da tela.
 */

private const val DOIS_PI = (2 * PI).toFloat()

// malha da bandeira (13 pontos: x/y de cima e de baixo)
private val BAND_TX = FloatArray(13)
private val BAND_TY = FloatArray(13)
private val BAND_BX = FloatArray(13)
private val BAND_BY = FloatArray(13)
private val BAND_SHADE = FloatArray(13)

// tabelas constantes dos ganchos (antes recriadas a cada quadro)
private val ANEIS_CX = floatArrayOf(210f, 512f, 814f)
private val NUVENS_LONGE = arrayOf(Triple(70f, 0.6f, 2.2f), Triple(170f, 0.85f, 3.4f), Triple(250f, 1.1f, 5f))
private val NUVENS_FUNDO = arrayOf(Triple(50f, 0.9f, 7f), Triple(150f, 1.2f, 10f), Triple(230f, 1.5f, 14f))
private val CRISTAIS = arrayOf(Offset(190f, 346f), Offset(212f, 358f), Offset(820f, 350f), Offset(796f, 358f), Offset(668f, 315f))
private val LAREIRA_DX = floatArrayOf(-30f, 0f, 30f)
private val CASA_CENTROS = floatArrayOf(60f, 250f, 540f, 735f)
private val NUVEM_PUFFS = arrayOf(
    Triple(-0.30f, 0.05f, 0.20f), Triple(-0.10f, -0.08f, 0.27f), Triple(0.12f, -0.04f, 0.24f), Triple(0.32f, 0.04f, 0.18f), Triple(0.0f, 0.06f, 0.32f),
)

// Paths reaproveitados (o desenho roda numa thread só e o canvas copia o Path ao gravar): sem Path novo por quadro.
// Dois, para os desenhos que precisam de dois ao mesmo tempo (ex.: contorno e faixa da bandeira).
private val PATH_A = Path()
private val PATH_B = Path()
internal fun caminhoA(): Path = PATH_A.also { it.reset() }
internal fun caminhoB(): Path = PATH_B.also { it.reset() }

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
    // gradiente unitário em cache por cor (ver GradienteUnitario): sem Brush novo por bolha, por quadro
    discoRadial(PUFF_GRAD, x, y, r, c, alfa, if (plus) BlendMode.Plus else BlendMode.SrcOver, sy)
}

private val PUFF_GRAD = GradienteUnitario(0.55f, 0.5f)
private val GRAD_CHAMA = CacheBrush()
private val GRAD_LUAR = CacheBrush()
private val GRAD_RAIO = CacheBrush()
private val GRAD_MESA = CacheBrush()

/**
 * Chama viva: 3 línguas sobrepostas (laranja, amarela, núcleo claro) que tremem de forma orgânica, mais brilho aditivo.
 * [h] altura em repouso, [w] largura da base, [k] força.
 */
internal fun DrawScope.chamaViva(c: VCtx, x: Float, y: Float, h: Float, w: Float, seed: Float, k: Float = 1f, cor: Color? = null, miolo: Color? = null) {
    val f = if (c.reduzido) 0.9f else 0.72f + 0.5f * c.org(seed * 3.1f, 3.2f)
    val sway = if (c.reduzido) 0f else (c.osc(1.7f, seed) * 0.18f + c.osc(3.9f, seed * 2.7f) * 0.08f) * w
    val hh = h * f
    // cor == null: fogo laranja do piloto; com cor/miolo: a mesma chama tingida (fogo azul, roxo, verde, de gelo...)
    val fora = cor ?: Color(0xFFFF6A1C)
    val meio = if (cor == null) Color(0xFFFFB030) else mixC(cor, miolo ?: Color.White, 0.5f)
    val meio2 = if (cor == null) Color(0xFFFFE070) else mixC(cor, miolo ?: Color.White, 0.8f)
    val nuc = if (cor == null) Color(0xFFFFF4C0) else mixC(miolo ?: Color.White, Color.White, 0.7f)
    puff(x, y - hh * 0.45f, max(h, w) * 1.9f, cor ?: Color(0xFFFF8A30), 0.30f * k * min(1.3f, c.luzK), plus = true)
    // a língua é desenhada com altura 1 (0 = ponta, 1 = base) e esticada: o gradiente não muda e fica em cache
    fun lingua(ww: Float, alt: Float, sw: Float, c0: Color, c1: Color, c2: Color) {
        val p = caminhoA()
        p.moveTo(x - ww * 0.5f, 1f)
        p.cubicTo(x - ww * 0.62f, 0.65f, x + sw * 0.5f - ww * 0.25f, 0.28f, x + sw, 0f)
        p.cubicTo(x + sw * 0.5f + ww * 0.3f, 0.34f, x + ww * 0.62f, 0.68f, x + ww * 0.5f, 1f)
        p.close()
        val br = GRAD_CHAMA.obter(c0.value.toLong(), c1.value.toLong(), c2.value.toLong()) {
            Brush.verticalGradient(0f to c2, 0.45f to c1, 1f to c0, startY = 0f, endY = 1f)
        }
        withTransform({ translate(0f, y - alt); scale(1f, alt, Offset.Zero) }) { drawPath(p, br) }
    }
    lingua(w, hh, sway, fora.a(0.95f * k), (if (cor == null) Color(0xFFFFA030) else meio).a(0.85f * k), (if (cor == null) Color(0xFFFFB040) else meio).a(0f))
    lingua(w * 0.62f, hh * 0.72f, sway * 0.75f, meio.a(0.95f * k), meio2.a(0.9f * k), (if (cor == null) Color(0xFFFFF0A0) else meio2).a(0f))
    lingua(w * 0.3f, hh * 0.42f, sway * 0.5f, nuc.a(0.95f * k), (if (cor == null) Color(0xFFFFFFE0) else Color.White).a(0.85f * k), Color(0xFFFFFFFF).a(0f))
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

/** Ganchos por TEMA: o piloto ([TEMA_PADRAO]) usa o código dedicado abaixo; os outros, os [Vivo] genéricos do [CenarioDef]. */
internal fun DrawScope.vivoLonge(def: CenarioDef, c: VCtx, v: FloatArray) {
    if (def.tema == TEMA_PADRAO) vivoLonge(def.ambiente, c, v) else vivosGenericos(def, Plano.LONGE, c, v)
}

internal fun DrawScope.vivoFundo(def: CenarioDef, c: VCtx, v: FloatArray) {
    if (def.tema == TEMA_PADRAO) vivoFundo(def.ambiente, c, v) else vivosGenericos(def, Plano.FUNDO, c, v)
}

internal fun DrawScope.vivoMeio(def: CenarioDef, c: VCtx, v: FloatArray) {
    if (def.tema == TEMA_PADRAO) vivoMeio(def.ambiente, c, v) else vivosGenericos(def, Plano.MEIO, c, v)
}

internal fun DrawScope.vivoFrente(def: CenarioDef, c: VCtx) {
    if (def.tema == TEMA_PADRAO) vivoFrente(def.ambiente, c) else vivosGenericos(def, null, c, null)
}

internal fun DrawScope.vivoLonge(amb: Ambiente, c: VCtx, v: FloatArray) {
    when (amb) {
        Ambiente.TRABALHO -> {
            val lua = 0.55f + 0.35f * c.org(1f, 0.6f)
            puff(330f, 120f, 110f, Color(0xFF7FB0FF), (0.12f + 0.10f * c.org(3f, 0.5f)) * lua * c.luzK, plus = true)
            puff(337f, 116f, 40f, Color(0xFFCFE4FF), 0.30f * lua * min(1.2f, c.luzK), plus = true)
        }
        Ambiente.LAZER -> lazerLonge(c, v)
        Ambiente.CASA -> {
            for (i in 0 until 8) {
                val x = 30f + 62f * i
                puff(x, 300f, 58f, Color(0xFF28D8C8), (0.10f + 0.16f * c.org(i * 3f + 1f, 0.6f)) * c.luzK, plus = true)
            }
        }
        Ambiente.COMER -> {
            val k = 0.6f + 0.4f * c.org(2f, 0.9f)
            puff(256f, 330f, 220f, Color(0xFFFF6A18), 0.14f * k * min(1.3f, c.luzK), plus = true, sy = 0.5f)
        }
    }
}

internal fun DrawScope.vivoFundo(amb: Ambiente, c: VCtx, v: FloatArray) {
    when (amb) {
        Ambiente.TRABALHO -> trabalhoFundo(c, v)
        Ambiente.LAZER -> lazerFundo(c, v)
        Ambiente.CASA -> casaFundo(c, v)
        Ambiente.COMER -> comerFundo(c, v)
    }
}

internal fun DrawScope.vivoMeio(amb: Ambiente, c: VCtx, v: FloatArray) {
    when (amb) {
        Ambiente.TRABALHO -> trabalhoMeio(c, v)
        Ambiente.LAZER -> lazerMeio(c, v)
        Ambiente.CASA -> casaMeio(c, v)
        Ambiente.COMER -> comerMeio(c, v)
    }
}

/** Em px da JANELA (0..320): poeira/bokeh na luz, por cima do mascote. */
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

private fun vx(v: FloatArray, x: Float, folga: Float = 0f) = x + folga >= v[0] && x - folga <= v[1]

/** Anel luminoso em perspectiva no chão: base respirando + cometa de luz que dá voltas (1 por 12 s). */
private fun DrawScope.aneloCometa(c: VCtx, cx: Float, cy: Float, rx: Float, ry: Float, cor: Color, fase: Float) {
    val breath = 0.55f + 0.45f * c.org(2f + fase * 5f, 0.7f)
    val head = c.cic(12f, fase)
    val segs = 40
    for (i in 0 until segs) {
        val th0 = DOIS_PI * i / segs
        val th1 = DOIS_PI * (i + 1) / segs
        val d = ((head - (i + 0.5f) / segs) % 1f + 1f) % 1f
        val comet = if (d < 0.35f) (1f - d / 0.35f).let { it * it * it } else 0f
        val a = (0.10f * breath + 0.85f * comet) * min(1.4f, c.luzK)
        drawLine(
            cor.a(a), Offset(cx + rx * cos(th0), cy + ry * sin(th0)), Offset(cx + rx * cos(th1), cy + ry * sin(th1)),
            strokeWidth = 1.4f + 1.4f * comet, cap = StrokeCap.Round, blendMode = BlendMode.Plus,
        )
        if (comet > 0.3f) puff(cx + rx * cos(th0), cy + ry * sin(th0), 8f, cor, comet * 0.3f, plus = true)
    }
}

// ----------------------------------------------------------------------------------------------------- TRABALHO

private val CIANO_T = Color(0xFF6FE8FF)

private fun DrawScope.trabalhoFundo(c: VCtx, v: FloatArray) {
    // feixes de luar descendo de cada janela até o piso (respiram), com poeira dentro
    for (k in 0 until 4) {
        val x0 = k * 192f
        if (!vx(v, x0 + 150f, 130f)) continue
        val br = 0.7f + 0.35f * c.org(7f + k, 0.4f)
        val beam = caminhoA().apply {
            moveTo(x0 + 130f, 70f); lineTo(x0 + 174f, 70f); lineTo(x0 + 250f, 330f); lineTo(x0 + 60f, 330f); close()
        }
        val topo = Color(0xFF9FC8FF).a(0.18f * br)
        val meio = Color(0xFF8FB8FF).a(0.07f * br)
        val luar = GRAD_LUAR.obter(topo.value.toLong(), meio.value.toLong()) {
            Brush.verticalGradient(0f to topo, 0.6f to meio, 1f to Color(0xFF8FB8FF).a(0f), startY = 70f, endY = 330f)
        }
        drawPath(beam, luar, blendMode = BlendMode.Plus)
        for (i in 0 until 12) {
            val u = c.cic(11f + 8f * h01(i + k * 17, 31), h01(i + k * 17, 32))
            val y = 80f + 240f * u
            val kk = (y - 70f) / 260f
            val xl = x0 + 130f - 70f * kk
            val xr = x0 + 174f + 76f * kk
            val x = xl + (xr - xl) * h01(i + k * 17, 33) + 5f * sin(DOIS_PI * (u * 1.5f + h01(i, 34)))
            val tw = 0.55f + 0.45f * sin(DOIS_PI * (c.cic(2.4f + 3f * h01(i, 35), h01(i, 36))))
            val a = env(u, 0.12f, 0.7f) * tw * 0.8f
            val r = 0.7f + 1.0f * h01(i, 37)
            drawCircle(Color(0xFFDFF0FF).a(a), r, Offset(x, y), blendMode = BlendMode.Plus)
        }
    }
}

private fun DrawScope.trabalhoMeio(c: VCtx, v: FloatArray) {
    // anéis rúnicos do piso: cometas de luz
    for (i in ANEIS_CX.indices) {
        val cx = ANEIS_CX[i]
        if (vx(v, cx, 80f)) aneloCometa(c, cx, 393f, 62f, 13f, Color(0xFF8FF0FF), i * 0.31f)
    }
    // esfera armilar: dois anéis que giram (largura da elipse = cos do ângulo) + núcleo pulsando
    if (vx(v, 340f, 40f)) {
        val ax = 340f; val ay = 316f
        for (j in 0 until 2) {
            val ang = DOIS_PI * (c.cic(8f + 3f * j, j * 0.4f))
            val rw = 24f * abs(cos(ang))
            drawOval(Color(0xFFFFD878).a(0.85f), Offset(ax - max(1f, rw), ay - 24f), Size(max(2f, 2f * rw), 48f), style = Stroke(1.4f), blendMode = BlendMode.Plus)
        }
        puff(ax, ay, 18f, CIANO_T, (0.25f + 0.25f * c.org(4f, 1f)) * c.luzK, plus = true)
    }
    // orbe holográfico da mesa: pulsa e solta faíscas; mapa respira
    if (vx(v, 450f, 90f)) {
        val k = c.org(9f, 1.2f)
        puff(450f, 324f, 26f + 6f * k, CIANO_T, (0.3f + 0.3f * k) * c.luzK, plus = true)
        for (i in 0 until 6) {
            val u = c.cic(3f + 2f * h01(i, 41), h01(i, 42))
            val x = 450f + 24f * (h01(i, 43) - 0.5f) + 4f * sin(DOIS_PI * (u * 2f + h01(i, 44)))
            drawCircle(Color(0xFFCFFAFF).a(env(u, 0.12f, 0.5f)), 0.9f, Offset(x, 326f - 40f * u), blendMode = BlendMode.Plus)
        }
        puff(450f, 342f, 60f, CIANO_T, 0.10f * k * c.luzK, plus = true, sy = 0.3f)
    }
    // cristal do pedestal
    if (vx(v, 620f, 40f)) puff(620f, 304f, 30f, CIANO_T, (0.2f + 0.3f * c.org(11f, 0.8f)) * c.luzK, plus = true)
}

// ----------------------------------------------------------------------------------------------------- LAZER

private fun DrawScope.lazerLonge(c: VCtx, v: FloatArray) {
    val sol = c.sol
    val sx = 300f; val sy = 292f
    val pulse = 0.65f + 0.35f * c.org(1f, 0.45f)
    puff(sx, sy, 150f, Color(0xFFFF9A50), 0.15f * pulse * sol, plus = true)
    puff(sx, sy, 70f, Color(0xFFFFC880), 0.14f * pulse * sol, plus = true)
    clipRect(0f, 0f, 512f, 296f) {
        for (i in 0 until 11) {
            val ang = (-PI.toFloat()) * (0.04f + 0.92f * i / 10f) + 0.05f * c.osc(0.2f, i * 0.13f)
            val len = 220f + 120f * h01(i, 51)
            val wd = 0.06f + 0.05f * h01(i, 52)
            val k = 0.5f + 0.5f * c.osc(0.35f, h01(i, 53))
            val p = caminhoA().apply {
                moveTo(sx, sy)
                lineTo(sx + cos(ang - wd) * len, sy + sin(ang - wd) * len)
                lineTo(sx + cos(ang + wd) * len, sy + sin(ang + wd) * len)
                close()
            }
            val centro = Color(0xFFFFD090).a(0.20f * k * sol)
            val raio = GRAD_RAIO.obter(centro.value.toLong(), len.toRawBits().toLong()) {
                Brush.radialGradient(0f to centro, 1f to Color(0xFFFFD090).a(0f), center = Offset(sx, sy), radius = len)
            }
            drawPath(p, raio, blendMode = BlendMode.Plus)
        }
    }
    // nuvens distantes (lentas) e pássaros
    for (f in NUVENS_LONGE.indices) {
        val (yBase, esc, vel) = NUVENS_LONGE[f]
        for (i in 0 until 4) {
            val span = 760f
            val u = c.lin(vel, span, h01(i, 60 + f) + i.toFloat() / 4)
            val x = -120f + span * u
            if (!vx(v, x, 120f)) continue
            nuvem(x, yBase + 14f * h01(i, 64 + f) + 1.6f * c.osc(0.15f, h01(i, 66)), esc * (60f + 50f * h01(i, 68 + f)), c, 0.5f + 0.08f * f)
        }
    }
}

private fun DrawScope.lazerFundo(c: VCtx, v: FloatArray) {
    // bancos de nuvem do plano médio, mais rápidos que os de longe, e pássaros
    for (f in NUVENS_FUNDO.indices) {
        val (yBase, esc, vel) = NUVENS_FUNDO[f]
        for (i in 0 until 4) {
            val span = 1100f
            val u = c.lin(vel, span, h01(i, 160 + f) + i.toFloat() / 4)
            val x = -160f + span * u
            if (!vx(v, x, 140f)) continue
            nuvem(x, yBase + 16f * h01(i, 164 + f) + 1.6f * c.osc(0.15f, h01(i, 166)), esc * (70f + 50f * h01(i, 168 + f)), c, 0.45f + 0.08f * f)
        }
    }
    for (i in 0 until 6) {
        val prof = 0.65f + 0.7f * h01(i, 71)
        val vel = 18f + 22f * prof
        val span = 1000f
        val dir = if (i % 2 == 0) 1f else -1f
        val u = c.lin(vel, span, h01(i, 72))
        val x = if (dir > 0) -60f + span * u else 800f - span * u
        if (!vx(v, x, 20f)) continue
        val y = 50f + 160f * h01(i, 73) + 6f * sin(DOIS_PI * (u * 3f + h01(i, 74)))
        passaro(x, y, 3.4f * prof, dir, c.t * (2.3f + 1.2f * h01(i, 75)) + h01(i, 76) * 6f, Color(0xFF2A1840).a(0.55f + 0.3f * prof))
    }
}

private fun DrawScope.nuvem(x: Float, y: Float, larg: Float, c: VCtx, alfa: Float) {
    val sol = c.sol
    val top = c.tingir(Color(0xFFFFD6B8))
    val base = c.tingir(Color(0xFFD27090))
    val a = alfa * (0.55f + 0.45f * sol)
    val puffs = NUVEM_PUFFS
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

private fun DrawScope.lazerMeio(c: VCtx, v: FloatArray) {
    // bandeiras ondulando (mastros assados na arte; o galhardete é desenhado aqui)
    if (vx(v, 70f, 60f)) bandeira(c, 72f, 76f, 1f, 0f)
    if (vx(v, 954f, 60f)) bandeira(c, 952f, 58f, -1f, 0.37f)
    if (vx(v, 512f, 60f)) bandeira(c, 514f, 292f, 1f, 0.71f)
    // brilho vivo dos cristais âmbar e do monolito
    for (i in CRISTAIS.indices) {
        val p = CRISTAIS[i]
        if (!vx(v, p.x, 30f)) continue
        val k = c.org(i * 3f + 1f, 0.9f)
        puff(p.x, p.y, 20f + 8f * k, Color(0xFFFFB040), (0.18f + 0.25f * k) * c.luzK, plus = true)
    }
    // reflexo quente do pôr do sol no piso
    puff(512f, 392f, 400f, Color(0xFFFFA860), 0.10f * c.sol * (0.7f + 0.3f * c.org(5f, 0.4f)), plus = true, sy = 0.14f)
}

/** Galhardete de [fl]*34 px de comprimento ancorado no mastro em (px,py): malha de 10 colunas ondulando com a ponta mais solta. */
private fun DrawScope.bandeira(c: VCtx, px: Float, py: Float, fl: Float, fase: Float) {
    val cols = 12
    val comp = 36f
    val altura = 30f
    val vento = 0.75f + 0.25f * c.org(fase * 9f + 4f, 0.4f)
    val tx = BAND_TX; val ty = BAND_TY; val qx = BAND_BX; val qy = BAND_BY
    val shade = BAND_SHADE
    for (i in 0..cols) {
        val s = i.toFloat() / cols
        val w = c.osc(0.55f, fase - s * 0.95f) * 4.5f * s * vento + c.osc(1.35f, fase * 2f - s * 1.7f) * 1.4f * s
        val dw = c.osc(0.55f, fase - s * 0.95f + 0.04f) * 4.5f * s * vento - w
        val x = px + fl * (s * comp * (1f - 0.04f * abs(w)))
        val yt = py + 2f * s + w
        val yb = py + altura - 5f * s + w * 1.05f
        tx[i] = x; ty[i] = yt; qx[i] = x; qy[i] = yb
        shade[i] = (dw * 9f).coerceIn(-1f, 1f)
    }
    // contorno: borda de cima, entalhe (rabo de andorinha) e borda de baixo
    val rabo = caminhoA()
    rabo.moveTo(tx[0], ty[0])
    for (i in 1..cols) rabo.lineTo(tx[i], ty[i])
    val notch = Offset(tx[cols] - fl * comp * 0.22f, (ty[cols] + qy[cols]) * 0.5f)
    rabo.lineTo(notch.x, notch.y)
    rabo.lineTo(qx[cols], qy[cols])
    for (i in cols - 1 downTo 0) rabo.lineTo(qx[i], qy[i])
    rabo.close()
    val corBase = c.tingir(Color(0xFFA81E34))
    drawPath(rabo, corBase)
    // sombreado por faixa (luz passando pelas dobras)
    for (i in 0 until cols) {
        val sh = shade[i]
        val p = caminhoB().apply {
            moveTo(tx[i], ty[i]); lineTo(tx[i + 1], ty[i + 1]); lineTo(qx[i + 1], qy[i + 1]); lineTo(qx[i], qy[i]); close()
        }
        if (sh > 0f) drawPath(p, c.tingir(Color(0xFFFF8A60)).a(0.40f * sh * c.luzK.coerceAtMost(1.2f))) else drawPath(p, Color(0xFF30060E).a(-0.5f * sh))
    }
    // faixa dourada e losango
    val mid = cols / 3
    drawLine(c.tingir(Color(0xFFE0B050)), Offset((tx[1] + qx[1]) / 2f, (ty[1] + qy[1]) / 2f - 1f), Offset((tx[cols - 2] + qx[cols - 2]) / 2f, (ty[cols - 2] + qy[cols - 2]) / 2f - 1f), strokeWidth = 1.1f)
    val d = Offset((tx[mid] + qx[mid]) / 2f, (ty[mid] + qy[mid]) / 2f)
    val dm = caminhoB().apply { moveTo(d.x, d.y - 5f); lineTo(d.x + 3.5f, d.y); lineTo(d.x, d.y + 5f); lineTo(d.x - 3.5f, d.y); close() }
    drawPath(dm, c.tingir(Color(0xFFF0C860)))
    puff(d.x, d.y, 16f, Color(0xFFFF6A30), 0.18f * c.luzK, plus = true)
}

// ----------------------------------------------------------------------------------------------------- CASA

private fun DrawScope.casaFundo(c: VCtx, v: FloatArray) {
    // reflexos nos cristais da parede: brilhos que acendem em momentos diferentes
    val centros = CASA_CENTROS
    for (j in centros.indices) {
        val cx = centros[j]
        if (!vx(v, cx, 90f)) continue
        for (i in 0 until 5) {
            val u = c.cic(4.5f + 3.5f * h01(i + j * 7, 81), h01(i + j * 7, 82))
            val flash = sm(u, 0f, 0.16f) * (1f - sm(u, 0.16f, 0.42f))
            val a = flash * min(1.3f, c.luzK)
            if (a < 0.03f) continue
            val x = cx + (h01(i, 83 + j) - 0.5f) * 90f
            val y = 250f + 55f * h01(i, 84 + j)
            val r = 4f + 5f * h01(i, 85)
            puff(x, y, r * 3.2f, Color(0xFF7FFFEE), a * 0.4f, plus = true)
            sparkle(x, y, r * (0.5f + 0.5f * flash), Color(0xFFE8FFFA).a(a))
        }
    }
}

/** Estrela de 4 pontas (brilho de cristal). */
private fun DrawScope.sparkle(x: Float, y: Float, r: Float, cor: Color) {
    val k = r * 0.16f
    val p = caminhoA().apply {
        moveTo(x, y - r); lineTo(x + k, y - k); lineTo(x + r, y); lineTo(x + k, y + k); lineTo(x, y + r); lineTo(x - k, y + k); lineTo(x - r, y); lineTo(x - k, y - k); close()
    }
    drawPath(p, cor, blendMode = BlendMode.Plus)
}

private fun DrawScope.casaMeio(c: VCtx, v: FloatArray) {
    // braseiro (700, 340): fumaça atrás, chama viva na frente
    if (vx(v, 700f, 120f)) {
        val bx = 700f; val by = 342f
        coluna(c, bx, by - 6f, 150f, 22f, 8, 6.5f, Color(0xFF30283A), 0.30f, 5f, 18f, seed = 91)
        coluna(c, bx - 2f, by - 4f, 90f, 12f, 5, 4.2f, Color(0xFFFF9A50), 0.09f, 3f, 9f, seed = 93, plus = true)
        puff(bx, by - 8f, 56f, Color(0xFFFF8A30), 0.30f * (0.7f + 0.3f * c.org(6f, 2f)) * min(1.3f, c.luzK), plus = true)
        chamaViva(c, bx, by - 1f, 26f, 22f, 1.3f)
        chamaViva(c, bx + 3f, by - 1f, 14f, 10f, 2.9f, 0.8f)
    }
    // vela do tripé
    if (vx(v, 469f, 30f)) chamaViva(c, 469f, 332f, 8f, 4.5f, 4.1f, 0.9f)
    // brilho dos tesouros e dos baús
    for (i in 0 until 14) {
        val u = c.cic(3.2f + 2.4f * h01(i, 101), h01(i, 102))
        val base = if (i % 2 == 0) 90f + 70f * (h01(i, 103) - 0.5f) else if (i % 4 == 1) 190f + 24f * (h01(i, 103) - 0.5f) else 820f + 90f * (h01(i, 103) - 0.5f)
        val y = 330f + 30f * h01(i, 104)
        val a = sm(u, 0f, 0.1f) * (1f - sm(u, 0.1f, 0.3f)) * min(1.3f, c.luzK)
        if (a > 0.03f && vx(v, base, 20f)) { puff(base, y, 9f, Color(0xFFFFD878), a * 0.4f, plus = true); sparkle(base, y, 2f + 3f * a, Color(0xFFFFF4C0).a(a)) }
    }
}

// ----------------------------------------------------------------------------------------------------- COMER

private fun DrawScope.comerFundo(c: VCtx, v: FloatArray) {
    // lareira (x 380): chamas animadas recortadas na boca, brasas subindo
    if (!vx(v, 380f, 190f)) return
    val k = 0.6f + 0.4f * c.org(1f, 1.3f)
    puff(380f, 240f, 160f, Color(0xFFFF6A18), 0.20f * k * min(1.3f, c.luzK), plus = true)
    clipRect(292f, 150f, 468f, 298f) {
        val n = 9
        for (i in 0 until n) {
            val bxx = 300f + 160f * i / (n - 1)
            chamaViva(c, bxx + 2f * c.osc(0.6f, i * 0.2f), 296f, 38f + 20f * h01(i, 111), 18f + 6f * h01(i, 112), 5f + i * 2.3f, 0.6f)
        }
    }
    for (i in 0 until 14) {
        val u = c.cic(3.4f + 2.2f * h01(i, 121), h01(i, 122))
        val x = 318f + 124f * h01(i, 123) + 10f * sin(DOIS_PI * (u * 1.4f + h01(i, 124))) * u
        val y = 292f - 150f * u
        val a = env(u, 0.1f, 0.4f) * (1f - u) * 1.2f
        drawCircle(Color(0xFFFFD890).a(a), 0.9f + 0.6f * h01(i, 125), Offset(x, y), blendMode = BlendMode.Plus)
        puff(x, y, 4.5f, Color(0xFFFF9A40), a * 0.4f, plus = true)
    }
}

private fun DrawScope.comerMeio(c: VCtx, v: FloatArray) {
    // vapor dos pratos quentes na mesa
    for (i in 0 until 4) {
        val x = 144f + 46f * (i * 3)
        if (vx(v, x, 20f)) coluna(c, x, 318f, 62f, 9f, 5, 4.6f + i * 0.3f, Color(0xFFFFF4E4), 0.18f, 3f, 11f, seed = 131 + i)
    }
    // caldeirão (880, 330): bolhas que estouram + vapor esverdeado; fogo embaixo
    if (vx(v, 880f, 80f)) {
        val cx = 880f; val cy = 330f
        coluna(c, cx - 2f, cy - 2f, 120f, 20f, 8, 5.2f, Color(0xFFE4FFD0), 0.20f, 4f, 16f, seed = 141)
        for (i in 0 until 8) {
            val per = 1.4f + 1.6f * h01(i, 151)
            val u = c.cic(per, h01(i, 152))
            val x = cx - 34f + 68f * h01(i + (c.cicIdx(per, h01(i, 152)) * 7), 153)
            val y = cy + 0.6f * (h01(i + c.cicIdx(per, h01(i, 152)) * 5, 154) - 0.5f) * 5f
            val r = 1f + 3.4f * sm(u, 0f, 0.85f)
            if (u < 0.86f) {
                drawCircle(Color(0xFFB8F080).a(0.55f), r, Offset(x, y - r * 0.4f), style = Stroke(0.8f))
                drawCircle(Color(0xFFE8FFD0).a(0.35f), r * 0.35f, Offset(x - r * 0.3f, y - r * 0.7f), blendMode = BlendMode.Plus)
            } else {
                val k = (u - 0.86f) / 0.14f
                drawCircle(Color(0xFFD8FFB8).a(0.6f * (1f - k)), 3f + 5f * k, Offset(x, y - 1f), style = Stroke(0.6f), blendMode = BlendMode.Plus)
            }
        }
        puff(cx, cy, 70f, Color(0xFF90E060), (0.14f + 0.16f * c.org(8f, 1.5f)) * c.luzK, plus = true, sy = 0.5f)
        for (i in LAREIRA_DX.indices) chamaViva(c, cx + LAREIRA_DX[i], 372f, 12f, 11f, 6.2f + i * 1.5f, 0.8f)
    }
    // reflexo da luz da lareira varrendo o tampo da mesa
    if (vx(v, 380f, 400f)) {
        val u = c.cic(7f, 0.2f)
        val xs = 100f + 680f * u
        val mesa = caminhoA().apply { moveTo(120f, 324f); lineTo(760f, 324f); lineTo(760f, 340f); lineTo(120f, 340f); close() }
        clipPath(mesa) {
            // faixa desenhada a partir do 0 e levada até a posição: o gradiente é sempre o mesmo
            val g = caminhoB().apply { moveTo(16f, 322f); lineTo(46f, 322f); lineTo(30f, 342f); lineTo(0f, 342f); close() }
            val brilho = Color(0xFFFFE0A0).a(0.25f * c.luzK)
            val br = GRAD_MESA.obter(brilho.value.toLong(), 0L) {
                Brush.horizontalGradient(0f to Color(0xFFFFE0A0).a(0f), 0.5f to brilho, 1f to Color(0xFFFFE0A0).a(0f), startX = 0f, endX = 46f)
            }
            withTransform({ translate(xs - 16f, 0f) }) { drawPath(g, br, blendMode = BlendMode.Plus) }
        }
    }
}
