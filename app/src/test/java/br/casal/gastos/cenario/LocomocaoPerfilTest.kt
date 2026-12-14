package br.casal.gastos.cenario

import br.casal.gastos.mascot.MascotClipNames
import br.casal.gastos.mascot.PuppetPerfil
import br.casal.gastos.mascot.PuppetStates
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class LocomocaoPerfilTest {
    private val perfis = listOf(
        PuppetPerfil.of("quadrupede", null, true, 66f, 60f),
        PuppetPerfil.of("sentado", null, false, 40f, 36f),
        PuppetPerfil.of("bipede", "gingado", false, 40f, 36f),
        PuppetPerfil.of("bipede", "balanco", true, 40f, 36f),
        PuppetPerfil.of("slime", null, false, 0f, 0f),
        PuppetPerfil.of("serpente", null, true, 0f, 0f),
    )

    @Test fun velocidadeDeAndarVemDoPerfil() {
        for (p in perfis) {
            val lo = Locomocao(perfil0 = p)
            val x0 = lo.x
            val dur = PuppetStates.duration(MascotClipNames.WALK, p)
            var n = 0
            while (n < 60) { lo.atualizar(1f / 60f, 1f / 60f, MascotClipNames.WALK); n++ }
            assertEquals("${p.id}/${p.estilo}", Locomocao.velAndar(p), lo.velX, 1e-3f)
            assertEquals("${p.id}", Locomocao.velAndar(p) * 1f, lo.x - x0, 0.5f)
            assertTrue(dur > 0.3f)
        }
        // o piloto não muda: a velocidade da Locomocao padrão é a de sempre
        assertEquals(Locomocao.velAndar(), Locomocao.velAndar(PuppetPerfil.QUADRUPEDE), 1e-3f)
        assertTrue(Locomocao.velAndar(perfis[2]) < Locomocao.velAndar(perfis[3]))
    }

    @Test fun serpenteSempreFlutuaOsOutrosFicamNoChao() {
        val s = perfis[5]
        val lo = Locomocao(perfil0 = s)
        assertEquals(s.hoverAlt, lo.altitude, 0.01f)
        for (n in 0 until 120) lo.atualizar(1f / 60f, 1f / 60f, MascotClipNames.IDLE)
        assertEquals(s.hoverAlt, lo.altitude, 0.05f)
        assertTrue(s.hoverAlt > 10f)
        val q = Locomocao()
        for (n in 0 until 120) q.atualizar(1f / 60f, 1f / 60f, MascotClipNames.IDLE)
        assertEquals(0f, q.altitude, 0.01f)
    }

    @Test fun voarUsaAltitudeDoPerfil() {
        for (p in perfis.filter { it.voa }) {
            val lo = Locomocao(perfil0 = p)
            var mx = 0f
            for (n in 0 until 60 * 16) { lo.atualizar(1f / 60f, 1f / 60f, MascotClipNames.FLY); mx = maxOf(mx, lo.altitude) }
            assertTrue("${p.id} subiu $mx", mx > 100f)
            assertTrue("${p.id} teto", mx <= Locomocao.altVooMax(p) + 1f)
        }
    }
}
