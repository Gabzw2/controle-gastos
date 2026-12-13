package br.casal.gastos.mascot

import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt

/*
 * Geometria do player 2D: escala INTEIRA responsiva, ancoragem dos pés em peY, espelho horizontal, sombra de contato.
 * Lógica PURA (sem Android e sem Compose), testada na JVM em SpriteLayoutTest. O desenho (SpriteDraw.kt) só aplica
 * estes números; não existe rotação em lugar nenhum: a transformação é só escala (com espelho) e translação.
 */

/** Onde o quadro (cel x cel px de arte) cai na área: canto superior esquerdo em px de tela, escala e pontos de referência. */
class SpriteGeometry(
    val cel: Int,
    val peY: Int,
    val alturaPx: Int,
    /** Escala arte -> tela. Inteira sempre que a área comporta o quadro; fracionária só em áreas menores que 1 quadro. */
    val scale: Float,
    val left: Float,
    val top: Float,
) {
    /** Lado do quadro na tela, em px. */
    val size: Float get() = cel * scale

    /** O ponto do chão sob o mascote (centro do quadro, linha peY), em px de tela. */
    val feetX: Float get() = left + size / 2f
    val feetY: Float get() = top + peY * scale

    /** Altura do corpo na tela (px), para a aura e a sombra. */
    val bodyPx: Float get() = alturaPx * scale

    val isIntegerScale: Boolean get() = scale == floor(scale)
}

/** Transformação de pose sobre o quadro: escala (com espelho) em torno dos pés + subida. Sem rotação. */
class SpriteTransform(
    val pivotX: Float,
    val pivotY: Float,
    /** Negativo = espelhado. */
    val sx: Float,
    val sy: Float,
    /** Deslocamento vertical em px de tela (negativo = sobe). */
    val dy: Float,
) {
    fun mapX(x: Float): Float = pivotX + (x - pivotX) * sx
    fun mapY(y: Float): Float = pivotY + (y - pivotY) * sy + dy

    /** Ponto em px de ARTE (coluna/linha dentro do quadro) -> px de tela. */
    fun mapArt(g: SpriteGeometry, artX: Float, artY: Float): Pair<Float, Float> =
        mapX(g.left + artX * g.scale) to mapY(g.top + artY * g.scale)

    /** A transformação é só escala + translação: nenhuma componente de rotação/cisalhamento. */
    val hasRotation: Boolean get() = false
}

object SpriteLayout {
    /** Limite de lado de textura que assumimos (GL_MAX_TEXTURE_SIZE mínimo comum em aparelhos antigos). */
    const val MAX_TEXTURE_PX = 4096

    /**
     * Quanto a caixa pode passar da área (fração) para ainda assim usar a escala 2: a caixa é a UNIÃO de todos os
     * quadros de todos os clipes (asas abertas de um clipe raro), então um estouro só afeta esses quadros, e a parte
     * que sai é a ponta da arte, não o corpo. Vale para a caixa em si (a folga do chão pode ser espremida).
     */
    const val BOX_OVERFLOW_FOR_2X = 0.25f

    /** Folga reservada abaixo dos pés (fração de alturaPx) para a sombra de contato e o círculo da aura no chão. */
    const val GROUND_RESERVE_BODY = 0.20f

    /** Meia largura mínima (fração de alturaPx) reservada em torno dos pés, para o círculo da aura no chão. */
    const val SIDE_RESERVE_BODY = 0.35f

    /**
     * Encaixa o personagem na área [areaW] x [areaH] (px). Sem [box] (null): usa o quadro todo (cel x cel), escala = a
     * MAIOR inteira que cabe (mínimo 1; área menor que 1 quadro usa a fração que cabe), quadro centrado.
     *
     * Com [box] (região útil do personagem, px de arte): a escala é a maior inteira em que a CAIXA cabe na área
     * (simétrica em torno dos pés, para o espelho não sair do lugar; mínimo 1; abaixo disso, a fração que cabe), com a
     * folga do chão ([GROUND_RESERVE_BODY] abaixo dos pés, [SIDE_RESERVE_BODY] para os lados) para sombra e aura. Se só a
     * escala 1 cabe mas a 2 estoura menos de [BOX_OVERFLOW_FOR_2X], usa 2. Os pés ficam no centro horizontal e a caixa
     * centrada na vertical; a margem transparente do quadro pode sair da área (o desenho não corta). Em qualquer caso o
     * quadro fica alinhado ao pixel da tela e os pés (linha peY) em `top + peY * scale`.
     */
    fun fit(areaW: Float, areaH: Float, cel: Int, peY: Int, alturaPx: Int, box: SpriteBox? = null): SpriteGeometry {
        if (box == null) {
            val side = min(areaW, areaH)
            val scale = when {
                cel <= 0 || side <= 0f -> 1f
                side >= cel -> floor(side / cel).coerceAtLeast(1f)
                else -> side / cel
            }
            val size = cel * scale
            val left = ((areaW - size) / 2f).roundToInt().toFloat()
            val top = ((areaH - size) / 2f).roundToInt().toFloat()
            return SpriteGeometry(cel, peY, alturaPx, scale, max(0f, left), max(0f, top))
        }
        val cx = cel / 2f
        val halfW = max(max(cx - box.x0, box.x1 - cx), SIDE_RESERVE_BODY * alturaPx).coerceAtLeast(1f)
        val boxW = 2f * halfW
        val y0 = box.y0.toFloat()
        val y1 = max(box.y1.toFloat(), peY + GROUND_RESERVE_BODY * alturaPx)
        val boxH = max(1f, y1 - y0)
        val scale = if (cel <= 0 || areaW <= 0f || areaH <= 0f) {
            1f
        } else {
            val k = min(areaW / boxW, areaH / boxH)
            val kBox = min(areaW / (2f * max(cx - box.x0, box.x1 - cx).coerceAtLeast(1f)), areaH / max(1f, box.height.toFloat()))
            when {
                k >= 2f -> floor(k)
                kBox >= 2f / (1f + BOX_OVERFLOW_FOR_2X) -> 2f
                k >= 1f -> 1f
                else -> k
            }
        }
        val left = (areaW / 2f - cx * scale).roundToInt().toFloat()
        val top = (areaH / 2f - (y0 + y1) / 2f * scale).roundToInt().toFloat()
        return SpriteGeometry(cel, peY, alturaPx, scale, left, top)
    }

    /** Pose -> transformação em torno dos pés. [offsetCel] = subida em frações do lado do quadro (positivo sobe). */
    fun transform(g: SpriteGeometry, scaleX: Float, scaleY: Float, flipX: Boolean, offsetCel: Float): SpriteTransform =
        SpriteTransform(
            pivotX = g.feetX,
            pivotY = g.feetY,
            sx = if (flipX) -scaleX else scaleX,
            sy = scaleY,
            dy = -offsetCel * g.size,
        )

    /** Quantos quadros cabem numa fatia de textura (a tira é cortada em fatias de no máximo [MAX_TEXTURE_PX] px). */
    fun framesPerChunk(cel: Int, maxTexturePx: Int = MAX_TEXTURE_PX): Int = max(1, maxTexturePx / max(1, cel))

    /** Fatia que contém o quadro [frame] e a coluna do quadro dentro dela. */
    fun chunkOf(frame: Int, perChunk: Int): Pair<Int, Int> = (frame / perChunk) to (frame % perChunk)

    fun chunkCount(frames: Int, perChunk: Int): Int = (frames + perChunk - 1) / perChunk
}

/** Sombra de contato elíptica no chão: encolhe e clareia conforme o mascote sobe ([liftArtPx] em px de arte). */
class ShadowSpec(val radiusX: Float, val radiusY: Float, val alpha: Float) {
    companion object {
        /** Proporção entre a altura e a largura da elipse (achatada pela perspectiva). */
        const val ASPECT = 0.26f
        private const val BASE_ALPHA = 0.36f
        private const val BASE_RADIUS_BODY = 0.34f

        /** Quanto de elevação (em alturas de corpo) divide o raio pela metade. */
        private const val LIFT_FALLOFF = 2.4f

        fun of(g: SpriteGeometry, liftArtPx: Float, widthScale: Float = 1f): ShadowSpec {
            val liftBody = max(0f, liftArtPx) / max(1f, g.alturaPx.toFloat())
            val k = 1f / (1f + liftBody * LIFT_FALLOFF)
            val rx = BASE_RADIUS_BODY * g.bodyPx * k * widthScale
            return ShadowSpec(rx, rx * ASPECT, BASE_ALPHA * k * k)
        }
    }
}
