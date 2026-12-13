package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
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
 * Desenho das auras (Compose puro: androidx.compose.ui.graphics/geometry/drawscope, SEM android.*).
 *
 * Estética HD-2D: tudo que é "forma" é desenhado em quadradinhos alinhados à grade do pixel de arte
 * (tamanho = [pixelPx], por padrão bodyPx/110, o mesmo do sprite), sem antialias, com rampa de 5 tons e
 * contorno (lê bem em fundo claro e escuro). Só os brilhos suaves (bloom) usam elipses em faixas com
 * BlendMode.Plus por baixo, que no fundo escuro "estouram" para luz e no claro ficam como névoa discreta.
 *
 * Contrato: feet = ponto do chão sob o mascote; bodyPx = altura do corpo na tela. A grade é ancorada nos pés.
 */

private const val TAU = (2.0 * PI).toFloat()

/** Chão: círculos mágicos achatados (scaleY ~0.35), runas girando em sentidos opostos, ondas pulsando. */
fun DrawScope.drawAuraGround(fx: AuraFx, feet: Offset, bodyPx: Float, pixelPx: Float = bodyPx / 110f) {
    val pen = fx.pen
    if (!pen.begin(this, fx, feet, bodyPx, pixelPx, follow = 0f)) return
    pen.drawGround(fx.sim)
    pen.end()
}

/** Traseira (atrás do sprite): pilares/chamas/raios/asas/névoa elemental, com brilho aditivo por baixo. */
fun DrawScope.drawAuraBack(fx: AuraFx, feet: Offset, bodyPx: Float, pixelPx: Float = bodyPx / 110f) {
    val pen = fx.pen
    if (!pen.begin(this, fx, feet, bodyPx, pixelPx, follow = FOLLOW)) return
    pen.drawBack(fx.sim)
    pen.end()
}

/** Frontal (na frente do sprite): partículas, fitas e relâmpagos que passam por cima. */
fun DrawScope.drawAuraFront(fx: AuraFx, feet: Offset, bodyPx: Float, pixelPx: Float = bodyPx / 110f) {
    val pen = fx.pen
    if (!pen.begin(this, fx, feet, bodyPx, pixelPx, follow = FOLLOW)) return
    pen.drawFront(fx.sim)
    pen.end()
}

/** Fração da elevação do mascote que a traseira/frontal acompanham (o chão fica no chão). */
internal const val FOLLOW = 0.9f

/** Lado (px de tela, inteiro) do quadradinho da aura: [pixelPx] arredondado; o card compacto nunca desce de 2 px. */
internal fun auraPixel(compact: Boolean, pixelPx: Float, bodyPx: Float): Float {
    val raw = if (pixelPx.isFinite()) pixelPx.roundToInt().toFloat() else (bodyPx / 110f).roundToInt().toFloat()
    return max(if (compact) 2f else 1f, raw)
}

/** Origem (pés já com a elevação da camada) em px de tela inteiros, como a caneta a calcula em [AuraPen.begin]. */
internal fun auraOriginY(fx: AuraFx, feetY: Float, follow: Float): Int = (feetY - fx.liftPx * follow).roundToInt()

// -------------------------------------------------------------------------------------------------------------
// Caneta de pixel art
// -------------------------------------------------------------------------------------------------------------

/**
 * Primitivas de desenho em "células" (1 célula = 1 pixel de arte). Coordenadas em células relativas à origem
 * (pés, já com a elevação), com Y para CIMA. Reutilizada a cada quadro: não aloca.
 */
internal class AuraPen {
    private var sc: DrawScope? = null

    var pp = 4f
    private var ox = 0f
    private var oy = 0f
    private var w = 0f
    private var h = 0f
    private var fadeM = 1f

    /** Altura de corpo visual em células (o sprite mede ~0.72 do "corpo" de 110 px). */
    var B = 79f

    /** Meia largura útil e altura útil (células) disponíveis na tela, para encolher o que não cabe. */
    var halfW = 100f
    var up = 120f
    var down = 20f

    /** Escala vertical (0.5..1) para efeitos altos não encostarem no topo do canvas. */
    var vs = 1f
    var amul = 1f
    var compact = false
    var reduced = false
    var cor = AuraCor.DOURADO
    var tone0 = 0
    var t = 0f
    var dark = false
    var lift = 0f

    /** Contador de retângulos desenhados (diagnóstico/orçamento; acumulado; quem mede zera). */
    var drawCalls = 0
    var ellRects = 0
    var inEll = false

    fun begin(scope: DrawScope, fx: AuraFx, feet: Offset, bodyPx: Float, pixelPx: Float, follow: Float): Boolean {
        val a = fx.aura
        if (a.isNone) return false
        if (!(bodyPx.isFinite() && bodyPx > 4f && feet.x.isFinite() && feet.y.isFinite())) return false
        val wd = scope.size.width
        val ht = scope.size.height
        if (!(wd > 8f && ht > 8f)) return false
        sc = scope
        pp = auraPixel(fx.compact, pixelPx, bodyPx)
        B = bodyPx / pp * 0.72f
        w = wd
        h = ht
        ox = feet.x.roundToInt().toFloat()
        oy = (feet.y - fx.liftPx * follow).roundToInt().toFloat()
        fadeM = max(pp * 5f, 0.09f * min(w, h))
        halfW = min(ox, w - ox) / pp
        up = oy / pp
        down = (h - oy) / pp
        vs = ((up - 4f) / (1.45f * B)).coerceIn(0.5f, 1f)
        val s = fx.sim
        reduced = fx.reducedMotion
        amul = min(1.15f, 0.55f + 0.5f * s.intensity) * (if (reduced) 0.8f else 1f)
        compact = fx.compact
        cor = a.cor
        dark = a.cor.dark
        t = s.time
        lift = fx.liftPx / (bodyPx.coerceAtLeast(1f))
        return true
    }

    fun end() {
        sc = null
    }

    // --------------------------------------------------------------------------------------- cores

    /** Tom [tone] da rampa da cor atual; [phase] desloca o matiz do Arco-íris por elemento. */
    fun c(tone: Int, phase: Float = 0f): Color = Color(AuraPalette.argb(cor, tone, t, phase))

    // --------------------------------------------------------------------------------------- primitivas

    private fun edge(px: Float, py: Float): Float {
        val d = min(min(px, w - px), min(py, h - py)) / fadeM
        val f = d.coerceIn(0f, 1f)
        return f * f * (3f - 2f * f)
    }

    /** Quantiza o alfa em degraus (visual de pixel art): 0.25, 0.5, 0.75, 1. */
    private fun q(a: Float): Float = if (a >= 0.88f) 1f else (floor(a * 4f + 0.5f) / 4f)

    /**
     * Retângulo de células: canto inferior esquerdo em ([ix], [iy]), [nx] x [ny] células. Aplica o fade de borda
     * do canvas e a intensidade; [quant] arredonda o alfa em degraus (formas); false para brilhos suaves.
     */
    fun rect(
        ix: Int, iy: Int, nx: Int, ny: Int, c: Color, a: Float,
        bm: BlendMode = BlendMode.SrcOver, quant: Boolean = true,
    ) {
        val x = ox + ix * pp
        val y = oy - (iy + ny) * pp
        val ew = nx * pp
        val eh = ny * pp
        if (x + ew <= 0f || y + eh <= 0f || x >= w || y >= h) return
        val f = edge(x + ew * 0.5f, y + eh * 0.5f)
        var al = a * f * amul
        if (quant) al = q(al)
        if (al < 0.03f) return
        drawCalls++
        if (inEll) ellRects++
        sc?.drawRect(c, Offset(x, y), Size(ew, eh), alpha = if (al > 1f) 1f else al, blendMode = bm)
    }

    fun cell(ix: Int, iy: Int, c: Color, a: Float = 1f, bm: BlendMode = BlendMode.SrcOver) =
        rect(ix, iy, 1, 1, c, a, bm)

    /** Elipse cheia (uma linha de células por vez). */
    fun fillEllipse(
        cx: Int, cy: Int, rx: Float, ry: Float, c: Color, a: Float,
        bm: BlendMode = BlendMode.SrcOver, quant: Boolean = false,
    ) {
        if (rx < 1f || ry < 1f) return
        inEll = true
        val ryi = ry.toInt()
        for (dy in -ryi..ryi) {
            val k = dy / ry
            val half = (rx * sqrt(max(0f, 1f - k * k))).toInt()
            rect(cx - half, cy + dy, 2 * half + 1, 1, c, a, bm, quant)
        }
        inEll = false
    }

    /** Disco de pixels (raio em células). */
    fun disc(cx: Int, cy: Int, r: Int, c: Color, a: Float, bm: BlendMode = BlendMode.SrcOver, quant: Boolean = true) {
        for (dy in -r..r) {
            val half = sqrt(max(0f, (r * r + r - dy * dy).toFloat())).toInt()
            rect(cx - half, cy + dy, 2 * half + 1, 1, c, a, bm, quant)
        }
    }

    /** Bloom: faixas concêntricas de brilho suave (SrcOver discreto + Plus). */
    fun bloom(cx: Int, cy: Int, rx: Float, ry: Float, a: Float, mainTone: Int = AuraPalette.MAIN, bands: Int = 4) {
        val body = c(mainTone)
        val light = c(AuraPalette.LIGHT)
        for (k in 0 until bands) {
            val s = 1f - k * (0.72f / bands)
            fillEllipse(cx, cy, rx * s, ry * s, body, a * 0.40f)
            fillEllipse(cx, cy, rx * s, ry * s, light, a * 0.55f, BlendMode.Plus)
        }
    }

    // acumulador de corridas (junta células vizinhas na horizontal/vertical em um único retângulo)
    private var runX0 = 0
    private var runX1 = 0
    private var runY0 = 0
    private var runY1 = 0
    private var runOn = false
    private var runThick = 1
    private var runC = Color.Black
    private var runA = 1f
    private var runBm = BlendMode.SrcOver

    private fun runFlush() {
        if (!runOn) return
        val off = runThick / 2
        rect(runX0 - off, runY0 - off, runX1 - runX0 + runThick, runY1 - runY0 + runThick, runC, runA, runBm)
        runOn = false
    }

    private fun runAdd(ix: Int, iy: Int, thick: Int, c: Color, a: Float, bm: BlendMode) {
        if (runOn) {
            if (iy == runY0 && runY1 == runY0 && (ix == runX1 + 1 || ix == runX0 - 1)) {
                if (ix > runX1) runX1 = ix else runX0 = ix
                return
            }
            if (ix == runX0 && runX1 == runX0 && (iy == runY1 + 1 || iy == runY0 - 1)) {
                if (iy > runY1) runY1 = iy else runY0 = iy
                return
            }
            runFlush()
        }
        runOn = true; runX0 = ix; runX1 = ix; runY0 = iy; runY1 = iy
        runThick = thick; runC = c; runA = a; runBm = bm
    }

    /** Linha em degraus (células), espessura quadrada [thick]. */
    fun line(x0: Float, y0: Float, x1: Float, y1: Float, thick: Int, c: Color, a: Float, bm: BlendMode = BlendMode.SrcOver) {
        val dx = x1 - x0
        val dy = y1 - y0
        val n = max(abs(dx), abs(dy)).toInt() + 1
        var lx = Int.MIN_VALUE
        var ly = Int.MIN_VALUE
        for (k in 0..n) {
            val f = k.toFloat() / n
            val ix = (x0 + dx * f).roundToInt()
            val iy = (y0 + dy * f).roundToInt()
            if (ix == lx && iy == ly) continue
            lx = ix; ly = iy
            runAdd(ix, iy, thick, c, a, bm)
        }
        runFlush()
    }

    /** Linha com contorno: passada larga na cor [outline] e miolo na cor [c]. */
    fun line2(x0: Float, y0: Float, x1: Float, y1: Float, thick: Int, outline: Color, c: Color, a: Float) {
        line(x0, y0, x1, y1, thick + 2, outline, a * 0.9f)
        line(x0, y0, x1, y1, thick, c, a)
    }

    /**
     * Anel elíptico em células. [dashes] > 0 recorta em traços ([duty] = fração cheia) que giram com [rot] (voltas).
     */
    fun ring(
        cx: Int, cy: Int, rx: Float, ry: Float, dashes: Int, duty: Float, rot: Float, thick: Int,
        c: Color, a: Float, bm: BlendMode = BlendMode.SrcOver,
    ) {
        val rmax = max(rx, ry)
        if (rmax < 2f) return
        val n = (TAU * rmax * 1.2f).toInt().coerceIn(16, 900)
        var lx = Int.MIN_VALUE
        var ly = Int.MIN_VALUE
        for (k in 0 until n) {
            val f = k.toFloat() / n
            if (dashes > 0) {
                val u = (f - rot) * dashes
                val fr = u - floor(u)
                if (fr > duty) { runFlush(); continue }
            }
            val th = TAU * f
            val ix = cx + (rx * cos(th)).roundToInt()
            val iy = cy + (ry * sin(th)).roundToInt()
            if (ix == lx && iy == ly) continue
            lx = ix; ly = iy
            runAdd(ix, iy, thick, c, a, bm)
        }
        runFlush()
    }

    /** Estrela/polígono {n/skip} inscrito em elipse, girando em [rot] voltas. */
    fun starPoly(
        cx: Int, cy: Int, rx: Float, ry: Float, n: Int, skip: Int, rot: Float, thick: Int,
        c: Color, a: Float, bm: BlendMode = BlendMode.SrcOver,
    ) {
        for (i in 0 until n) {
            val a0 = TAU * (rot + i.toFloat() / n)
            val a1 = TAU * (rot + ((i + skip) % n).toFloat() / n)
            line(
                cx + rx * cos(a0), cy + ry * sin(a0),
                cx + rx * cos(a1), cy + ry * sin(a1), thick, c, a, bm,
            )
        }
    }

    /** Glifo 5x3 centrado em ([cx], [cy]); [id] escolhe o desenho. */
    fun glyph(cx: Int, cy: Int, id: Int, c: Color, a: Float, bm: BlendMode = BlendMode.SrcOver) {
        val bits = GLYPHS[((id % GLYPHS.size) + GLYPHS.size) % GLYPHS.size]
        for (row in 0 until 3) for (col in 0 until 5) {
            if ((bits shr (row * 5 + col)) and 1 != 0) cell(cx - 2 + col, cy + 1 - row, c, a, bm)
        }
    }

    /** Cruz de brilho (estrelinha) de raio [r] (1..3) com centro quente. */
    fun sparkle(cx: Int, cy: Int, r: Int, c: Color, hot: Color, a: Float) {
        for (k in 1..r) {
            val aa = a * (1f - 0.22f * (k - 1))
            cell(cx + k, cy, c, aa); cell(cx - k, cy, c, aa)
            cell(cx, cy + k, c, aa); cell(cx, cy - k, c, aa)
        }
        cell(cx, cy, hot, a)
    }

    // --------------------------------------------------------------------------------------- utilidades

    fun frac(x: Float): Float = x - floor(x)

    /** Hash 0..1 estável (ruído por índice, sem alocação). */
    fun hash(n: Int): Float {
        var x = n * 374761393 + 668265263
        x = (x xor (x ushr 13)) * 1274126177
        x = x xor (x ushr 16)
        return (x and 0xFFFFFF) / 16777215f
    }

    fun ri(x: Float): Int = x.roundToInt()

    /** Escala por qualidade: versão compacta usa menos elementos. */
    fun n(full: Int, small: Int): Int = if (compact) small else full

    companion object {
        /** Glifos 5x3: bit = linha * 5 + coluna (linha 0 = de cima). */
        private fun g(r0: String, r1: String, r2: String): Int {
            var v = 0
            val rows = arrayOf(r0, r1, r2)
            for (r in 0 until 3) for (cc in 0 until 5) if (rows[r][cc] == '#') v = v or (1 shl (r * 5 + cc))
            return v
        }

        val GLYPHS: IntArray = intArrayOf(
            g("#####", "..#..", "#####"),
            g("#...#", ".###.", "..#.."),
            g("##.##", "..#..", "##.##"),
            g("#.#.#", ".###.", "#...#"),
            g(".#.#.", "#####", ".#.#."),
            g("###..", "..#.#", "..###"),
            g("#..##", ".###.", "##..#"),
            g("..#..", "#####", "#.#.#"),
        )
    }
}
