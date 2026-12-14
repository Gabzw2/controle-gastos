package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class PuppetStatesTest {
    private val meta = PuppetMeta.parse("""{"tam":320,"peY":300,"caixa":[10,30,310,300],"olhos":[205,87,233,109],"cabecaY":114}""")!!
    private val input = PuppetInput()

    @Test fun fourteenStatesWithDurations() {
        val clips = PuppetStates.playerClips()
        assertEquals(14, clips.size) // os 13 + Voar
        assertEquals(MascotClipNames.ALL_PUPPET.toSet(), clips.keys)
        assertTrue(MascotClipNames.FLY in clips && MascotClipNames.FLY !in MascotClipNames.ALL)
        assertTrue(clips.values.all { it.durationSec > 0.5f })
    }

    @Test fun allPosesAreFiniteAndBounded() {
        val p = PuppetPose()
        for (n in MascotClipNames.ALL_PUPPET) {
            var t = 0f
            while (t <= PuppetStates.duration(n)) {
                PuppetStates.sample(n, t, input, p)
                for (v in listOf(p.lift, p.stretch, p.lean, p.sway, p.headDx, p.headDy, p.headLean, p.headStretch, p.belly, p.wing, p.eyeClosed, p.eyeWide, p.eyeGlow, p.crouch, p.pitch, p.tuck, p.wingLen, p.wingFLen, p.wingA, p.wingTip, p.tail4, p.footX[0], p.footY[3])) assertTrue("$n $t", v.isFinite())
                assertTrue("$n lift", p.lift in -0.1f..(if (n == MascotClipNames.FLY) 115f else 70f))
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
        assertTrue(closedTime in 0.5f..8f)
    }
}

class PuppetSecondaryMotionTest {
    private val meta = PuppetMeta.parse("""{"tam":320,"peY":300,"caixa":[10,30,310,300],"olhos":[205,87,233,109],"cabecaY":114}""")!!

    private fun run(state: String, secs: Float, seed: Int = 7, each: (PuppetAnimator) -> Unit) {
        val an = PuppetAnimator(meta, seed)
        var t = 0f
        while (t < secs) { an.update(1f / 60f, state, t); each(an); t += 1f / 60f }
    }

    /** Atraso (s) em que a série [b] melhor acompanha a [a] (correlação cruzada em até 1,5 s). */
    private fun lag(a: List<Float>, b: List<Float>): Float {
        var best = -1e9f; var bestK = 0
        for (k in 0..90) {
            var s = 0f
            for (i in 0 until a.size - k) s += a[i] * b[i + k]
            if (s > best) { best = s; bestK = k }
        }
        return bestK / 60f
    }

    @Test fun idleIsAlwaysAliveInPartsAndLagged() {
        val breath = ArrayList<Float>(); val t1 = ArrayList<Float>(); val t4 = ArrayList<Float>(); val w = ArrayList<Float>(); val wt = ArrayList<Float>()
        run("idle", 12f) { breath += it.pose.breath; t1 += it.pose.tail1; t4 += it.pose.tail4; w += it.pose.wingA; wt += it.pose.wingTip }
        fun amp(l: List<Float>) = l.max() - l.min()
        assertTrue("peito respira ${amp(breath)}", amp(breath) > 0.03f)
        assertTrue("cauda mexe ${amp(t4)}", amp(t4) > 0.15f)
        assertTrue("asa mexe ${amp(w)}", amp(w) > 0.06f)
        assertTrue("segmentos da cauda defasados", lag(t1, t4) > 0.15f)
        assertTrue("ponta da asa atrasada ${lag(w, wt)}", lag(w, wt) > 0.1f)
    }

    @Test fun moodsHaveDifferentRhythmAndPosture() {
        fun peaks(state: String): Int {
            var n = 0; var prev = 0f; var prev2 = 0f
            run(state, 20f) { val v = it.pose.breath; if (prev > prev2 && prev > v && prev > 0.004f) n++; prev2 = prev; prev = v }
            return n
        }
        val sleep = peaks("dormir"); val calm = peaks("idle"); val anx = peaks("atencao")
        assertTrue("dormir $sleep < calmo $calm < ansioso $anx", sleep < calm && calm < anx)
        var fold = 0f; var foldIdle = 1f; var headDown = 0f
        run("dormir", 4f) { fold = it.pose.wingFold; headDown = it.pose.headDy }
        run("idle", 4f) { foldIdle = it.pose.wingFold }
        assertTrue("asas recolhidas dormindo $fold", fold > 0.7f && foldIdle < 0.05f)
        assertTrue("cabeça baixa dormindo $headDown", headDown > 4f)
        var tailHappy = 0f; var tailCalm = 0f
        run("feliz", 6f) { tailHappy = maxOf(tailHappy, kotlin.math.abs(it.pose.tail4)) }
        run("idle", 6f) { tailCalm = maxOf(tailCalm, kotlin.math.abs(it.pose.tail4)) }
        assertTrue("cauda feliz $tailHappy > calma $tailCalm", tailHappy > tailCalm * 1.3f)
    }

    @Test fun moodTransitionIsSmooth() {
        val an = PuppetAnimator(meta)
        var t = 0f
        while (t < 3f) { an.update(1f / 60f, "idle", t); t += 1f / 60f }
        var prev = an.pose.wingFold; var maxStep = 0f
        var k = 0f
        while (k < 3f) { an.update(1f / 60f, "dormir", k); maxStep = maxOf(maxStep, kotlin.math.abs(an.pose.wingFold - prev)); prev = an.pose.wingFold; k += 1f / 60f }
        assertTrue("sem salto de postura ($maxStep)", maxStep < 0.05f)
        assertTrue(prev > 0.7f)
    }

    @Test fun blinkIntervalsAreIrregularBetweenTwoAndSixSeconds() {
        val starts = ArrayList<Float>()
        var closedPrev = false
        run("idle", 120f) { val c = it.pose.eyeClosed > 0.5f; if (c && !closedPrev) starts += it.clock; closedPrev = c }
        assertTrue("piscadas ${starts.size}", starts.size in 20..60)
        // agrupa duplas (separadas por < 0,6 s): o intervalo entre grupos fica em 2..6 s
        val groups = ArrayList<Float>(); for (s in starts) if (groups.isEmpty() || s - groups.last() > 0.6f) groups += s
        val gaps = groups.zipWithNext { a, b -> b - a }
        assertTrue("min ${gaps.min()}", gaps.min() >= 1.9f)
        assertTrue("max ${gaps.max()}", gaps.max() <= 6.6f)
        assertTrue("irregular", gaps.max() - gaps.min() > 1.5f)
        assertTrue("alguma dupla", starts.size > groups.size)
        // determinístico por seed
        val a = PuppetAnimator.blink(33.3f, 7); assertEquals(a, PuppetAnimator.blink(33.3f, 7), 0f)
    }

    @Test fun turnIsCleanSqueezeFlipAtMiddle() {
        val an = PuppetAnimator(meta)
        an.setFlip(false)
        repeat(10) { an.update(1f / 60f, "idle", it / 60f) }
        assertEquals(1f, an.pose.flipDisp, 0f); assertTrue(an.pose.flipDriven)
        an.setFlip(true)
        var minTurn = 1f; var flippedAt = -1f; var t = 0f
        while (t < 0.5f) {
            an.update(1f / 60f, "idle", 1f + t)
            minTurn = minOf(minTurn, an.pose.turn)
            if (flippedAt < 0f && an.pose.flipDisp < 0f) flippedAt = t
            t += 1f / 60f
        }
        assertTrue("achata no meio $minTurn", minTurn < 0.5f)
        assertTrue("espelha no meio da virada ($flippedAt)", flippedAt in 0.08f..0.18f)
        assertEquals(1f, an.pose.turn, 1e-3f); assertEquals(-1f, an.pose.flipDisp, 0f)
    }
}
