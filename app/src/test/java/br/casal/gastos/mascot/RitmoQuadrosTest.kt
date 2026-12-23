package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class RitmoQuadrosTest {
    /** Quantos desenhos saem em 1 s de tela a [hz], com 3 telas (fundo, mascote, frente) perguntando em cada quadro. */
    private fun desenhosPorSegundo(hz: Int): Int {
        val r = RitmoQuadros()
        return (0 until hz).count { i ->
            val ns = 5_000_000_000L + i * 1_000_000_000L / hz
            val respostas = List(3) { r.desenhar(ns) }
            assertEquals("todos andam no mesmo quadro", 1, respostas.distinct().size)
            respostas.first()
        }
    }

    @Test
    fun telaDe120HzDesenhaPelaMetadeEAsOutrasNaoMudam() {
        assertEquals(60, desenhosPorSegundo(60))
        assertEquals(90, desenhosPorSegundo(90))
        assertEquals(60, desenhosPorSegundo(120))
    }

    @Test
    fun relogioQueVoltaNaoTravaODesenho() {
        val r = RitmoQuadros()
        assertTrue(r.desenhar(9_000_000_000L))
        assertTrue(r.desenhar(1_000_000_000L))
    }
}
