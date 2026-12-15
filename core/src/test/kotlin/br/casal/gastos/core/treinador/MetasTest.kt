package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class MetasTest {
    @Test fun progresso() {
        val p = MetasCalc.progresso("m", "Viagem", false, 10000, 2600, 1000)
        assertEquals(26, p.pct)
        assertEquals(7400, p.faltaCents)
        assertEquals(8, p.mesesPrevistos) // ceil(7400/1000)
        assertEquals(25, p.marco)
    }

    @Test fun semAporteSemPrevisao() = assertNull(MetasCalc.progresso("m", "x", false, 10000, 0, 0).mesesPrevistos)

    @Test fun pctLimitadoA100() {
        val p = MetasCalc.progresso("m", "x", true, 10000, 15000, 1000)
        assertEquals(100, p.pct)
        assertEquals(0, p.faltaCents)
        assertEquals(0, p.mesesPrevistos)
        assertEquals(100, p.marco)
    }

    @Test fun marcoCruzado() {
        assertEquals(25, MetasCalc.marcoCruzado(2000, 2600, 10000))
        assertEquals(100, MetasCalc.marcoCruzado(2000, 10000, 10000)) // pula vários: devolve o maior
        assertNull(MetasCalc.marcoCruzado(2600, 2700, 10000))
        assertNull(MetasCalc.marcoCruzado(5000, 2000, 10000)) // retirada
        assertNull(MetasCalc.marcoCruzado(0, 100, 0))
        assertEquals(50, MetasCalc.marcoCruzado(4999, 5000, 10000))
    }

    @Test fun reservaSugerida() = assertEquals(900000, MetasCalc.reservaSugerida(300000))

    @Test fun retiradaLimitadaAoGuardado() {
        assertEquals(3000L, MetasCalc.retiradaPermitida(3000, 5000))
        assertEquals(2000L, MetasCalc.retiradaPermitida(3000, 2000))
        assertEquals(0L, MetasCalc.retiradaPermitida(0, 2000))
        assertEquals(0L, MetasCalc.retiradaPermitida(-100, 2000))
    }

    @Test fun desfazerDepositoReabreMetaConcluida() {
        assertNull(MetasCalc.concluidaEm(111L, 9000, 10000, 999L))
        assertEquals(111L, MetasCalc.concluidaEm(111L, 10000, 10000, 999L))
        assertEquals(999L, MetasCalc.concluidaEm(null, 12000, 10000, 999L))
        assertNull(MetasCalc.concluidaEm(null, 500, 0, 999L))
    }

    @Test fun mediaDivideSoPelosMesesComDados() {
        val nov = java.time.YearMonth.of(2026, 11)
        val out = java.time.YearMonth.of(2026, 10)
        // começou em novembro: só 1 mês com dados (não divide por 3)
        val m = MediaGastos.calcular(listOf(Triple(nov, "Mercado", 90000L), Triple(nov, "Lazer", 30000L)), 1)
        assertEquals(120000L, m.mensalCents)
        assertEquals(90000L, m.porCategoria["Mercado"])
        val dois = MediaGastos.calcular(listOf(Triple(nov, "Mercado", 90000L), Triple(out, "Mercado", 30000L)), 2)
        assertEquals(60000L, dois.mensalCents)
        // mês só com ganhos também conta como mês com dados
        assertEquals(30000L, MediaGastos.calcular(listOf(Triple(nov, "Mercado", 90000L)), 3).mensalCents)
        assertEquals(0L, MediaGastos.calcular(emptyList(), 0).mensalCents)
    }
}
