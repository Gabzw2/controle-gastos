package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class PuppetStatesTest {
    private val meta = PuppetMeta.parse("""{"tam":320,"peY":300,"caixa":[10,30,310,300],"olhos":[205,87,233,109],"cabecaY":114}""")!!
    private val input = PuppetInput()

    @Test fun thirteenStatesWithDurations() {
        val clips = PuppetStates.playerClips()
        assertEquals(13, clips.size)
        assertEquals(MascotClipNames.ALL.toSet(), clips.keys)
        assertTrue(clips.values.all { it.durationSec > 0.5f })
    }

    @Test fun allPosesAreFiniteAndBounded() {
        val p = PuppetPose()
        for (n in MascotClipNames.ALL) {
            var t = 0f
            while (t <= PuppetStates.duration(n)) {
                PuppetStates.sample(n, t, input, p)
                for (v in listOf(p.lift, p.stretch, p.lean, p.sway, p.headDx, p.headDy, p.headLean, p.headStretch, p.belly, p.wing, p.eyeClosed, p.eyeWide, p.eyeGlow)) assertTrue("$n $t", v.isFinite())
                assertTrue("$n lift", p.lift in -0.1f..70f)
                assertTrue("$n stretch", p.stretch in -0.3f..0.3f)
                assertTrue("$n eye", p.eyeClosed in 0f..1f && p.eyeWide in 0f..1f)
                t += 0.02f
            }
        }
    }

    @Test fun oneShotsEndNearNeutral() {
        val p = PuppetPose()
        for (n in listOf("feliz", "comemorar", "acenar", "surpreso", "timido", "atencao")) {
            PuppetStates.sample(n, PuppetStates.duration(n), input, p)
            assertTrue("$n lift ${p.lift}", p.lift < 0.5f)
            assertTrue("$n stretch ${p.stretch}", kotlin.math.abs(p.stretch) < 0.04f)
            assertTrue("$n close ${p.eyeClosed}", p.eyeClosed < 0.1f)
        }
    }

    @Test fun happyJumpsAndSquashesOnLanding() {
        val p = PuppetPose()
        PuppetStates.sample("feliz", 0.5f, input, p); assertTrue(p.lift > 30f)
        PuppetStates.sample("feliz", 0.84f, input, p); assertTrue(p.stretch < -0.08f)
    }

    @Test fun sleepHasEyesClosedAndSadDroops() {
        val p = PuppetPose()
        PuppetStates.sample("dormir", 1f, input, p); assertEquals(1f, p.eyeClosed, 0f)
        PuppetStates.sample("triste", 1f, input, p); assertTrue(p.headDy > 4f && p.stretch < -0.03f)
    }

    @Test fun talkFollowsOpening() {
        val a = PuppetPose(); val b = PuppetPose()
        input.talk = 1f; PuppetStates.sample("falar", 0.3f, input, a)
        input.talk = 0f; PuppetStates.sample("falar", 0.3f, input, b)
        input.talk = -1f
        assertTrue(a.headStretch > b.headStretch)
    }

    @Test fun blendTakesAboutTwoTenths() {
        val an = PuppetAnimator(meta)
        repeat(30) { an.update(1f / 60f, "idle", it / 60f) }
        val before = an.pose.sway
        an.update(1f / 60f, "bravo", 0f)
        assertEquals("bravo", an.state)
        // logo após a troca ainda está perto da pose anterior
        assertTrue(kotlin.math.abs(an.pose.belly) < 0.03f)
        repeat(20) { an.update(1f / 60f, "bravo", (it + 1) / 60f) }
        assertTrue(an.pose.belly > 0.03f)
        assertTrue(before.isFinite())
    }

    @Test fun headLagsAndOvershoots() {
        val an = PuppetAnimator(meta)
        var minDy = 0f; var maxDy = 0f
        for (i in 0 until 120) {
            an.update(1f / 60f, "feliz", i / 60f)
            minDy = minOf(minDy, an.pose.headDy); maxDy = maxOf(maxDy, an.pose.headDy)
        }
        assertTrue("sobe e desce com atraso", maxDy > 1.5f && minDy < -1f)
    }

    @Test fun reducedMotionIsStill() {
        val an = PuppetAnimator(meta).also { it.reducedMotion = true }
        an.update(0.016f, "comemorar", 0.5f)
        val s = an.pose.stretch; val l = an.pose.lift
        repeat(50) { an.update(0.016f, "comemorar", 0.5f + it * 0.016f) }
        assertEquals(s, an.pose.stretch, 0f); assertEquals(l, an.pose.lift, 0f)
        assertEquals("idle", an.state); assertEquals(0f, an.pose.eyeClosed, 0f)
    }

    @Test fun blinkIsDeterministicAndShort() {
        var closedTime = 0f
        for (i in 0 until 4000) {
            val c = i / 100f
            val b = PuppetAnimator.blink(c)
            assertEquals(b, PuppetAnimator.blink(c), 0f)
            assertTrue(b in 0f..1f)
            if (b > 0.5f) closedTime += 0.01f
        }
        assertTrue(closedTime in 1f..8f)
    }
}
