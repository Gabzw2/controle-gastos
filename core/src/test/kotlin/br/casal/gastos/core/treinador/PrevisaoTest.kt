package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import java.time.LocalDate

class PrevisaoTest {
    @Test fun exemploDaSpec() {
        val p = PrevisaoMes.calcular(LocalDate.of(2026, 12, 15), 500000, 320000, 120000, 100000)!!
        assertEquals(13333, p.ritmoDiarioCents)
        assertEquals(633328, p.gastoPrevistoCents)
        assertEquals(-133328, p.saldoPrevistoCents)
    }

    @Test fun nullAntesDoDia5() {
        assertNull(PrevisaoMes.calcular(LocalDate.of(2026, 12, 4), 1, 1, 0, 0))
        assertEquals(0, PrevisaoMes.calcular(LocalDate.of(2026, 12, 5), 0, 0, 0, 0)!!.gastoPrevistoCents)
    }

    @Test fun ultimoDiaSoSomaOReservado() {
        val p = PrevisaoMes.calcular(LocalDate.of(2026, 12, 31), 100000, 62000, 0, 5000)!!
        assertEquals(2000, p.ritmoDiarioCents)
        assertEquals(67000, p.gastoPrevistoCents)
        assertEquals(33000, p.saldoPrevistoCents)
    }
}
