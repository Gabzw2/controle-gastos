package br.casal.gastos.core.cenario

import org.junit.Assert.*
import org.junit.Test
import java.time.*

class CenarioTest {
    private fun p(h: Int, m: Int = 0) = Periodo.de(LocalTime.of(h, m))

    @Test fun periodosPadrao() {
        assertEquals(Periodo.NOITE, p(0))
        assertEquals(Periodo.NOITE, p(5, 59))
        assertEquals(Periodo.DIA, p(6))
        assertEquals(Periodo.DIA, p(16, 59))
        assertEquals(Periodo.TARDE, p(17))
        assertEquals(Periodo.TARDE, p(18, 59))
        assertEquals(Periodo.NOITE, p(19))
        assertEquals(Periodo.NOITE, p(23, 59))
    }

    @Test fun faixasCustomizadas() {
        val f = FaixasDoDia(LocalTime.of(8, 0), LocalTime.of(15, 0), LocalTime.of(20, 0))
        assertEquals(Periodo.NOITE, Periodo.de(LocalTime.of(7, 59), f))
        assertEquals(Periodo.DIA, Periodo.de(LocalTime.of(8, 0), f))
        assertEquals(Periodo.TARDE, Periodo.de(LocalTime.of(19, 59), f))
    }

    @Test(expected = IllegalArgumentException::class) fun faixasForaDeOrdem() {
        FaixasDoDia(LocalTime.of(10, 0), LocalTime.of(9, 0), LocalTime.of(20, 0))
    }
}
