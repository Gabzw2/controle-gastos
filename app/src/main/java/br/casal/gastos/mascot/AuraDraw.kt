package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import kotlin.math.PI
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

/*
 * Desenho "cinematográfico" das auras (Compose puro: androidx.compose.ui.graphics/geometry/drawscope, SEM android.*).
 *
 * Vetores suaves (Path com contorno/gradiente) em vez de pixel art: círculo rúnico em perspectiva no chão, arcos
 * elétricos ramificados, chamas/cristais/raios/fumaça/espirais atrás do corpo, partículas com profundidade na frente.
 * Os elementos de brilho usam BlendMode.Plus; as formas "sólidas" (chamas escuras, cristais, fragmentos) usam SrcOver
 * para a aura continuar legível em fundo claro.
 *
 * Contrato: feet = ponto do chão sob o mascote; bodyPx = altura do corpo na tela. Todas as medidas derivam de bodyPx.
 * [AuraRaster] desenha estas funções em bitmap de resolução reduzida e só refaz a cada passo da aura.
 */

internal const val TAU = (2.0 * PI).toFloat()

/** Chão: círculo rúnico concêntrico em perspectiva (elipse ~0.32), runas girando em sentidos opostos, brilho pulsante. */
fun DrawScope.drawAuraGround(fx: AuraFx, feet: Offset, bodyPx: Float, pixelPx: Float = bodyPx / 110f) =
    drawAuraGroundH(fx, feet, bodyPx, hairOf(pixelPx))

/** Traseira (atrás do sprite): ondas de energia, chamas/cristais/raios/fumaça, arcos elétricos e partículas ao fundo. */
fun DrawScope.drawAuraBack(fx: AuraFx, feet: Offset, bodyPx: Float, pixelPx: Float = bodyPx / 110f) =
    drawAuraBackH(fx, feet, bodyPx, hairOf(pixelPx))

/** Frontal (na frente do sprite): arcos, névoa e partículas com profundidade que passam por cima. */
fun DrawScope.drawAuraFront(fx: AuraFx, feet: Offset, bodyPx: Float, pixelPx: Float = bodyPx / 110f) =
    drawAuraFrontH(fx, feet, bodyPx, hairOf(pixelPx))

private fun hairOf(pixelPx: Float): Float = if (pixelPx.isFinite()) max(1f, pixelPx * 0.3f) else 1f

internal fun DrawScope.drawAuraGroundH(fx: AuraFx, feet: Offset, bodyPx: Float, hair: Float) {
    val pen = fx.pen
    if (!pen.begin(this, fx, feet, bodyPx, hair, follow = 0f)) return
    pen.drawGround(fx.sim)
    pen.end()
}

internal fun DrawScope.drawAuraBackH(fx: AuraFx, feet: Offset, bodyPx: Float, hair: Float) {
    val pen = fx.pen
    if (!pen.begin(this, fx, feet, bodyPx, hair, follow = FOLLOW)) return
    pen.drawBack(fx.sim)
    pen.end()
}

internal fun DrawScope.drawAuraFrontH(fx: AuraFx, feet: Offset, bodyPx: Float, hair: Float) {
    val pen = fx.pen
    if (!pen.begin(this, fx, feet, bodyPx, hair, follow = FOLLOW)) return
    pen.drawFront(fx.sim)
    pen.end()
}

/** Fração da elevação do mascote que a traseira/frontal acompanham (o chão fica no chão). */
internal const val FOLLOW = 0.9f

/**
 * Fator de grade (px de tela, inteiro) que o [AuraRaster] usa para reduzir a resolução do desenho: [pixelPx] arredondado
 * e limitado (o card compacto nunca desce de 2). Mantido por compatibilidade com o player.
 */
internal fun auraPixel(compact: Boolean, pixelPx: Float, bodyPx: Float): Float {
    val raw = if (pixelPx.isFinite()) pixelPx.roundToInt().toFloat() else (bodyPx / 110f).roundToInt().toFloat()
    return max(if (compact) 2f else 1f, raw)
}

/** Origem Y (pés já com a elevação da camada) em px de tela inteiros, como a caneta a calcula em [AuraPen.begin]. */
internal fun auraOriginY(fx: AuraFx, feetY: Float, follow: Float): Int = (feetY - fx.liftPx * follow).roundToInt()

/**
 * Caneta das auras: estado do quadro (origem, escala, cores) + primitivas de gradiente/traço. Reutilizada a cada passo
 * (não guarda nada entre desenhos além dos Paths e vetores de trabalho).
 */
internal class AuraPen {
    private var sc: DrawScope? = null
    val scope: DrawScope get() = sc!!

    var ox = 0f
    var oy = 0f
    var w = 0f
    var h = 0f

    /** Altura do corpo (px de tela). */
    var B = 100f

    /** Espessura mínima de traço (px de tela) para a resolução em que o desenho vai sair. */
    var hair = 1f

    /** Escalas horizontal/vertical (0.5..1) para os efeitos caberem na área disponível. */
    var sx = 1f
    var sy = 1f
    var halfW = 100f
    var up = 100f
    var down = 20f
    var amul = 1f
    var compact = false
    var reduced = false
    var cor = AuraCor.DOURADO
    var tipo = AuraTipo.LUZ
    var t = 0f
    var dark = false
    var lift = 0f
    private var fadeM = 1f

    /** Contador de primitivas desenhadas (diagnóstico/testes: o desenho direto custa muito mais que o bitmap em cache). */
    var drawCalls = 0

    val path = Path()
    val path2 = Path()
    val runes = AuraRuneBuilder()
    val trunk = FloatArray(AuraArcs.TRUNK_PTS * 2)
    val branch = FloatArray(AuraArcs.BRANCHES * AuraArcs.BRANCH_PTS * 2)

    fun begin(scope: DrawScope, fx: AuraFx, feet: Offset, bodyPx: Float, hairPx: Float, follow: Float): Boolean {
        val a = fx.aura
        if (a.isNone) return false
        if (!(bodyPx.isFinite() && bodyPx > 4f && feet.x.isFinite() && feet.y.isFinite())) return false
        val wd = scope.size.width
        val ht = scope.size.height
        if (!(wd > 8f && ht > 8f)) return false
        sc = scope
        B = bodyPx
        hair = hairPx
        w = wd
        h = ht
        ox = feet.x.roundToInt().toFloat()
        oy = (feet.y - fx.liftPx * follow).roundToInt().toFloat()
        fadeM = max(B * 0.12f, 0.08f * min(w, h))
        halfW = min(ox, w - ox)
        up = oy
        down = h - oy
        sy = ((up - 3f) / (1.5f * B)).coerceIn(0.55f, 1f)
        sx = ((halfW - 3f) / (0.9f * B)).coerceIn(0.55f, 1f)
        val s = fx.sim
        reduced = fx.reducedMotion
        amul = min(1.15f, 0.55f + 0.5f * s.intensity) * (if (reduced) 0.85f else 1f)
        compact = fx.compact
        cor = a.cor
        tipo = a.tipo
        dark = a.cor.dark
        t = if (reduced) 3.3f else s.time
        lift = fx.liftPx / B
        return true
    }

    fun end() {
        sc = null
    }

    // --------------------------------------------------------------------------------------- coordenadas

    /** X de tela de [xB] alturas de corpo à direita do centro. */
    fun X(xB: Float): Float = ox + xB * B * sx

    /** Y de tela de [yB] alturas de corpo acima do chão. */
    fun Y(yB: Float): Float = oy - yB * B * sy

    // --------------------------------------------------------------------------------------- cores

    /** Rampa PRIMÁRIA: a cor escolhida (violeta sombrio na dracônica). Alfa já multiplicado pela intensidade. */
    fun p(tone: Int, a: Float = 1f, phase: Float = 0f): Color {
        val argb = if (tipo == AuraTipo.DRACONICA) AuraViolet.argb(tone) else AuraPalette.argb(cor, tone, t, phase)
        return Color(argb).copy(alpha = (a * amul).coerceIn(0f, 1f))
    }

    /** Rampa de ACENTO: a cor escolhida (ciano na dracônica) - arcos, realces, núcleos. */
    fun s(tone: Int, a: Float = 1f, phase: Float = 0f): Color =
        Color(AuraPalette.argb(cor, tone, t, phase)).copy(alpha = (a * amul).coerceIn(0f, 1f))

    /** Cor sem multiplicar pela intensidade (sombras). */
    fun black(a: Float): Color = Color.Black.copy(alpha = a.coerceIn(0f, 1f))

    fun clear(c: Color): Color = c.copy(alpha = 0f)

    // --------------------------------------------------------------------------------------- utilidades

    fun frac(x: Float): Float = x - floor(x)

    fun hash(n: Int): Float {
        var x = n * 374761393 + 668265263
        x = (x xor (x ushr 13)) * 1274126177
        x = x xor (x ushr 16)
        return (x and 0xFFFFFF) / 16777215f
    }

    fun n(full: Int, small: Int): Int = if (compact) small else full

    private fun smooth(x: Float): Float {
        val k = x.coerceIn(0f, 1f)
        return k * k * (3f - 2f * k)
    }

    /** Esmaece perto das bordas da área de desenho (0..1). */
    fun fadeAt(px: Float, py: Float): Float {
        val d = min(min(px, w - px), min(py, h - py)) / fadeM
        return smooth(d)
    }

    // --------------------------------------------------------------------------------------- primitivas

    fun stroke(pa: Path, c: Color, width: Float, plus: Boolean = false, cap: StrokeCap = StrokeCap.Round) {
        if (c.alpha < 0.01f) return
        drawCalls++
        sc?.drawPath(
            pa, c, style = Stroke(max(width, hair), cap = cap, join = StrokeJoin.Round),
            blendMode = if (plus) BlendMode.Plus else BlendMode.SrcOver,
        )
    }

    fun fill(pa: Path, c: Color, plus: Boolean = false) {
        if (c.alpha < 0.01f) return
        drawCalls++
        sc?.drawPath(pa, c, blendMode = if (plus) BlendMode.Plus else BlendMode.SrcOver)
    }

    fun strokeBrush(pa: Path, b: Brush, width: Float, plus: Boolean = false) {
        drawCalls++
        sc?.drawPath(
            pa, b, style = Stroke(max(width, hair), cap = StrokeCap.Round, join = StrokeJoin.Round),
            blendMode = if (plus) BlendMode.Plus else BlendMode.SrcOver,
        )
    }

    fun fillBrush(pa: Path, b: Brush, plus: Boolean = false) {
        drawCalls++
        sc?.drawPath(pa, b, blendMode = if (plus) BlendMode.Plus else BlendMode.SrcOver)
    }

    fun line(x0: Float, y0: Float, x1: Float, y1: Float, c: Color, width: Float, plus: Boolean = false) {
        if (c.alpha < 0.01f) return
        drawCalls++
        sc?.drawLine(
            c, Offset(x0, y0), Offset(x1, y1), strokeWidth = max(width, hair), cap = StrokeCap.Round,
            blendMode = if (plus) BlendMode.Plus else BlendMode.SrcOver,
        )
    }

    /** Brilho radial (elipse [rx] x [ry] px) com 3 paradas: [c] no centro, [c]*0.4 a meio, transparente na borda. */
    fun glow(cx: Float, cy: Float, rx: Float, ry: Float, c: Color, plus: Boolean = true) {
        if (c.alpha < 0.01f || rx < 1f || ry < 1f) return
        drawCalls++
        val s = sc ?: return
        val br = Brush.radialGradient(
            0f to c, 0.45f to c.copy(alpha = c.alpha * 0.38f), 1f to c.copy(alpha = 0f),
            center = Offset.Zero, radius = rx,
        )
        s.withTransform({ translate(cx, cy); scale(1f, ry / rx, Offset.Zero) }) {
            drawCircle(br, rx, Offset.Zero, blendMode = if (plus) BlendMode.Plus else BlendMode.SrcOver)
        }
    }

    /** Disco pequeno com núcleo quente: brasa/estrela. */
    fun dot(cx: Float, cy: Float, r: Float, glowC: Color, core: Color) {
        glow(cx, cy, r * 2.6f, r * 2.6f, glowC)
        val s = sc ?: return
        if (core.alpha > 0.01f) s.drawCircle(core, max(r * 0.55f, hair * 0.6f), Offset(cx, cy), blendMode = BlendMode.Plus)
    }

    /** Estrela de 4 pontas (brilho), raio [r], com [thin] (0..1) = quão fina. */
    fun sparkle(cx: Float, cy: Float, r: Float, c: Color, plus: Boolean = true, thin: Float = 0.18f) {
        if (c.alpha < 0.01f || r < 0.5f) return
        val pa = path
        pa.reset()
        val k = r * thin
        pa.moveTo(cx, cy - r)
        pa.lineTo(cx + k, cy - k)
        pa.lineTo(cx + r, cy)
        pa.lineTo(cx + k, cy + k)
        pa.lineTo(cx, cy + r)
        pa.lineTo(cx - k, cy + k)
        pa.lineTo(cx - r, cy)
        pa.lineTo(cx - k, cy - k)
        pa.close()
        fill(pa, c, plus)
    }
}
