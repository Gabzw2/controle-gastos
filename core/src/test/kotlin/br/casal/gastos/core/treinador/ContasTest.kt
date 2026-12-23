package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.YearMonth

class ContasTest {
    private fun c(id: String, dia: Int, paga: Boolean = false) = ContaReserva(id, id, 1000, dia, paga)

    @Test fun dia31EmFevereiroCaiNoUltimoDia() {
        assertEquals(LocalDate.of(2027, 2, 28), ContasCalc.vencimentoEm(YearMonth.of(2027, 2), 31))
        val r = ContasCalc.proximas(listOf(c("aluguel", 31)), LocalDate.of(2027, 2, 27))
        assertEquals(1, r.single().diasAte)
        assertEquals(LocalDate.of(2027, 2, 28), r.single().vencimento)
    }

    @Test fun janelaEOrdem() {
        val hoje = LocalDate.of(2026, 12, 15)
        val r = ContasCalc.proximas(listOf(c("b", 18), c("a", 15), c("x", 19), c("y", 10)), hoje)
        assertEquals(listOf("a" to 0, "b" to 3), r.map { it.id to it.diasAte })
    }

    @Test fun pagaNoMesNaoAparece() {
        assertTrue(ContasCalc.proximas(listOf(c("a", 16, paga = true)), LocalDate.of(2026, 12, 15)).isEmpty())
    }

    @Test fun proximoMesJaPagoNaoLembra() {
        val paga = c("net", 1, paga = true).copy(pagaNoProximo = true)
        assertTrue(ContasCalc.proximas(listOf(paga), LocalDate.of(2026, 12, 30)).isEmpty())
    }

    @Test fun viradaDoMesOlhaOProximo() {
        val r = ContasCalc.proximas(listOf(c("net", 1, paga = true)), LocalDate.of(2026, 12, 30))
        assertEquals(LocalDate.of(2027, 1, 1), r.single().vencimento)
        assertEquals(2, r.single().diasAte)
    }
}
