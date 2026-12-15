package br.casal.gastos.ui

import br.casal.gastos.ui.screens.limitesDoMes
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.YearMonth
import java.time.ZoneId

class LimitesDoMesTest {
    private val sp = ZoneId.of("America/Sao_Paulo")

    @Test fun mesesConsecutivosNaoSeSobrepoem() {
        val (iniJan, fimJan) = limitesDoMes(YearMonth.of(2026, 1), sp)
        val (iniFev, _) = limitesDoMes(YearMonth.of(2026, 2), sp)
        assertEquals(iniFev - 1, fimJan)
        assertTrue(iniJan < fimJan)
    }

    @Test fun usaOFusoInformado() {
        val (iniSp, _) = limitesDoMes(YearMonth.of(2026, 3), sp)
        val (iniUtc, _) = limitesDoMes(YearMonth.of(2026, 3), ZoneId.of("UTC"))
        assertEquals(3 * 3_600_000L, iniSp - iniUtc)
    }
}
