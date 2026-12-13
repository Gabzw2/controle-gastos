package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.abs

/** Escala inteira, ancoragem dos pés em peY, espelho, sombra, fatias de textura. Nenhuma rotação. */
class SpriteLayoutTest {
    private val cel = 192
    private val peY = 172
    private val altura = 118

    private fun fit(w: Float, h: Float) = SpriteLayout.fit(w, h, cel, peY, altura)

    // ----------------------------------------------------- escala inteira

    @Test
    fun scaleIsTheLargestIntegerThatFits() {
        assertEquals(1f, fit(192f, 192f).scale, 0f)
        assertEquals(1f, fit(383f, 900f).scale, 0f)
        assertEquals(2f, fit(384f, 900f).scale, 0f)
        assertEquals(3f, fit(700f, 600f).scale, 0f) // limitado pelo menor lado: 600/192 = 3,125
        assertEquals(4f, fit(2000f, 800f).scale, 0f)
        assertEquals(5f, fit(1000f, 1000f).scale, 0f)
    }

    @Test
    fun typicalAreasOnRealPhones() {
        // sem caixa (quadro todo): 120 dp a 2,625 px/dp e 260 dp x 360 dp a 3x
        assertEquals(1f, fit(315f, 315f).scale, 0f)
        assertEquals(4f, fit(1080f, 780f).scale, 0f)
    }

    // ------------------------------------------------------- caixa (região útil)

    private fun fitBox(w: Float, h: Float, box: SpriteBox) = SpriteLayout.fit(w, h, cel, peY, altura, box)

    @Test
    fun boxFitsTheCardAtLeastAt2xAnd3xWhenItFits() {
        val box = SpriteBox(48, 40, 144, 172) // 96 x 132 px de arte, simétrica em torno dos pés (96)
        assertEquals(2f, fitBox(315f, 315f, box).scale, 0f) // 120 dp a 2,625x (antes: 1x)
        assertEquals(2f, fitBox(360f, 360f, box).scale, 0f) // 120 dp a 3x
        val small = SpriteBox(56, 100, 136, 172) // 80 x 72: cabe 3x em 315 px, com a folga do chão
        assertEquals(3f, fitBox(315f, 315f, small).scale, 0f)
    }

    @Test
    fun boxScaleIsIntegerAndTheBoxFitsInsideTheArea() {
        val box = SpriteBox(30, 30, 160, 172)
        for (side in 200..1500 step 13) {
            val g = fitBox(side.toFloat(), side.toFloat(), box)
            if (g.scale >= 3f) {
                assertTrue(g.isIntegerScale)
                val half = 96f - 30f
                assertTrue(2 * half * g.scale <= side + 1e-3f)
                assertTrue((172 + 0.2f * altura - 30) * g.scale <= side + 1e-3f)
            }
        }
    }

    @Test
    fun boxLayoutKeepsFeetCenteredAndOnPeYAndTheFrameMayOverflow() {
        val g = fitBox(315f, 315f, SpriteBox(48, 40, 144, 172))
        assertEquals(157.5f, g.feetX, 1f)
        assertEquals(g.top + peY * g.scale, g.feetY, 1e-3f)
        assertTrue(g.size > 315f) // a margem transparente do quadro sai da área
        assertTrue(g.left < 0f)
        assertTrue(g.feetY + 0.2f * altura * g.scale <= 315f + 1f) // folga do chão cabe
    }

    @Test
    fun slightOverflowStillGives2xButBigOverflowDoesNot() {
        // caixa de 182 de largura (asas): 2x pede 364 px; em 315 estoura 15% (tolerado); em 250 estoura 46% (não)
        assertEquals(2f, fitBox(315f, 315f, SpriteBox(5, 17, 183, 172)).scale, 0f)
        assertEquals(1f, fitBox(250f, 250f, SpriteBox(5, 17, 183, 172)).scale, 0f)
    }

    @Test
    fun missingBoxFallsBackToTheWholeFrameWidth() {
        val meta = SpriteMeta.parse("""{"cel":192,"peY":172,"alturaPx":100,"clipes":{"idle":{"quadros":2,"dur":1}}}""")!!
        assertEquals(null, meta.caixa)
        val b = meta.fallbackBox()
        assertEquals(192, b.width)
        assertEquals(135 + 2, b.height) // alturaPx * 1,35 + folga sob os pés
    }

    @Test
    fun degenerateAreaWithBoxDoesNotCrash() {
        assertEquals(1f, fitBox(0f, 0f, SpriteBox(48, 40, 144, 172)).scale, 0f)
    }

    @Test
    fun integerScaleStaysIntegerForEveryAreaThatHoldsAFrame() {
        for (side in 192..1500 step 7) {
            val g = fit(side.toFloat(), (side + 40).toFloat())
            assertTrue("side=$side scale=${g.scale}", g.isIntegerScale)
            assertTrue(g.size <= side + 1e-3f)
            // a próxima escala inteira NÃO caberia
            assertTrue(cel * (g.scale + 1f) > side)
        }
    }

    @Test
    fun areaSmallerThanOneFrameShrinksProportionallyInsteadOfClipping() {
        val g = fit(144f, 400f)
        assertEquals(0.75f, g.scale, 1e-6f)
        assertTrue(g.size <= 144f + 1e-3f)
        assertFalse(g.isIntegerScale)
    }

    @Test
    fun degenerateAreasDoNotCrash() {
        assertEquals(1f, fit(0f, 0f).scale, 0f)
        assertEquals(1f, fit(-5f, 100f).scale, 0f)
    }

    // ------------------------------------------------------- ancoragem

    @Test
    fun frameIsCenteredAndPixelAligned() {
        val g = fit(1000f, 700f) // escala 3 => quadro de 576
        assertEquals(3f, g.scale, 0f)
        assertEquals(212f, g.left, 0f)
        assertEquals(62f, g.top, 0f)
        assertEquals(g.left, kotlin.math.floor(g.left), 0f)
        assertEquals(g.top, kotlin.math.floor(g.top), 0f)
    }

    @Test
    fun feetSitOnTheGroundLineAtPeY() {
        for ((w, h) in listOf(315f to 315f, 1080f to 780f, 500f to 900f, 192f to 192f)) {
            val g = fit(w, h)
            assertEquals(g.top + peY * g.scale, g.feetY, 1e-4f)
            assertEquals(g.left + g.size / 2f, g.feetX, 1e-4f)
            // os pés ficam dentro da área, com a margem inferior do quadro (cel - peY) abaixo deles
            assertTrue(g.feetY <= h)
            assertEquals(g.top + g.size - (cel - peY) * g.scale, g.feetY, 1e-3f)
        }
    }

    @Test
    fun bodyHeightScalesWithTheIntegerScale() {
        val g = fit(1000f, 780f)
        assertEquals(altura * g.scale, g.bodyPx, 1e-4f)
    }

    @Test
    fun artPointOnTheFeetLineMapsToTheFeetOnScreen() {
        val g = fit(1080f, 780f)
        val t = SpriteLayout.transform(g, 1f, 1f, false, 0f)
        val (x, y) = t.mapArt(g, 96f, peY.toFloat())
        assertEquals(g.feetX, x, 1e-3f)
        assertEquals(g.feetY, y, 1e-3f)
    }

    // ------------------------------------------------------------ pose

    @Test
    fun identityPoseLeavesPixelsExactlyWhereTheyAre() {
        val g = fit(1080f, 780f)
        val t = SpriteLayout.transform(g, 1f, 1f, false, 0f)
        for ((ax, ay) in listOf(0f to 0f, 191f to 191f, 40f to 100f)) {
            val (x, y) = t.mapArt(g, ax, ay)
            assertEquals(g.left + ax * g.scale, x, 1e-4f)
            assertEquals(g.top + ay * g.scale, y, 1e-4f)
        }
    }

    @Test
    fun flipMirrorsAroundTheFeetAndKeepsTheFeetLine() {
        val g = fit(1080f, 780f)
        val t = SpriteLayout.transform(g, 1f, 1f, true, 0f)
        assertEquals(-1f, t.sx, 0f)
        val (x, y) = t.mapArt(g, 96f + 30f, peY.toFloat())
        assertEquals(g.feetX - 30f * g.scale, x, 1e-3f) // 30 px à direita do centro vão para 30 px à esquerda
        assertEquals(g.feetY, y, 1e-3f)
        // espelhar duas vezes volta ao mesmo ponto
        val twice = t.mapX(t.mapX(g.left + 10f * g.scale))
        assertEquals(g.left + 10f * g.scale, twice, 1e-3f)
        // o quadro espelhado ocupa exatamente o mesmo retângulo
        assertEquals(g.left, t.mapX(g.left + g.size), 1e-3f)
        assertEquals(g.left + g.size, t.mapX(g.left), 1e-3f)
    }

    @Test
    fun squashAndStretchPivotOnTheFeetSoTheyNeverLeaveTheGround() {
        val g = fit(1080f, 780f)
        val t = SpriteLayout.transform(g, 1.1f, 0.85f, false, 0f)
        assertEquals(g.feetY, t.mapY(g.feetY), 1e-4f)
        assertEquals(g.feetX, t.mapX(g.feetX), 1e-4f)
        // a cabeça desce quando achata
        val headY = g.top + 40f * g.scale
        assertTrue(t.mapY(headY) > headY)
    }

    @Test
    fun offsetLiftsTheBodyByAFractionOfTheFrame() {
        val g = fit(1080f, 780f)
        val t = SpriteLayout.transform(g, 1f, 1f, false, 0.05f)
        assertEquals(g.feetY - 0.05f * g.size, t.mapY(g.feetY), 1e-3f)
    }

    @Test
    fun transformIsOnlyScaleAndTranslationNeverRotation() {
        val g = fit(1080f, 780f)
        val t = SpriteLayout.transform(g, 1.2f, 0.9f, true, 0.02f)
        assertFalse(t.hasRotation)
        // um segmento horizontal continua horizontal e um vertical continua vertical (sem cisalhamento/rotação)
        val (x1, y1) = t.mapArt(g, 10f, 50f)
        val (x2, y2) = t.mapArt(g, 90f, 50f)
        assertEquals(y1, y2, 1e-4f)
        val (x3, y3) = t.mapArt(g, 10f, 120f)
        assertEquals(x1, x3, 1e-4f)
        assertTrue(abs(x2 - x1) > 0f && abs(y3 - y1) > 0f)
    }

    // ----------------------------------------------------------- sombra

    @Test
    fun shadowShrinksAndFadesAsTheMascotRises() {
        val g = fit(1080f, 780f)
        val ground = ShadowSpec.of(g, 0f)
        val air = ShadowSpec.of(g, 40f)
        assertTrue(air.radiusX < ground.radiusX * 0.8f)
        assertTrue(air.alpha < ground.alpha * 0.6f)
        assertEquals(ShadowSpec.ASPECT, ground.radiusY / ground.radiusX, 1e-5f)
        assertTrue(ground.radiusX > 0.2f * g.bodyPx && ground.radiusX < 0.6f * g.bodyPx)
    }

    @Test
    fun shadowFollowsSquashWidthAndIgnoresNegativeLift() {
        val g = fit(1080f, 780f)
        assertTrue(ShadowSpec.of(g, 0f, 1.2f).radiusX > ShadowSpec.of(g, 0f, 1f).radiusX)
        assertEquals(ShadowSpec.of(g, 0f).radiusX, ShadowSpec.of(g, -10f).radiusX, 0f)
    }

    // ---------------------------------------------------- fatias da textura

    @Test
    fun stripsAreSplitSoNoTextureExceeds4096px() {
        val per = SpriteLayout.framesPerChunk(cel)
        assertEquals(21, per)
        assertTrue(per * cel <= SpriteLayout.MAX_TEXTURE_PX)
        assertEquals(1, SpriteLayout.chunkCount(10, per))
        assertEquals(1, SpriteLayout.chunkCount(21, per))
        assertEquals(2, SpriteLayout.chunkCount(22, per))
        assertEquals(2, SpriteLayout.chunkCount(40, per)) // o clipe "dormir"
    }

    @Test
    fun chunkLookupCoversEveryFrameOnce() {
        val per = SpriteLayout.framesPerChunk(cel)
        val seen = HashSet<Pair<Int, Int>>()
        for (f in 0 until 40) {
            val (chunk, col) = SpriteLayout.chunkOf(f, per)
            assertTrue(col in 0 until per)
            assertTrue(seen.add(chunk to col))
            assertEquals(f, chunk * per + col)
        }
    }
}
