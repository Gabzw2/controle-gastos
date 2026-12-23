package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.random.Random

/**
 * Player de ponta a ponta (sem desenhar): MascotClipPlayer -> clipe e quadro por tempo.
 */
class MascotPlayerFrameTest {
    private val dt = 1f / 60f

    /** Clipe de teste: [frames] quadros de 0,1 s. */
    private class Clip(val name: String, val frames: Int, val loop: Boolean) {
        val dur = frames / 10f
        fun frameAt(t: Float): Int {
            val x = if (loop) t % dur else t.coerceIn(0f, dur)
            return (x / dur * frames).toInt().coerceIn(0, frames - 1)
        }
    }

    private val clips = MascotClipNames.ALL.associateWith { n ->
        val frames = when (n) { "idle" -> 20; "falar" -> 8; "feliz" -> 10; else -> 12 }
        Clip(n, frames, MascotClipNames.isLoop(n))
    }

    private fun player() = MascotClipPlayer(
        MascotClipNames.ALL.withIndex().associate { (i, n) -> n to MascotClip(i, clips.getValue(n).dur) },
        Random(1),
    )

    /** O que o laço do MascotView calcula por quadro: (clipe, índice de quadro). */
    private fun step(p: MascotClipPlayer): Pair<String, Int> {
        val fr = p.update(dt)
        val clip = clips.getValue(fr.curName)
        return clip.name to clip.frameAt(fr.curTime)
    }

    @Test
    fun hasAllThirteenClips() {
        assertEquals(13, MascotClipNames.ALL.toSet().size)
    }

    @Test
    fun idleLoopsThroughAllItsFramesInOrder() {
        val p = player()
        p.mood = MascotMood.SAD // sem saudação nem eventos: só o loop base
        p.mood = MascotMood.NEUTRAL
        val seen = ArrayList<Int>()
        var steps = 0
        while (steps++ < 40) { // 0,66 s: ainda antes da saudação
            val (n, f) = step(p)
            assertEquals(MascotClipNames.IDLE, n)
            if (seen.lastOrNull() != f) seen += f
        }
        assertEquals((0..6).toList(), seen) // 20 quadros em 2 s: 1 quadro a cada 0,1 s
    }

    @Test
    fun talkingPlaysFalarFramesInALoopAndStopsOnIdle() {
        val p = player()
        repeat(240) { p.update(dt) } // passa a saudação
        p.talking = true
        val frames = HashSet<Int>()
        var lastName = ""
        repeat(120) {
            val (n, f) = step(p)
            lastName = n
            frames += f
        }
        assertEquals(MascotClipNames.TALK, lastName)
        assertEquals((0 until 8).toSet(), frames) // percorreu o clipe inteiro, em loop (2 s = 2,5 voltas)
        p.talking = false
        repeat(5) { p.update(dt) }
        assertEquals(MascotClipNames.IDLE, step(p).first)
    }

    @Test
    fun oneShotPlaysEveryFrameOnceAndReturnsToIdle() {
        val p = player()
        repeat(240) { p.update(dt) }
        p.tap()
        val frames = ArrayList<Int>()
        var returned = false
        repeat(150) {
            val (n, f) = step(p)
            if (n == MascotClipNames.HAPPY) { if (frames.lastOrNull() != f) frames += f } else returned = true
        }
        assertEquals((0 until 10).toList(), frames) // sem repetir nem voltar ao zero antes de acabar
        assertTrue(returned)
    }

    @Test
    fun reducedMotionFreezesOnIdleFrameZero() {
        val p = player()
        p.reducedMotion = true
        p.tap()
        repeat(300) {
            val (n, f) = step(p)
            assertEquals(MascotClipNames.IDLE, n)
            assertEquals(0, f)
        }
    }

    @Test
    fun everyClipFrameIsAlwaysInsideItsStrip() {
        val p = player()
        for (n in MascotClipNames.ALL) p.previewClip(n)
        repeat(60 * 60) {
            val fr = p.update(dt)
            val c = clips.getValue(fr.curName)
            val f = c.frameAt(fr.curTime)
            assertTrue("${c.name} $f", f in 0 until c.frames)
        }
    }

    @Test
    fun previewingEachClipSelectsItByName() {
        for (n in MascotClipNames.ALL) {
            val p = player()
            repeat(300) { p.update(dt) }
            p.previewClip(n)
            val fr = p.update(dt)
            assertEquals(n, fr.curName)
        }
    }
}
