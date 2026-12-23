package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.LayoutDirection
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.roundToInt

/*
 * Cache em bitmap das 3 camadas da aura (Compose puro, sem android.*).
 *
 * O desenho direto da aura são centenas de Paths com gradiente por quadro. Aqui cada camada (chão, traseira, frontal) é
 * desenhada UMA vez por passo da aura numa ImageBitmap em RESOLUÇÃO REDUZIDA (1 texel = ds px de tela; ds = 1 ou 2 conforme o
 * tamanho do corpo) e vai para a tela com UM drawImage (bilinear). Entre dois passos nada é redesenhado: a
 * traseira/frontal só se deslocam com a elevação; o chão é refeito se a elevação mudou. Não aloca por quadro.
 */

/** Uma camada em cache: bitmap em resolução de arte + o que foi usado para desenhá-lo. */
private class AuraPlane(val follow: Float) {
    var bmp: ImageBitmap? = null
    var canvas: Canvas? = null
    var cols = 0
    var rows = 0

    /** Deslocamento (px de tela, 0 até pp-1) que alinha a grade do bitmap à origem das células da camada. */
    var shiftX = 0
    var shiftY = 0

    /** Pé (px de tela, inteiro) quando foi desenhada: a diferença para o de agora é quanto o mascote andou. */
    var originX = 0

    /** Origem Y (px de tela) da camada quando foi desenhada: a diferença para a de agora é o deslocamento da elevação. */
    var originY = 0
}

class AuraRaster {
    private val ground = AuraPlane(follow = 0f)
    private val back = AuraPlane(follow = FOLLOW)
    private val front = AuraPlane(follow = FOLLOW)
    private val scope = CanvasDrawScope()
    private val density = Density(1f)

    private var lastFx: AuraFx? = null
    private var lastRev = -1
    private var lastFeetX = Float.NaN
    private var lastFeetY = Float.NaN
    private var lastBody = Float.NaN
    private var lastDs = -1
    private var lastW = -1f
    private var lastH = -1f
    private var lastGroundLift = Int.MIN_VALUE

    /** Quantas vezes as camadas foram redesenhadas (diagnóstico e testes). */
    var renders = 0
        private set

    /**
     * Garante que as camadas de [fx] estejam em dia para o enquadramento dado ([feet], [bodyPx], área [w] x [h]);
     * redesenha só o que mudou. [pp] é só uma dica (a resolução do bitmap é escolhida por [downscale]). Devolve true se
     * redesenhou algo.
     */
    fun prepare(fx: AuraFx, feet: Offset, bodyPx: Float, pp: Float, w: Float, h: Float): Boolean {
        if (fx.aura.isNone || !(w > 8f && h > 8f && pp >= 1f && bodyPx > 4f && feet.x.isFinite() && feet.y.isFinite())) {
            lastFx = null
            return false
        }
        val ds = downscale(bodyPx)
        val groundLift = (fx.liftPx / (2f * ds)).roundToInt()
        // andando ou rolando a tela, o pé muda a cada quadro: até o próximo passo da aura a imagem só se desloca (ver
        // [blit]). Parada (movimento reduzido) não há próximo passo, então qualquer mudança redesenha.
        val tolerancia = if (fx.reducedMotion) 0f else MAX_DESLOCAMENTO_PX
        val andou = !(abs(feet.x - lastFeetX) <= tolerancia && abs(feet.y - lastFeetY) <= tolerancia)
        val allDirty = fx !== lastFx || fx.rev != lastRev || andou ||
            bodyPx != lastBody || ds != lastDs || w != lastW || h != lastH
        // o chão encolhe com a elevação: refaz quando ela muda de um quadradinho; trás/frente só se deslocam
        val groundDirty = allDirty || groundLift != lastGroundLift
        if (!groundDirty) return false
        render(ground, fx, feet, bodyPx, ds, w, h) { f, ft, b, hr -> drawAuraGroundH(f, ft, b, hr) }
        if (allDirty) {
            render(back, fx, feet, bodyPx, ds, w, h) { f, ft, b, hr -> drawAuraBackH(f, ft, b, hr) }
            render(front, fx, feet, bodyPx, ds, w, h) { f, ft, b, hr -> drawAuraFrontH(f, ft, b, hr) }
        }
        renders++
        if (allDirty) { lastFeetX = feet.x; lastFeetY = feet.y }
        lastFx = fx; lastRev = fx.rev; lastBody = bodyPx
        lastDs = ds; lastW = w; lastH = h; lastGroundLift = groundLift
        return true
    }

    private inline fun render(
        pl: AuraPlane, fx: AuraFx, feet: Offset, bodyPx: Float, pp: Int, w: Float, h: Float,
        crossinline draw: DrawScope.(AuraFx, Offset, Float, Float) -> Unit,
    ) {
        val ox = feet.x.roundToInt()
        val oy = auraOriginY(fx, feet.y, pl.follow)
        val shX = ((-ox % pp) + pp) % pp
        val shY = ((-oy % pp) + pp) % pp
        // tamanho pelo maior alinhamento possível: não oscila 1 coluna (e realoca) conforme o pé anda
        val cols = ceil((w + pp - 1) / pp).toInt().coerceAtLeast(1)
        val rows = ceil((h + pp - 1) / pp).toInt().coerceAtLeast(1)
        if (pl.bmp == null || pl.cols != cols || pl.rows != rows) {
            val bm = ImageBitmap(cols, rows)
            pl.bmp = bm
            pl.canvas = Canvas(bm)
            pl.cols = cols
            pl.rows = rows
        }
        pl.shiftX = shX
        pl.shiftY = shY
        pl.originX = ox
        pl.originY = oy
        val cv = pl.canvas ?: return
        val inv = 1f / pp
        // o desenho segue em coordenadas de TELA (feet, bodyPx, pp px por célula); o bitmap só o reduz por pp
        scope.draw(density, LayoutDirection.Ltr, cv, Size(w, h)) {
            drawRect(Color.Transparent, blendMode = BlendMode.Clear)
            scale(inv, inv, pivot = Offset.Zero) {
                translate(shX.toFloat(), shY.toFloat()) {
                    this.draw(fx, feet, bodyPx, pp.toFloat()) // pp = ds: espessura mínima de traço em px de tela
                }
            }
        }
    }

    /** Desenha a camada de chão (atrás de tudo). Chame depois de [prepare]. */
    fun drawGround(to: DrawScope, fx: AuraFx, feet: Offset) = blit(to, ground, fx, feet)

    /** Desenha a camada traseira (atrás do sprite). */
    fun drawBack(to: DrawScope, fx: AuraFx, feet: Offset) = blit(to, back, fx, feet)

    /** Desenha a camada frontal (na frente do sprite). */
    fun drawFront(to: DrawScope, fx: AuraFx, feet: Offset) = blit(to, front, fx, feet)

    private fun blit(to: DrawScope, pl: AuraPlane, fx: AuraFx, feet: Offset) {
        val bm = pl.bmp ?: return
        if (fx !== lastFx || fx.aura.isNone) return
        val pp = lastDs
        // elevação mudou desde o desenho: desloca em px inteiros de tela (o chão tem follow 0: não se mexe)
        val dx = feet.x.roundToInt() - pl.originX
        val dy = auraOriginY(fx, feet.y, pl.follow) - pl.originY
        to.drawImage(
            bm,
            srcOffset = IntOffset.Zero,
            srcSize = IntSize(pl.cols, pl.rows),
            dstOffset = IntOffset(-pl.shiftX + dx, -pl.shiftY + dy),
            dstSize = IntSize(pl.cols * pp, pl.rows * pp),
            filterQuality = if (pp > 1) FilterQuality.Low else FilterQuality.None,
        )
    }

    companion object {
        /** Deslocamento máximo do pé (px) entre dois passos da aura sem redesenhar; acima disso é salto, não passo. */
        private const val MAX_DESLOCAMENTO_PX = 24f

        /** Fator de redução do bitmap (1 = resolução cheia, 2 = metade) conforme a altura do corpo na tela. */
        fun downscale(bodyPx: Float): Int = if (bodyPx >= 390f) 2 else 1
    }
}
