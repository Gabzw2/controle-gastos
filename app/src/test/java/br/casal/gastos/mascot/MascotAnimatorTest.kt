package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min
import kotlin.random.Random

class MascotAnimatorTest {
    private val dt = 1f / 60f

    private fun animator(seed: Int = 7) = MascotAnimator(Random(seed))

    /** Roda [seconds] de simulação chamando [onFrame] com a pose de cada quadro. */
    private fun run(a: MascotAnimator, seconds: Float, onFrame: (MascotPose) -> Unit = {}) {
        val n = (seconds / dt).toInt()
        repeat(n) { onFrame(a.update(dt)) }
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
    fun smoothCurvesAreMonotonicAndNotLinear() {
        listOf<(Float) -> Float>(Ease::inOutSine, Ease::outCubic, Ease::inCubic, Ease::inOutCubic, Ease::smoothstep)
            .forEach { f ->
                var prev = -1f
                for (i in 0..100) {
                    val v = f(i / 100f)
                    assertTrue(v >= prev - 1e-6f)
                    prev = v
                }
                // nenhuma é linear: o meio não pode ser exatamente 0.5 em todas as amostras de 1/4
                assertTrue(abs(f(0.25f) - 0.25f) > 0.01f)
            }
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

    // ----------------------------------------------------- humor / palco

    @Test
    fun moodMapping() {
        assertEquals(MascotMood.ATTENTION, MascotMood.of(100, 0, 2))
        assertEquals(MascotMood.HAPPY, MascotMood.of(1000, 500, 0))
        assertEquals(MascotMood.SAD, MascotMood.of(500, 1000, 0))
        assertEquals(MascotMood.NEUTRAL, MascotMood.of(0, 0, 0))
    }

    @Test
    fun groundIsInLowerPartOfFrame() {
        val g = MascotStage.groundScreenFraction()
        assertTrue("g=$g", g > 0.65f && g < 0.95f)
    }

    // -------------------------------------------------------------- idle

    @Test
    fun idleKeepsVolumeAndNeverMovesLinearlyOrNaN() {
        val a = animator()
        run(a, 0.7f) // entrada
        run(a, 30f) { p ->
            val vol = p.scaleX * p.scaleY * p.scaleZ
            assertEquals(1f, vol, 0.002f)
            assertTrue(p.offsetY >= 0f)
            assertTrue(!p.yawDeg.isNaN() && !p.scaleY.isNaN())
        }
    }

    @Test
    fun idleBreathingChangesScaleYSubtly() {
        val a = animator()
        run(a, 0.7f)
        var lo = 10f
        var hi = 0f
        run(a, 8f) { p -> lo = min(lo, p.scaleY); hi = max(hi, p.scaleY) }
        assertTrue(hi - lo > 0.02f)
        assertTrue(hi < 1.4f && lo > 0.7f)
    }

    @Test
    fun enterPopStartsSmallOvershootsThenSettlesAtOne() {
        val a = animator()
        val first = a.update(dt)
        assertTrue(first.scaleY < 0.5f)
        var peak = 0f
        run(a, 0.6f) { p -> peak = max(peak, p.scaleY) }
        assertTrue("pico=$peak", peak > 1.05f)
        run(a, 1f)
        val p = a.update(dt)
        assertEquals(1f, p.scaleY, 0.05f)
    }

    @Test
    fun happyHopsMoreOftenThanSad() {
        val happy = animator(1).also { it.mood = MascotMood.HAPPY }
        val sad = animator(1).also { it.mood = MascotMood.SAD }
        run(happy, 120f)
        run(sad, 120f)
        assertTrue("happy=${happy.hopCount} sad=${sad.hopCount}", happy.hopCount >= 12)
        assertTrue("happy=${happy.hopCount} sad=${sad.hopCount}", happy.hopCount > sad.hopCount * 2)
    }

    @Test
    fun neutralHopsRoughlyEvery4to8SecondsPlusJumpTime() {
        val a = animator(3)
        run(a, 120f)
        assertTrue("hops=${a.hopCount}", a.hopCount in 8..30)
    }

    @Test
    fun sadLeansForward() {
        val a = animator()
        a.mood = MascotMood.SAD
        run(a, 6f)
        var sum = 0f
        var n = 0
        run(a, 6f) { p -> sum += p.pitchDeg; n++ }
        assertTrue("pitch=${sum / n}", sum / n > 4f)
    }

    @Test
    fun attentionLooksSideways() {
        val att = animator(5).also { it.mood = MascotMood.ATTENTION }
        val neutral = animator(5)
        var maxAtt = 0f
        var maxNeu = 0f
        run(att, 0.7f) // ignora o pop de entrada (que também gira)
        run(neutral, 0.7f)
        run(att, 60f) { p -> maxAtt = max(maxAtt, abs(p.yawDeg)) }
        run(neutral, 60f) { p -> maxNeu = max(maxNeu, abs(p.yawDeg)) }
        assertTrue("att=$maxAtt", maxAtt > 15f)
        assertTrue("neutral=$maxNeu", maxNeu < 10f)
    }

    // ------------------------------------------------------------ piscar

    @Test
    fun blinkReachesTenPercentAndReturnsToOpen() {
        val a = animator()
        var lo = 1f
        var closedFrames = 0
        var total = 0
        run(a, 40f) { p ->
            lo = min(lo, p.eyeScaleY)
            if (p.eyeScaleY < 0.99f) closedFrames++
            total++
        }
        assertTrue("lo=$lo", lo <= 0.2f && lo >= 0.0999f)
        assertTrue("fechado=$closedFrames/$total", closedFrames in 1 until total / 4)
        assertEquals(1f, run1(a, 6f), 0.2f) // sempre volta a abrir (amostra qualquer fora da piscada)
    }

    private fun run1(a: MascotAnimator, seconds: Float): Float {
        var best = 0f
        run(a, seconds) { p -> best = max(best, p.eyeScaleY) }
        return best
    }

    // ------------------------------------------------------ pulo no toque

    @Test
    fun tapRunsAnticipateAirLandIdleWithSpinAndSquash() {
        val a = animator()
        run(a, 0.7f)
        assertEquals(MascotPhase.IDLE, a.phase)
        a.tap()
        val seen = mutableListOf<MascotPhase>()
        var peak = 0f
        var maxYaw = 0f
        var minSy = 10f
        var maxSy = 0f
        run(a, 2.5f) { p ->
            if (seen.lastOrNull() != a.phase) seen += a.phase
            peak = max(peak, p.offsetY)
            maxYaw = max(maxYaw, p.yawDeg)
            minSy = min(minSy, p.scaleY)
            maxSy = max(maxSy, p.scaleY)
        }
        assertEquals(
            listOf(MascotPhase.ANTICIPATE, MascotPhase.AIR, MascotPhase.LAND, MascotPhase.IDLE),
            seen.take(4),
        )
        assertEquals(1, a.tapJumpCount)
        assertEquals(0.30f, peak, 0.02f)
        assertTrue("giro=$maxYaw", maxYaw > 380f) // ease-out-back passa de 360 antes de assentar
        assertTrue("achata=$minSy", minSy < 0.9f)
        assertTrue("estica=$maxSy", maxSy > 1.05f)
    }

    @Test
    fun tapInMidAirIsIgnored() {
        val a = animator()
        run(a, 0.7f)
        a.tap()
        run(a, 0.4f)
        a.tap()
        run(a, 3f)
        assertEquals(1, a.tapJumpCount)
    }

    @Test
    fun tapIsIgnoredWhenReducedMotion() {
        val a = animator()
        a.reducedMotion = true
        a.tap()
        run(a, 3f) { p -> assertEquals(0f, p.offsetY, 0f) }
        assertEquals(0, a.tapJumpCount)
    }

    // ------------------------------------------------------- arrasto

    @Test
    fun dragRotatesThenReturnsToFront() {
        val a = animator()
        run(a, 0.7f)
        a.dragBegin()
        var yaw = 0f
        repeat(20) { a.dragMove(4f); yaw = a.update(dt).yawDeg }
        assertTrue("yaw=$yaw", yaw > 60f)
        a.dragEnd()
        var minAbs = 1000f
        run(a, 4f) { p -> minAbs = min(minAbs, abs(p.yawDeg)) }
        val end = a.update(dt).yawDeg
        assertTrue("end=$end", abs(end) < 8f) // só o balanço do idle
        assertTrue(!a.isDragging)
    }

    @Test
    fun dragReleaseKeepsInertiaBeforeComingBack() {
        val a = animator()
        run(a, 0.7f)
        a.dragBegin()
        var atRelease = 0f
        repeat(15) { a.dragMove(8f); atRelease = a.update(dt).yawDeg }
        a.dragEnd()
        var peak = 0f
        run(a, 1f) { p -> peak = max(peak, p.yawDeg) }
        assertTrue("peak=$peak release=$atRelease", peak > atRelease)
    }

    @Test
    fun dragReleaseSnapsBackWhenReducedMotion() {
        val a = animator()
        a.reducedMotion = true
        a.dragBegin()
        a.dragMove(90f)
        a.update(dt)
        a.dragEnd()
        assertEquals(0f, a.update(dt).yawDeg, 1e-4f)
    }

    // ------------------------------------------------- saída / reduzido

    @Test
    fun exitShrinksAlmostToZero() {
        val a = animator()
        run(a, 0.7f)
        a.startExit()
        run(a, 0.5f)
        assertTrue(a.update(dt).scaleY < 0.01f)
        assertTrue(a.isExiting)
    }

    @Test
    fun reducedMotionOnlyMinimalBreathing() {
        val a = animator()
        a.reducedMotion = true
        var lo = 10f
        var hi = 0f
        var minEye = 1f
        run(a, 60f) { p ->
            assertEquals(0f, p.offsetY, 0f)
            assertEquals(0f, p.yawDeg, 0f)
            lo = min(lo, p.scaleY); hi = max(hi, p.scaleY)
            minEye = min(minEye, p.eyeScaleY)
        }
        assertEquals(0, a.hopCount)
        assertEquals(1f, minEye, 0f)
        assertTrue(hi - lo < 0.02f)
    }

    @Test
    fun hugeFrameDeltaIsClamped() {
        val a = animator()
        a.update(dt)
        val p = a.update(5f) // app voltou do background: não pode "pular" no tempo
        assertTrue(p.scaleY < 1.3f)
    }

    // ------------------------------------------------------------- modo esqueleto (clipes glTF)

    @Test
    fun skeletalModeLeavesBodyMotionToClipsButKeepsBlinkAndTap() {
        val a = animator()
        a.skeletal = true
        var minEye = 1f
        var maxOffset = 0f
        var maxPitch = 0f
        a.tap()
        run(a, 20f) { p ->
            minEye = min(minEye, p.eyeScaleY)
            maxOffset = max(maxOffset, p.offsetY)
            maxPitch = max(maxPitch, abs(p.pitchDeg))
            if (a.tapJumpCount == 0) assertTrue(p.scaleY <= 1.3f)
        }
        assertTrue("piscou: $minEye", minEye < 0.3f)
        assertEquals(0f, maxOffset, 0f)
        assertEquals(0f, maxPitch, 0f)
        assertEquals(0, a.tapJumpCount) // o pulo do toque vem do clipe "feliz", não do procedural
        assertEquals(0, a.hopCount)
    }

    @Test
    fun skeletalModeStillPopsInAndShrinksOnExit() {
        val a = animator()
        a.skeletal = true
        val first = a.update(dt)
        assertTrue(first.scaleX < 0.2f)
        run(a, 1f)
        val settled = a.update(dt)
        assertEquals(1f, settled.scaleX, 0.02f)
        a.startExit()
        run(a, MascotAnimator.EXIT_DURATION + 0.1f)
        assertTrue(a.update(dt).scaleX < 0.05f)
    }
}
