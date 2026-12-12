package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.abs

class MascotTalkTest {
    private val dt = 1f / 60f

    // ---------- letra -> abertura ----------
    @Test
    fun vowelsOpenMoreThanConsonants() {
        val a = LipSync.openingFor('a')
        val o = LipSync.openingFor('o')
        val e = LipSync.openingFor('e')
        val u = LipSync.openingFor('u')
        val i = LipSync.openingFor('i')
        val t = LipSync.openingFor('t')
        assertEquals(1f, a, 0f)
        assertTrue(a > o && o > e && e > u && u > i)
        assertTrue("consoante abre menos que qualquer vogal", i > t && t > 0f)
    }

    @Test
    fun accentsAndCaseFollowTheBaseVowel() {
        assertEquals(LipSync.openingFor('a'), LipSync.openingFor('Á'), 0f)
        assertEquals(LipSync.openingFor('a'), LipSync.openingFor('ã'), 0f)
        assertEquals(LipSync.openingFor('o'), LipSync.openingFor('Ô'), 0f)
        assertEquals(LipSync.openingFor('e'), LipSync.openingFor('é'), 0f)
        assertEquals(LipSync.openingFor('u'), LipSync.openingFor('ú'), 0f)
        assertEquals(LipSync.openingFor('i'), LipSync.openingFor('í'), 0f)
        assertEquals(LipSync.openingFor('t'), LipSync.openingFor('ç') , 0f)
    }

    @Test
    fun lipsAndPunctuationClose() {
        for (c in "bmpBMP") assertEquals("$c", 0f, LipSync.openingFor(c), 0f)
        for (c in " ,.!?;:-—…\n\t\"'()") assertEquals("'$c'", 0f, LipSync.openingFor(c), 0f)
        assertEquals(0f, LipSync.openingFor('$'), 0f)
        assertTrue(LipSync.openingFor('f') < LipSync.openingFor('s'))
        assertTrue(LipSync.openingFor('7') > 0f)
    }

    @Test
    fun everyCharStaysInRange() {
        for (code in 0..0x2FF) {
            val v = LipSync.openingFor(code.toChar())
            assertTrue("U+%04X -> %f".format(code, v), v in 0f..1f)
        }
    }

    @Test
    fun portugueseTextAveragesInAPlausibleRange() {
        val avg = LipSync.average("Oi! Tenho 3 lançamentos esperando você olhar. Vamos juntinhos?")
        assertTrue("média $avg", avg in 0.2f..0.6f)
        assertEquals(0f, LipSync.average(""), 0f)
    }

    // ---------- suavização ----------
    @Test
    fun smootherApproachesTargetWithoutOvershoot() {
        val s = MouthSmoother()
        var prev = 0f
        repeat(120) {
            val v = s.step(0.8f, dt)
            assertTrue(v >= prev - 1e-6f && v <= 0.8f + 1e-6f)
            prev = v
        }
        assertEquals(0.8f, prev, 0.01f)
    }

    @Test
    fun attackIsFasterThanRelease() {
        val up = MouthSmoother()
        val down = MouthSmoother()
        repeat(120) { down.step(1f, dt) }
        val frames = 6
        repeat(frames) { up.step(1f, dt); down.step(0f, dt) }
        val rise = up.value                // quanto subiu em 6 quadros
        val fall = 1f - down.value          // quanto caiu em 6 quadros
        assertTrue("rise=$rise fall=$fall", rise > fall)
    }

    @Test
    fun smoothingBlursAlternatingLettersButKeepsTheBeat() {
        // "a" "t" "a" "t"... (um por quadro): a boca nunca bate nos extremos, mas oscila
        val s = MouthSmoother()
        var lo = 1f
        var hi = 0f
        repeat(240) { i ->
            val v = s.step(if (i % 2 == 0) 1f else 0.25f, dt)
            if (i > 60) { lo = minOf(lo, v); hi = maxOf(hi, v) }
        }
        assertTrue("hi=$hi", hi < 1f)
        assertTrue("lo=$lo", lo > 0.25f)
        assertTrue("oscila: hi-lo=${hi - lo}", hi - lo > 0.03f)
    }

    @Test
    fun smootherIsFrameRateIndependent() {
        val a = MouthSmoother()
        val b = MouthSmoother()
        repeat(15) { a.step(1f, 1f / 60f) }       // 0,25 s a 60 fps
        repeat(30) { b.step(1f, 1f / 120f) }      // 0,25 s a 120 fps
        assertEquals(a.value, b.value, 0.002f)
        assertEquals(a.value, MouthSmoother().step(1f, 0.25f), 0.002f)
    }

    @Test
    fun zeroOrNegativeDtChangesNothing() {
        val s = MouthSmoother()
        s.step(1f, dt)
        val v = s.value
        assertEquals(v, s.step(0f, 0f), 0f)
        assertEquals(v, s.step(0f, -1f), 0f)
    }

    // ---------- MascotTalk ----------
    @Test
    fun silentByDefault() {
        val t = MascotTalk()
        assertFalse(t.isTalking)
        repeat(30) { assertEquals(0f, t.update(dt), 0f) }
    }

    @Test
    fun mouthFollowsTheTypedLetters() {
        val t = MascotTalk()
        t.begin()
        assertTrue(t.isTalking)
        t.onChar('a')
        repeat(10) { t.update(dt) }
        val openA = t.opening
        assertTrue("a abre bastante: $openA", openA > 0.7f)
        t.onChar(' ')
        repeat(15) { t.update(dt) }
        assertTrue("espaço fecha: ${t.opening}", t.opening < 0.1f)
        t.onChar('s')
        repeat(15) { t.update(dt) }
        assertTrue("s abre pouco: ${t.opening}", t.opening in 0.1f..0.4f)
    }

    @Test
    fun charsBeforeBeginAreIgnored() {
        val t = MascotTalk()
        t.onChar('a')
        repeat(10) { t.update(dt) }
        assertEquals(0f, t.opening, 0f)
    }

    @Test
    fun finishClosesTheMouthAndKeepsTalkingForAShortTail() {
        val t = MascotTalk()
        t.begin()
        t.onChar('a')
        repeat(10) { t.update(dt) }
        t.finish()
        assertTrue(t.isTalking)
        var frames = 0
        while (t.isTalking && frames < 600) { t.update(dt); frames++ }
        assertTrue("cauda ~${MascotTalk.TAIL_SEC}s, foi ${frames * dt}", abs(frames * dt - MascotTalk.TAIL_SEC) < 0.05f)
        repeat(30) { t.update(dt) }
        assertTrue(t.opening < 0.01f)
    }

    @Test
    fun cancelStopsImmediately() {
        val t = MascotTalk()
        t.begin(); t.onChar('o'); repeat(5) { t.update(dt) }
        t.cancel()
        assertFalse(t.isTalking)
        repeat(60) { t.update(dt) }
        assertTrue(t.opening < 0.01f)
    }

    @Test
    fun typingAWholeSentenceStaysInRangeAndMoves() {
        val text = "Caso resolvido: sobraram R$ 2.015,00. Nada suspeito por aqui."
        val t = MascotTalk()
        t.begin()
        var maxV = 0f
        var changes = 0
        var last = 0f
        for (ch in text) {
            t.onChar(ch)
            val v = t.update(dt)
            assertTrue(v in 0f..1f)
            if (abs(v - last) > 0.01f) changes++
            last = v
            maxV = maxOf(maxV, v)
        }
        t.finish()
        assertTrue("max=$maxV", maxV > 0.3f)
        assertTrue("changes=$changes", changes > text.length / 2)
    }

    // ---------- transformações dos nós ----------
    private fun identity() = FloatArray(16).also { it[0] = 1f; it[5] = 1f; it[10] = 1f; it[15] = 1f }

    @Test
    fun jawAngleScalesToMaxAndClamps() {
        assertEquals(0f, MouthMath.jawAngle(0f), 0f)
        assertEquals(MouthMath.MAX_JAW_DEG, MouthMath.jawAngle(1f), 1e-4f)
        assertEquals(MouthMath.MAX_JAW_DEG, MouthMath.jawAngle(5f), 1e-4f)
        assertEquals(0f, MouthMath.jawAngle(-1f), 0f)
        assertEquals(25f, MouthMath.MAX_JAW_DEG, 0f)
    }

    @Test
    fun rotateXZeroKeepsTheRestTransform() {
        val rest = identity().also { it[12] = 0.1f; it[13] = 0.7f; it[14] = 0.12f }
        val out = FloatArray(16)
        MouthMath.rotateX(rest, 0f, out)
        for (i in 0 until 16) assertEquals(rest[i], out[i], 1e-6f)
    }

    @Test
    fun rotateXMovesTheJawTipDownAndKeepsThePivot() {
        val rest = identity().also { it[12] = 0.1f; it[13] = 0.7f; it[14] = 0.12f }
        val out = FloatArray(16)
        MouthMath.rotateX(rest, 90f, out)
        // translação (pivô) intacta
        assertEquals(0.1f, out[12], 1e-6f); assertEquals(0.7f, out[13], 1e-6f); assertEquals(0.12f, out[14], 1e-6f)
        // ponta da mandíbula em +Z local: (0,0,1) -> mundo = coluna 2 + translação: desceu (y menor), z diminuiu
        val tipY = out[9] + out[13]
        val tipZ = out[10] + out[14]
        assertEquals(0.7f - 1f, tipY, 1e-5f)
        assertEquals(0.12f, tipZ, 1e-5f)
        // eixo X intacto
        assertEquals(1f, out[0], 1e-6f)
    }

    @Test
    fun rotateXOpenedByMaxMovesTipDownward() {
        val out = FloatArray(16)
        MouthMath.rotateX(identity(), MouthMath.MAX_JAW_DEG, out)
        val tipY = out[9] // y do vetor (0,0,1) rodado
        assertTrue(tipY < 0f)
        assertEquals(-Math.sin(Math.toRadians(25.0)).toFloat(), tipY, 1e-5f)
    }

    @Test
    fun rotateXComposesWithARestRotation() {
        // repouso com escala 0,3 (como a mandíbula de teste): a rotação não pode mudar o tamanho
        val rest = identity().also { it[0] = 0.3f; it[5] = 0.3f; it[10] = 0.3f }
        val out = FloatArray(16)
        MouthMath.rotateX(rest, 25f, out)
        assertEquals(0.3f, MouthMath.columnYLength(out), 1e-5f)
        val zLen = Math.sqrt((out[8] * out[8] + out[9] * out[9] + out[10] * out[10]).toDouble()).toFloat()
        assertEquals(0.3f, zLen, 1e-5f)
    }

    @Test
    fun bocaScaleGoesFromClosedToOpen() {
        assertEquals(0.05f, MouthMath.bocaScaleY(0f), 1e-6f)
        assertEquals(1f, MouthMath.bocaScaleY(1f), 1e-6f)
        assertEquals(0.525f, MouthMath.bocaScaleY(0.5f), 1e-6f)
        assertEquals(1f, MouthMath.bocaScaleY(3f), 1e-6f)
    }

    @Test
    fun setScaleYWorksFromClosedOrOpenRest() {
        for (restY in listOf(0.05f, 1f)) {
            val rest = identity().also { it[5] = restY; it[13] = 0.4f }
            val out = FloatArray(16)
            MouthMath.setScaleY(rest, 1f, out)
            assertEquals(1f, MouthMath.columnYLength(out), 1e-5f)
            assertEquals(0.4f, out[13], 1e-6f)
            assertEquals(1f, out[0], 1e-6f) // X e Z não mudam
            MouthMath.setScaleY(rest, 0.05f, out)
            assertEquals(0.05f, MouthMath.columnYLength(out), 1e-5f)
        }
    }
}
