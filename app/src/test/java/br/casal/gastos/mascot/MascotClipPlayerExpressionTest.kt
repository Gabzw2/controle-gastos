package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.random.Random

/** Clipes de expressão no MascotClipPlayer: falar, eventos, tímido, dormir, teste de animação. */
class MascotClipPlayerExpressionTest {
    private val dt = 1f / 60f

    private val old = mapOf(
        MascotClipNames.IDLE to MascotClip(0, 2.5f),
        MascotClipNames.HAPPY to MascotClip(1, 1.6f),
        MascotClipNames.WAVE to MascotClip(2, 1.5f),
        MascotClipNames.SAD to MascotClip(3, 3.0f),
        MascotClipNames.ATTENTION to MascotClip(4, 1.8f),
        MascotClipNames.WALK to MascotClip(5, 1.0f),
    )
    private val full = old + mapOf(
        MascotClipNames.TALK to MascotClip(6, 1.6f),
        MascotClipNames.THINK to MascotClip(7, 3.2f),
        MascotClipNames.SURPRISED to MascotClip(8, 1.5f),
        MascotClipNames.CELEBRATE to MascotClip(9, 2.4f),
        MascotClipNames.SLEEP to MascotClip(10, 4.0f),
        MascotClipNames.ANGRY to MascotClip(11, 1.9f),
        MascotClipNames.SHY to MascotClip(12, 2.6f),
    )

    private fun player(map: Map<String, MascotClip> = full) = MascotClipPlayer(map, Random(5))

    private fun run(p: MascotClipPlayer, seconds: Float) { repeat((seconds / dt).toInt()) { p.update(dt) } }

    /** Passa a saudação de entrada (acenar) para observar o resto a partir do idle. */
    private fun settled(map: Map<String, MascotClip> = full): MascotClipPlayer {
        val p = player(map)
        run(p, MascotClipPlayer.ENTER_GREETING_DELAY + 2.2f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
        return p
    }

    @Test
    fun talkingLoopsFalarAndReturnsToIdle() {
        val p = settled()
        p.talking = true
        run(p, 0.1f)
        assertEquals(MascotClipNames.TALK, p.currentName)
        run(p, 5f) // loop: continua falando
        assertEquals(MascotClipNames.TALK, p.currentName)
        p.talking = false
        run(p, 0.1f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun talkingFallsBackToIdleWhenModelHasNoFalar() {
        val p = settled(old)
        p.talking = true
        run(p, 1f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun talkingSwitchesToTheClipImmediately() {
        val p = settled()
        p.talking = true
        val f = p.update(dt)
        assertEquals(MascotClipNames.TALK, f.curName)
        assertEquals(6, f.curIndex)
    }

    @Test
    fun eventsPlayTheirClipOnceThenReturnToBase() {
        val cases = mapOf(
            MascotEvent.BIG_EXPENSE to MascotClipNames.SURPRISED,
            MascotEvent.INCOME to MascotClipNames.CELEBRATE,
            MascotEvent.GOAL_REACHED to MascotClipNames.CELEBRATE,
            MascotEvent.BUDGET_EXCEEDED to MascotClipNames.THINK, // sem bronca: pensa em vez de bravo
            MascotEvent.NAME_REVIEW to MascotClipNames.THINK,
        )
        for ((ev, clip) in cases) {
            val p = settled()
            p.play(ev)
            run(p, 0.1f)
            assertEquals("$ev", clip, p.currentName)
            run(p, full.getValue(clip).durationSec + 0.5f)
            assertEquals("$ev volta", MascotClipNames.IDLE, p.currentName)
        }
    }

    @Test
    fun eventsUseTheOldClipsOnOldModels() {
        val p = settled(old)
        p.play(MascotEvent.BIG_EXPENSE)
        run(p, 0.1f)
        assertEquals(MascotClipNames.ATTENTION, p.currentName)
        val q = settled(old)
        q.play(MascotEvent.INCOME)
        run(q, 0.1f)
        assertEquals(MascotClipNames.HAPPY, q.currentName)
        val r = settled(old)
        r.play(MascotEvent.NAME_REVIEW) // sem clipe nem substituto: não faz nada
        run(r, 0.5f)
        assertEquals(MascotClipNames.IDLE, r.currentName)
    }

    @Test
    fun eventBeforeTheGreetingReplacesIt() {
        val p = player()
        p.play(MascotEvent.INCOME)
        run(p, 0.2f)
        assertEquals(MascotClipNames.CELEBRATE, p.currentName)
        run(p, 3f)
        assertEquals(MascotClipNames.IDLE, p.currentName) // sem acenar depois
    }

    @Test
    fun fastRepeatedTapsMakeItShy() {
        val p = settled()
        repeat(MascotClipPlayer.SHY_TAPS - 1) { p.tap(); run(p, 0.25f) }
        assertEquals(MascotClipNames.HAPPY, p.currentName) // poucos toques: ainda feliz
        p.tap(); run(p, 0.1f)
        assertEquals(MascotClipNames.SHY, p.currentName)
        run(p, 2.6f + 0.5f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun slowTapsStayHappy() {
        val p = settled()
        repeat(MascotClipPlayer.SHY_TAPS + 2) {
            p.tap(); run(p, 0.1f)
            assertEquals(MascotClipNames.HAPPY, p.currentName)
            run(p, MascotClipPlayer.SHY_WINDOW + 0.5f)
        }
    }

    @Test
    fun repeatedTapsOnOldModelKeepHappy() {
        val p = settled(old)
        repeat(8) { p.tap(); run(p, 0.2f) }
        assertEquals(MascotClipNames.HAPPY, p.currentName)
    }

    @Test
    fun sleepsAfterInactivityAndWakesOnTap() {
        val p = settled()
        run(p, MascotClipPlayer.SLEEP_AFTER_SEC - 5f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
        assertFalse(p.isSleeping)
        run(p, 6f)
        assertEquals(MascotClipNames.SLEEP, p.currentName)
        assertTrue(p.isSleeping)
        run(p, 10f) // continua dormindo (loop)
        assertEquals(MascotClipNames.SLEEP, p.currentName)
        p.tap()
        run(p, 0.1f)
        assertEquals(MascotClipNames.HAPPY, p.currentName) // acordou comemorando o toque
        run(p, 3f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun doesNotSleepWithoutTheClipOrWhenAttentionIsNeeded() {
        val a = settled(old)
        run(a, MascotClipPlayer.SLEEP_AFTER_SEC + 10f)
        assertTrue(a.currentName != MascotClipNames.SLEEP)
        val b = settled()
        b.mood = MascotMood.ATTENTION
        run(b, MascotClipPlayer.SLEEP_AFTER_SEC + 10f)
        assertTrue(b.currentName != MascotClipNames.SLEEP)
    }

    @Test
    fun talkingWakesAndKeepsItAwake() {
        val p = settled()
        run(p, MascotClipPlayer.SLEEP_AFTER_SEC + 5f)
        assertTrue(p.isSleeping)
        p.talking = true
        run(p, 0.2f)
        assertEquals(MascotClipNames.TALK, p.currentName)
        p.talking = false
        run(p, 0.2f)
        assertEquals(MascotClipNames.IDLE, p.currentName) // acabou de falar: acordado de novo por ~40 s
    }

    @Test
    fun eventsResetTheSleepTimer() {
        val p = settled()
        run(p, MascotClipPlayer.SLEEP_AFTER_SEC - 3f)
        p.play(MascotEvent.INCOME)
        run(p, 3f + 2.4f + 1f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun previewOfAOneShotPlaysOnce() {
        val p = settled()
        p.previewClip(MascotClipNames.ANGRY)
        run(p, 0.1f)
        assertEquals(MascotClipNames.ANGRY, p.currentName)
        run(p, 1.9f + 0.4f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun previewOfALoopingClipRunsAWhileThenReturns() {
        val p = settled()
        p.previewClip(MascotClipNames.TALK)
        run(p, 0.1f)
        assertEquals(MascotClipNames.TALK, p.currentName)
        run(p, 2f)
        assertEquals(MascotClipNames.TALK, p.currentName)
        run(p, MascotClipPlayer.PREVIEW_MIN_LOOP_SEC + 1f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun previewOfAMissingClipIsIgnored() {
        val p = settled(old)
        p.previewClip(MascotClipNames.SHY)
        run(p, 0.5f)
        assertEquals(MascotClipNames.IDLE, p.currentName)
    }

    @Test
    fun everyClipCanBePreviewed() {
        for (name in MascotClipNames.ALL) {
            val p = settled()
            p.previewClip(name)
            repeat(10) { p.update(dt) }
            assertEquals(name, p.currentName)
        }
    }

    @Test
    fun reducedMotionIgnoresExpressionClips() {
        val p = settled()
        p.reducedMotion = true
        p.talking = true
        p.play(MascotEvent.INCOME)
        val f = p.update(dt)
        assertEquals(full.getValue(MascotClipNames.IDLE).index, f.curIndex)
        assertEquals(0f, f.curTime, 0f)
    }
}
