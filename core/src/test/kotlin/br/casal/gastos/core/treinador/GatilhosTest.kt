package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.DayOfWeek
import java.time.LocalDateTime

class GatilhosTest {
    // 11/12/2026 é sexta; 15/12/2026 é terça
    private fun g(c: Long, dia: Int, hora: Int, cat: String, m: Motivo, conf: Boolean = true) =
        GastoMarcado(c, LocalDateTime.of(2026, 12, dia, hora, 0), cat, m, conf)

    private val exemplo = listOf(
        g(8000, 11, 21, "Alimentação", Motivo.IMPULSO),
        g(6000, 11, 22, "Alimentação", Motivo.IMPULSO),
        g(3000, 15, 10, "Compras", Motivo.IMPULSO),
        g(5000, 14, 9, "Mercado", Motivo.NECESSARIO),
        g(5000, 13, 9, "Mercado", Motivo.NECESSARIO),
        g(5000, 12, 9, "Saúde", Motivo.NECESSARIO),
        g(5000, 10, 9, "Moradia", Motivo.NECESSARIO),
    )

    @Test fun exemploDaSpec() {
        val r = GatilhosCalc.calcular(exemplo)
        assertEquals(17000, r.impulsoCents)
        assertEquals(37000, r.totalCents)
        assertEquals(45, r.pctImpulso)
        assertEquals(14000L, r.porDiaSemana[DayOfWeek.FRIDAY])
        assertEquals(14000L, r.porFaixa[FaixaHorario.NOITE])
        assertEquals("Alimentação" to 14000L, r.porCategoria.first())
        assertEquals(GatilhoPrincipal(DayOfWeek.FRIDAY, FaixaHorario.NOITE, "Alimentação"), r.principal)
        assertFalse(r.amostraSuficiente)
    }

    @Test fun horaNaoConfiavelFicaForaDePorFaixa() {
        val r = GatilhosCalc.calcular(listOf(
            g(8000, 11, 21, "Alimentação", Motivo.IMPULSO, conf = false),
            g(2000, 11, 9, "Alimentação", Motivo.IMPULSO),
        ))
        assertNull(r.porFaixa[FaixaHorario.NOITE])
        assertEquals(2000L, r.porFaixa[FaixaHorario.MANHA])
        // 2000 de 10000 = 20%: a faixa não aparece no principal
        assertNull(r.principal!!.faixa)
        assertEquals(DayOfWeek.FRIDAY, r.principal!!.dia)
    }

    @Test fun semImpulso() {
        val r = GatilhosCalc.calcular(exemplo.filter { it.motivo != Motivo.IMPULSO })
        assertEquals(0, r.impulsoCents)
        assertEquals(0, r.pctImpulso)
        assertNull(r.principal)
        assertTrue(r.porDiaSemana.isEmpty())
        assertFalse(r.amostraSuficiente)
    }

    @Test fun amostraSuficienteCom5() {
        val r = GatilhosCalc.calcular((1..5).map { g(1000, it, 12, "Lazer", Motivo.IMPULSO) })
        assertTrue(r.amostraSuficiente)
    }

    @Test fun horaConfiavel() {
        assertTrue(GatilhosCalc.horaConfiavel(true, 0, 100L * 3600_000))
        assertTrue(GatilhosCalc.horaConfiavel(false, 5L * 3600_000, 0))
        assertFalse(GatilhosCalc.horaConfiavel(false, 6L * 3600_000, 0))
    }

    @Test fun faixas() {
        assertEquals(FaixaHorario.MADRUGADA, FaixaHorario.de(5))
        assertEquals(FaixaHorario.MANHA, FaixaHorario.de(6))
        assertEquals(FaixaHorario.TARDE, FaixaHorario.de(17))
        assertEquals(FaixaHorario.NOITE, FaixaHorario.de(18))
    }
}
