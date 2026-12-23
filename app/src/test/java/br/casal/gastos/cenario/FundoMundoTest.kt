package br.casal.gastos.cenario

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.max

class FundoMundoTest {
    private fun contraste(a: Float, b: Float) = (max(a, b) + 0.05f) / (minOf(a, b) + 0.05f)

    @Test
    fun `texto fica legivel sobre qualquer cor da cena`() {
        val tinta = luminancia(0xFF101918.toInt())
        for (r in 0..255 step 15) for (g in 0..255 step 15) for (b in 0..255 step 15) {
            val c = (0xFF shl 24) or (r shl 16) or (g shl 8) or b
            val esc = luminancia(limitarLuminancia(c, escuro = true))
            val cla = luminancia(limitarLuminancia(c, escuro = false))
            assertTrue("branco sobre $r,$g,$b", contraste(1f, esc) >= 4.5f)
            assertTrue("tinta sobre $r,$g,$b", contraste(cla, tinta) >= 4.5f)
        }
    }

    @Test
    fun `cor dentro do limite nao muda`() {
        val noite = 0xFF101040.toInt()
        assertEquals(noite, limitarLuminancia(noite, escuro = true))
        val neve = 0xFFE8F0FF.toInt()
        assertEquals(neve, limitarLuminancia(neve, escuro = false))
    }

    @Test
    fun `chao decide claro ou escuro`() {
        val ceuClaro = IntArray(90) { if (it < 60) 0xFFFFFFFF.toInt() else 0xFF103018.toInt() }
        assertFalse(chaoClaro(ceuClaro))
        assertTrue(chaoClaro(ceuClaro.reversedArray()))
    }

    @Test
    fun `desfoque mantem area lisa e espalha a borda`() {
        val liso = IntArray(20 * 10) { 0xFF406080.toInt() }
        desfocar(liso, 20, 10)
        assertTrue(liso.all { it == 0xFF406080.toInt() })
        val borda = IntArray(20 * 10) { if (it % 20 < 10) 0xFF000000.toInt() else 0xFFFFFFFF.toInt() }
        desfocar(borda, 20, 10)
        assertTrue((borda[10] and 255) in 1..254)
    }

    @Test
    fun `emenda acompanha a camera e o palco recolhido`() {
        // palco quadrado, câmera no chão: a cena termina na última linha do mundo
        assertEquals(Mundo.ALTURA, linhaDaEmenda(CameraCena.MAX_Y, 1080f, 1080f), 0.01f)
        // recolhido a 70%: corta 15% da janela embaixo
        assertEquals(Mundo.ALTURA - 0.15f * Mundo.JANELA, linhaDaEmenda(CameraCena.MAX_Y, 1080f, 756f), 0.01f)
        assertEquals(Mundo.JANELA, linhaDaEmenda(0f, 1080f, 1080f), 0.01f)
    }

    @Test
    fun `faixa desfocada nao cobre os pes`() {
        val s = 1080f / Mundo.JANELA
        assertEquals((Mundo.ALTURA - Mundo.Y_CHAO - 4f) * s, alturaFaixa(CameraCena.MAX_Y, 1080f, 1080f, 20f, 400f), 0.5f)
        assertEquals(20f, alturaFaixa(CameraCena.MAX_Y, 1080f, 756f, 20f, 400f), 0.01f)
        assertEquals(20f, alturaFaixa(0f, 1080f, 1080f, 20f, 400f), 0.01f)
    }

    @Test
    fun `particulas do fundo sao poucas e nunca vazias em todos os temas`() {
        for (tema in CenarioTemas.ids + TEMA_PADRAO) for (a in br.casal.gastos.core.cenario.Ambiente.entries) {
            val ems = emissoresDoFundo(CenarioCatalogo.def(tema, a), 400f)
            assertTrue("$tema/$a", ems.sumOf { it.n } in 4..18)
        }
    }
}
