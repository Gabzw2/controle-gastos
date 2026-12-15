package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min

/** Pose 2D por cima do sprite: pop de entrada/saída, squash do toque, espelho do arrasto. Sem rotação. */
class MascotAnimatorTest {
    private val dt = 1f / 60f

    private fun run(a: MascotAnimator, seconds: Float, onFrame: (MascotPose) -> Unit = {}) {
        repeat((seconds / dt).toInt()) { onFrame(a.update(dt)) }
    }

    // ------------------------------------------------------------- easing

    @Test
    fun easingEndpoints() {
        val curves = listOf<(Float) -> Float>(
            Ease::inOutSine, Ease::outCubic, Ease::inCubic, Ease::inOutCubic,
            Ease::smoothstep, Ease::outBack, Ease::inBack,
        )
        curves.forEach { f ->
            assertEquals(0f, f(0f), 1e-5f)
            assertEquals(1f, f(1f), 1e-5f)
        }
    }

    @Test
    fun outBackOvershootsAboutTenPercentAndSettles() {
        var peak = 0f
        for (i in 0..100) peak = max(peak, Ease.outBack(i / 100f))
        assertTrue("pico=$peak", peak > 1.05f && peak < 1.15f)
        assertEquals(1f, Ease.outBack(1f), 1e-5f)
    }

    @Test
    fun inBackAnticipatesBeforeMoving() {
        assertTrue(Ease.inBack(0.2f) < 0f)
    }

    @Test
    fun dampedSpringStartsAtOneAndSettles() {
        assertEquals(1f, Ease.damped(0f, 7f, 2.2f), 1e-6f)
        assertTrue(abs(Ease.damped(0.8f, 7f, 2.2f)) < 0.01f)
    }

    @Test
    fun clampsInputOutsideRange() {
        assertEquals(0f, Ease.outCubic(-3f), 1e-6f)
        assertEquals(1f, Ease.inOutSine(5f), 1e-6f)
    }

    @Test
    fun moodMapping() {
        assertEquals(MascotMood.ATTENTION, MascotMood.of(100, 0, 2))
        assertEquals(MascotMood.HAPPY, MascotMood.of(1000, 500, 0))
        assertEquals(MascotMood.CALMO, MascotMood.of(500, 1000, 0))
        assertEquals(MascotMood.NEUTRAL, MascotMood.of(0, 0, 0))
    }

    @Test
    fun humorDoTreinador() {
        assertEquals(MascotMood.ATTENTION, MascotMood.doTreinador("RECOMECANDO", 1))
        assertEquals(MascotMood.HAPPY, MascotMood.doTreinador("FLORESCENDO", 0))
        assertEquals(MascotMood.HAPPY, MascotMood.doTreinador("EQUILIBRADO", 0))
        assertEquals(MascotMood.NEUTRAL, MascotMood.doTreinador("CUIDANDO", 0))
        assertEquals(MascotMood.CALMO, MascotMood.doTreinador("RECOMECANDO", 0))
        // nenhum caminho de finanças devolve SAD
        for (f in listOf("FLORESCENDO", "EQUILIBRADO", "CUIDANDO", "RECOMECANDO", "")) for (p in 0..2) {
            assertTrue(MascotMood.doTreinador(f, p) != MascotMood.SAD)
        }
        for (g in listOf(0L, 500L, 1000L)) for (d in listOf(0L, 500L, 2000L)) {
            assertTrue(MascotMood.of(g, d, 0) != MascotMood.SAD)
        }
    }

    // -------------------------------------------------------------- repouso

    @Test
    fun poseHasNoRotationOrDepthFields() {
        // o player é 2D: a pose só tem offsetY, scaleX/scaleY, flipX, alpha e glow
        val names = MascotPose::class.java.declaredFields.map { it.name }.toSet()
        for (banned in listOf("yawDeg", "pitchDeg", "rollDeg", "scaleZ", "eyeScaleY", "rotation")) {
            assertFalse("campo $banned não pode existir", banned in names)
        }
        assertTrue(names.containsAll(listOf("offsetY", "scaleX", "scaleY", "flipX", "alpha", "glow")))
    }

    @Test
    fun restingPoseIsExactlyTheSpriteAtIntegerScale() {
        val a = MascotAnimator()
        run(a, 1.0f) // entrada
        run(a, 20f) { p ->
            assertEquals(1f, p.scaleX, 0f)
            assertEquals(1f, p.scaleY, 0f)
            assertEquals(0f, p.offsetY, 0f)
            assertEquals(1f, p.alpha, 0f)
            assertEquals(0f, p.glow, 0f)
            assertFalse(p.flipX)
        }
        assertTrue(a.isSettled)
    }

    // ---------------------------------------------------- entrada e saída 2D

    @Test
    fun enterPopStartsSmallFadesInOvershootsThenSettlesAtOne() {
        val a = MascotAnimator()
        val first = a.update(dt)
        assertTrue(first.scaleY < 0.5f)
        assertTrue("alpha=${first.alpha}", first.alpha < 0.3f)
        assertTrue(first.glow > 0.3f)
        var peak = 0f
        run(a, 0.6f) { p -> peak = max(peak, p.scaleY) }
        assertTrue("pico=$peak", peak > 1.05f)
        run(a, 0.5f)
        val p = a.update(dt)
        assertEquals(1f, p.scaleY, 1e-4f)
        assertEquals(1f, p.alpha, 1e-4f)
        assertEquals(0f, p.glow, 1e-4f)
    }

    @Test
    fun enterIsUniformScaleSoPixelsKeepTheirShape() {
        val a = MascotAnimator()
        run(a, MascotAnimator.ENTER_DURATION) { p -> assertEquals(p.scaleX, p.scaleY, 1e-5f) }
    }

    @Test
    fun exitShrinksFadesAndFinishes() {
        val a = MascotAnimator()
        run(a, 1f)
        a.startExit()
        var minScale = 10f
        var lastAlpha = 1f
        var finishedAt = -1f
        var t = 0f
        repeat(40) {
            val p = a.update(dt)
            t += dt
            minScale = min(minScale, p.scaleY)
            lastAlpha = p.alpha
            if (finishedAt < 0f && a.isExitFinished) finishedAt = t
        }
        assertTrue(a.isExiting)
        assertTrue("minScale=$minScale", minScale < 0.05f)
        assertTrue("alpha=$lastAlpha", lastAlpha < 0.01f)
        assertTrue("terminou em $finishedAt", finishedAt in MascotAnimator.EXIT_DURATION..MascotAnimator.EXIT_DURATION + 0.1f)
    }

    @Test
    fun reducedMotionHasNoPopOnlyShortFades() {
        val a = MascotAnimator().apply { reducedMotion = true }
        val first = a.update(dt)
        assertEquals(1f, first.scaleX, 0f)
        assertEquals(1f, first.scaleY, 0f)
        assertEquals(0f, first.glow, 0f)
        a.tap()
        run(a, 1f) { p ->
            assertEquals(1f, p.scaleX, 0f)
            assertEquals(1f, p.scaleY, 0f)
        }
        assertEquals(0, a.tapCount)
        a.startExit()
        run(a, 0.2f) { p -> assertEquals(1f, p.scaleY, 0f) }
        assertTrue(a.isExitFinished)
        assertEquals(0f, a.update(dt).alpha, 1e-4f)
    }

    // ------------------------------------------------------------- toque

    @Test
    fun tapSquashesAndStretchesPreservingAreaAndSettles() {
        val a = MascotAnimator()
        run(a, 1f)
        a.tap()
        var lo = 10f
        var hi = 0f
        run(a, 0.3f) { p ->
            lo = min(lo, p.scaleY); hi = max(hi, p.scaleY)
            assertEquals(1f, p.scaleX * p.scaleY, 1e-4f) // área preservada
            assertEquals(0f, p.offsetY, 0f) // sem pulo: o pulo vem do clipe "feliz"
        }
        assertEquals(1, a.tapCount)
        assertTrue("lo=$lo", lo < 0.95f)
        assertTrue("hi=$hi", hi > 1.01f)
        run(a, 0.5f)
        val p = a.update(dt)
        assertEquals(1f, p.scaleX, 1e-6f)
        assertEquals(1f, p.scaleY, 1e-6f)
    }

    @Test
    fun tapIsIgnoredWhileExiting() {
        val a = MascotAnimator()
        run(a, 1f)
        a.startExit()
        a.update(dt)
        a.tap()
        a.update(dt)
        assertEquals(0, a.tapCount)
    }

    // ------------------------------------------------------------ arrasto

    @Test
    fun dragPastThresholdFlipsToThatSideWithoutAnyRotation() {
        val a = MascotAnimator().apply { flipThreshold = 30f }
        run(a, 1f)
        a.dragBegin()
        assertTrue(a.isDragging)
        a.dragMove(-20f)
        assertFalse("ainda abaixo do limite", a.update(dt).flipX)
        a.dragMove(-20f) // total -40: passou
        val p = a.update(dt)
        assertTrue(p.flipX)
        assertTrue(a.isFlipped)
        // espelho instantâneo, nada de scaleX animando por zero (seria um giro 2D falso)
        assertEquals(1f, p.scaleX, 1e-6f)
        assertEquals(1f, p.scaleY, 1e-6f)
    }

    @Test
    fun dragRightFacesRightAgain() {
        val a = MascotAnimator().apply { flipThreshold = 30f }
        run(a, 1f)
        a.dragBegin(); a.dragMove(-40f)
        assertTrue(a.update(dt).flipX)
        a.dragMove(40f)
        assertFalse(a.update(dt).flipX)
    }

    @Test
    fun smallDragsAddUpButJitterDoesNotFlip() {
        val a = MascotAnimator().apply { flipThreshold = 30f }
        run(a, 1f)
        a.dragBegin()
        repeat(20) { a.dragMove(if (it % 2 == 0) 3f else -3f) }
        assertFalse(a.update(dt).flipX)
    }

    @Test
    fun releasedMascotLooksBackToTheRightAfterAWhile() {
        val a = MascotAnimator().apply { flipThreshold = 30f }
        run(a, 1f)
        a.dragBegin(); a.dragMove(-40f); a.dragEnd()
        run(a, MascotAnimator.FACE_RETURN_SEC - 0.3f) { assertTrue(it.flipX) }
        run(a, 0.6f)
        assertFalse(a.update(dt).flipX)
    }

    @Test
    fun dragMoveWithoutBeginIsIgnored() {
        val a = MascotAnimator().apply { flipThreshold = 10f }
        a.dragMove(-100f)
        assertFalse(a.update(dt).flipX)
    }

    @Test
    fun poseIsNeverNaNAndAlphaStaysInRange() {
        val a = MascotAnimator()
        a.tap()
        run(a, 3f) { p ->
            assertTrue(!p.scaleX.isNaN() && !p.scaleY.isNaN() && !p.offsetY.isNaN())
            assertTrue(p.alpha in 0f..1f)
            assertTrue(p.glow in 0f..1f)
        }
    }
}
