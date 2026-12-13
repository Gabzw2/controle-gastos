package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.random.Random

/**
 * Player de ponta a ponta (sem desenhar): sprite.json -> MascotClipPlayer -> clipe e quadro por tempo, como o laço do
 * MascotView faz a cada quadro.
 */
class MascotPlayerFrameTest {
    private val dt = 1f / 60f

    private val clipsJson = MascotClipNames.ALL.joinToString(",") { n ->
        val frames = when (n) { "idle" -> 20; "falar" -> 8; "feliz" -> 10; else -> 12 }
        val loop = MascotClipNames.isLoop(n)
        """"$n":{"quadros":$frames,"dur":${frames / 10.0},"loop":$loop}"""
    }
    private val meta = SpriteMeta.parse("""{"cel":192,"peY":172,"fps":10,"alturaPx":118,"clipes":{$clipsJson}}""")!!

    private fun player() = MascotClipPlayer(meta.toPlayerClips(), Random(1))

    /** O que o laço do MascotView calcula por quadro: (clipe, índice de quadro). */
    private fun step(p: MascotClipPlayer): Pair<String, Int> {
        val fr = p.update(dt)
        val clip = meta.clip(fr.curName)!!
        return clip.name to clip.frameAt(fr.curTime)
    }

    @Test
    fun hasAllThirteenClips() {
        assertEquals(13, meta.clips.size)
        assertEquals(MascotClipNames.ALL.toSet(), meta.clips.keys)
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
            val c = meta.clip(fr.curName)!!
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
