package br.casal.gastos.mascot

import kotlin.random.Random
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class MascotPasseioTest {
    private val todos = MascotClipNames.ALL_PUPPET.toSet()
    private val semVoo = MascotClipNames.ALL.toSet()

    @Test fun quemNaoVoaNuncaRecebeVoar() {
        val p = MascotPasseio(false, semVoo, Random(1))
        repeat(200) { assertFalse(p.proximo().clipe == MascotClipNames.FLY) }
    }

    @Test fun quemVoaAlternaAndarPausaEVoar() {
        val p = MascotPasseio(true, todos, Random(2))
        val passos = List(30) { p.proximo() }
        assertTrue(passos.any { it.clipe == MascotClipNames.FLY })
        assertTrue(passos.any { it.clipe == MascotClipNames.WALK })
        assertTrue(passos.any { it.clipe == null })
        assertTrue(passos.all { it.duracao in 2f..6f })
    }

    @Test fun pausaTemHumorSoSeASkinTem() {
        val p = MascotPasseio(false, setOf(MascotClipNames.IDLE, MascotClipNames.WALK), Random(3))
        repeat(50) { assertNull(p.proximo().humor) }
        val q = MascotPasseio(false, semVoo, Random(3))
        assertTrue(List(60) { q.proximo() }.any { it.humor != null })
    }

    @Test fun semClipeAndarFicaParado() {
        val p = MascotPasseio(false, setOf(MascotClipNames.IDLE), Random(4))
        repeat(20) { assertEquals(null, p.proximo().clipe) }
    }
}
