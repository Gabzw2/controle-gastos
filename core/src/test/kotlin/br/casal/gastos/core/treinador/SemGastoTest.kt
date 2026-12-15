package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate

class SemGastoTest {
    private fun d(dia: Int) = LocalDate.of(2026, 12, dia)

    @Test fun contaDiasEncerradosDesdeOPrimeiroUso() {
        // primeiro uso dia 10; hoje 15: dias 10..14 contam. Gastos nos dias 10 e 12.
        val gastos = mapOf(d(10) to 500L, d(12) to 1000L, d(15) to 0L)
        val r = SemGasto.contar(gastos, d(10), d(15))
        assertEquals(3, r.noMes) // 11, 13, 14
        assertEquals(2, r.seguidos) // 14, 13
        assertTrue(r.ontem)
    }

    @Test fun hojeNuncaConta() {
        val r = SemGasto.contar(emptyMap(), d(15), d(15))
        assertEquals(DiasSemGasto(0, 0, false), r)
    }

    @Test fun ontemComGasto() {
        val r = SemGasto.contar(mapOf(d(14) to 100L), d(1), d(15))
        assertFalse(r.ontem)
        assertEquals(0, r.seguidos)
        assertEquals(13, r.noMes)
    }

    @Test fun seguidosAtravessamOMesMasNoMesNao() {
        val r = SemGasto.contar(emptyMap(), LocalDate.of(2026, 11, 28), d(3))
        assertEquals(2, r.noMes)
        assertEquals(5, r.seguidos) // 28, 29, 30/11, 1 e 2/12
    }

    @Test fun categoriasFixas() = assertTrue("Dívidas" in SemGasto.CATEGORIAS_FIXAS && "Mercado" !in SemGasto.CATEGORIAS_FIXAS)
}
