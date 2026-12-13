package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** sprite.json (contrato HD-2D) e a escolha do quadro pelo tempo. */
class SpriteMetaTest {
    private val json = """
        {
          "versao": 2, "cel": 192, "peY": 172, "fps": 10,
          "alturaPx": 118,
          "cabeca": [96, 44],
          "clipes": {
            "idle":   { "quadros": 20, "dur": 2.0, "loop": true,  "lift": [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0] },
            "feliz":  { "quadros": 8,  "dur": 0.8, "loop": false, "lift": [0,3,9,14,14,9,3,0] },
            "falar":  { "quadros": 4,  "dur": 0.4, "loop": true,  "lift": [0,0,0,0] }
          }
        }
    """.trimIndent()

    private fun meta() = SpriteMeta.parse(json)!!

    // ---------------------------------------------------------------- parse

    @Test
    fun parsesTheContractFields() {
        val m = meta()
        assertEquals(192, m.cel)
        assertEquals(172, m.peY)
        assertEquals(10f, m.fps, 0f)
        assertEquals(118, m.alturaPx)
        assertEquals(96, m.headX)
        assertEquals(44, m.headY)
        assertEquals(setOf("idle", "feliz", "falar"), m.clips.keys)
        val happy = m.clip("feliz")!!
        assertEquals(8, happy.frames)
        assertEquals(0.8f, happy.durSec, 1e-6f)
        assertFalse(happy.loop)
        assertEquals(14f, happy.liftAt(3), 0f)
        assertEquals(0f, happy.liftAt(99), 0f) // fora do intervalo: sem elevação
        assertTrue(m.clip("idle")!!.loop)
    }

    @Test
    fun missingOptionalFieldsGetDefaults() {
        val m = SpriteMeta.parse("""{"cel":128,"fps":10.0,"clipes":{"idle":{"quadros":25,"dur":2.5},"feliz":{"quadros":16,"dur":1.6}}}""")!!
        assertEquals(128, m.cel)
        assertEquals(116, m.peY) // 204 * 128 / 224 (arredondado)
        assertTrue(m.clip("idle")!!.loop) // sem "loop": vem da lista de clipes em loop
        assertFalse(m.clip("feliz")!!.loop)
        assertEquals(25, m.clip("idle")!!.lift.size)
        assertTrue(m.alturaPx > 0)
    }

    @Test
    fun invalidJsonIsRejected() {
        assertNull(SpriteMeta.parse(""))
        assertNull(SpriteMeta.parse("{"))
        assertNull(SpriteMeta.parse("[]"))
        assertNull(SpriteMeta.parse("""{"cel":192}""")) // sem clipes
        assertNull(SpriteMeta.parse("""{"cel":192,"clipes":{}}"""))
        assertNull(SpriteMeta.parse("""{"cel":3,"clipes":{"idle":{"quadros":1,"dur":1}}}""")) // cel absurdo
        assertNull(SpriteMeta.parse("""{"cel":192,"clipes":{"idle":{"quadros":0,"dur":1}}}"""))
    }

    @Test
    fun toPlayerClipsKeepsTheJsonOrderAndDurations() {
        val c = meta().toPlayerClips()
        assertEquals(listOf("idle", "feliz", "falar"), c.keys.toList())
        assertEquals(1, c.getValue("feliz").index)
        assertEquals(0.8f, c.getValue("feliz").durationSec, 1e-6f)
    }

    @Test
    fun miniJsonHandlesEscapesNumbersAndNesting() {
        val v = MiniJson.parse("""{"a":[1,2.5,-3e2,true,false,null],"b":{"c":"x\"yé\n"}}""") as Map<*, *>
        assertEquals(listOf(1.0, 2.5, -300.0, true, false, null), v["a"])
        assertEquals("x\"yé\n", (v["b"] as Map<*, *>)["c"])
    }

    // ------------------------------------------------- quadro pelo tempo

    @Test
    fun loopFrameIsTimeOverDurationTimesFrames() {
        val idle = meta().clip("idle")!! // 20 quadros em 2 s = 0,1 s por quadro
        assertEquals(0, idle.frameAt(0f))
        assertEquals(0, idle.frameAt(0.099f))
        assertEquals(1, idle.frameAt(0.101f))
        assertEquals(10, idle.frameAt(1.05f))
        assertEquals(19, idle.frameAt(1.999f))
    }

    @Test
    fun loopWrapsAround() {
        val idle = meta().clip("idle")!!
        assertEquals(0, idle.frameAt(2.0f))
        assertEquals(1, idle.frameAt(2.15f))
        assertEquals(idle.frameAt(0.55f), idle.frameAt(0.55f + 3 * 2.0f))
        assertEquals(19, idle.frameAt(-0.01f)) // tempo negativo dobra para o fim, nunca índice inválido
    }

    @Test
    fun oneShotHoldsTheLastFrame() {
        val happy = meta().clip("feliz")!! // 8 quadros em 0,8 s
        assertEquals(0, happy.frameAt(0f))
        assertEquals(3, happy.frameAt(0.35f))
        assertEquals(7, happy.frameAt(0.79f))
        assertEquals(7, happy.frameAt(0.8f))
        assertEquals(7, happy.frameAt(5f)) // não dá a volta
        assertEquals(0, happy.frameAt(-1f))
    }

    @Test
    fun everyFrameIsVisitedExactlyInOrderOverOneLoop() {
        val c = meta().clip("falar")!! // 4 quadros em 0,4 s
        val seen = ArrayList<Int>()
        var t = 0f
        while (t < 0.4f) {
            val f = c.frameAt(t)
            if (seen.lastOrNull() != f) seen += f
            t += 1f / 240f
        }
        assertEquals(listOf(0, 1, 2, 3), seen)
    }

    @Test
    fun singleFrameClipAlwaysShowsFrameZero() {
        val c = SpriteClip("idle", 1, 1f, true, floatArrayOf(0f))
        assertEquals(0, c.frameAt(0.5f))
        assertEquals(0, c.frameAt(100f))
        assertNotNull(c)
    }

    @Test
    fun parsesTheOptionalBox() {
        val m = SpriteMeta.parse("""{"cel":192,"caixa":[10,20,180,172],"clipes":{"idle":{"quadros":2,"dur":1}}}""")!!
        assertEquals(SpriteBox(10, 20, 180, 172), m.caixa)
        // inválida (vazia ou incompleta) é ignorada
        assertEquals(null, SpriteMeta.parse("""{"cel":192,"caixa":[10,20,10,172],"clipes":{"idle":{"quadros":2,"dur":1}}}""")!!.caixa)
        assertEquals(null, SpriteMeta.parse("""{"cel":192,"caixa":[1,2,3],"clipes":{"idle":{"quadros":2,"dur":1}}}""")!!.caixa)
    }
}
