package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.random.Random

class MascotClipPlayerTest {
    private val dt = 1f / 60f

    private val clips = mapOf(
        MascotClipNames.IDLE to MascotClip(0, 2.5f),
        MascotClipNames.HAPPY to MascotClip(1, 1.6f),
        MascotClipNames.WAVE to MascotClip(2, 1.5f),
        MascotClipNames.SAD to MascotClip(3, 3.0f),
        MascotClipNames.ATTENTION to MascotClip(4, 1.8f),
        MascotClipNames.WALK to MascotClip(5, 1.0f),
    )

    private fun player(map: Map<String, MascotClip> = clips) = MascotClipPlayer(map, Random(3))

    private fun run(p: MascotClipPlayer, seconds: Float, onFrame: (MascotClipFrame) -> Unit = {}) {
        repeat((seconds / dt).toInt()) { onFrame(p.update(dt)) }
    }

    @Test
    fun startsInIdleAndLoops() {
        val p = player()
        var last = -1f
        var wrapped = false
        // sem saudação (humor triste não tem), para observar só o loop do idle
        p.mood = MascotMood.NEUTRAL
        run(p, 0.5f) // ainda antes da saudação
        assertEquals(MascotClipNames.IDLE, p.currentName)
        run(p, 0.1f) { f ->
            assertEquals(0, f.curIndex)
            if (f.curTime < last) wrapped = true
            last = f.curTime
        }
        assertFalse(wrapped)
    }

    @Test
    fun greetsWithWaveOnceAfterEntryThenReturnsToIdle() {
        val p = player()
        val seen = mutableListOf<String>()
        run(p, 6f) { if (seen.lastOrNull() != p.currentName) seen += p.currentName }
        assertEquals(listOf(MascotClipNames.IDLE, MascotClipNames.WAVE, MascotClipNames.IDLE), seen)
    }

    @Test
    fun tapPlaysHappyOnceAndReturnsToBase() {
        val p = player()
        run(p, 4f)
        p.tap()
        p.update(dt)
        assertEquals(MascotClipNames.HAPPY, p.currentName)
        run(p, 1.7f + 0.1f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun tapDuringHappyDoesNotRestartIt() {
        val p = player()
        run(p, 4f)
        p.tap(); p.update(dt)
        run(p, 0.3f)
        var t0 = 0f
        p.tap()
        val f = p.update(dt)
        t0 = f.curTime
        assertTrue("curTime=$t0", t0 > 0.25f)
    }

    @Test
    fun sadMoodUsesSadLoop() {
        val p = player()
        p.mood = MascotMood.SAD
        run(p, 8f)
        assertEquals(MascotClipNames.SAD, p.currentName)
        p.mood = MascotMood.NEUTRAL
        run(p, 1f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun calmoAcenaUsaIdleEPensaDeVezEmQuando() {
        val p = player(clips + (MascotClipNames.THINK to MascotClip(6, 2.0f)))
        p.mood = MascotMood.CALMO
        val seen = mutableListOf<String>()
        var pensou = 0
        var prev = ""
        run(p, 50f) {
            if (seen.lastOrNull() != p.currentName) seen += p.currentName
            if (p.currentName == MascotClipNames.THINK && prev != MascotClipNames.THINK) pensou++
            prev = p.currentName
        }
        assertEquals(MascotClipNames.IDLE, seen.first())
        assertEquals(MascotClipNames.WAVE, seen[1]) // acena ao abrir
        assertTrue("pensou=$pensou", pensou in 2..4) // a cada 14 a 22 s
        assertTrue(MascotClipNames.SAD !in seen)
    }

    @Test
    fun attentionMoodCallsAttentionPeriodically() {
        val p = player()
        p.mood = MascotMood.ATTENTION
        var count = 0
        var prev = ""
        run(p, 40f) {
            if (p.currentName == MascotClipNames.ATTENTION && prev != MascotClipNames.ATTENTION) count++
            prev = p.currentName
        }
        assertTrue("count=$count", count in 3..9)
    }

    @Test
    fun clipSwitchIsImmediateWithNoBlendFrames() {
        val p = player()
        run(p, 4f)
        p.tap()
        val f = p.update(dt) // o quadro do toque já é do clipe feliz, sem quadros de transição
        assertEquals(1, f.curIndex)
        assertEquals(MascotClipNames.HAPPY, f.curName)
        assertEquals(0f, f.curTime, 1e-5f) // recomeça do primeiro quadro
    }

    @Test
    fun frameReportsTheCurrentClipNameAndIndex() {
        val p = player()
        val f = p.update(dt)
        assertEquals(MascotClipNames.IDLE, f.curName)
        assertEquals(0, f.curIndex)
    }

    @Test
    fun oneShotEndsOnItsLastFrameWithoutWrapping() {
        val p = player()
        run(p, 4f)
        p.tap()
        var maxT = 0f
        run(p, 1.55f) { f -> if (f.curIndex == 1) maxT = maxOf(maxT, f.curTime) }
        assertTrue("maxT=$maxT", maxT in 1.3f..1.6f)
    }

    @Test
    fun reducedMotionHoldsIdleAtFirstFrame() {
        val p = player()
        p.reducedMotion = true
        p.tap()
        run(p, 5f) { f ->
            assertEquals(0, f.curIndex)
            assertEquals(0f, f.curTime, 0f)
            assertEquals(MascotClipNames.IDLE, f.curName)
        }
    }

    @Test
    fun modelWithoutSadClipFallsBackToIdle() {
        val p = player(clips - MascotClipNames.SAD)
        p.mood = MascotMood.SAD
        run(p, 3f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
        assertNotEquals(MascotClipNames.SAD, p.currentName)
    }

    @Test
    fun emptyClipMapIsHarmless() {
        val p = player(emptyMap())
        assertFalse(p.hasAnyClip)
        run(p, 1f)
    }
}
