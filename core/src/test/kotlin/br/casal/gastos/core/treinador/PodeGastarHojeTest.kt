package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Test
import java.time.LocalDate

class PodeGastarHojeTest {
    private val dia15 = LocalDate.of(2026, 12, 15)

    private fun e(
        hoje: LocalDate = dia15, renda: Long = 500000, ganhos: Long = 0, gastos: Long = 320000, gastosHoje: Long = 2000,
        guardado: Long = 0, reservado: Long = 100000,
    ) = PodeGastarHoje.calcular(EntradaPodeGastar(hoje, renda, ganhos, gastos, gastosHoje, guardado, reservado))

    @Test fun exemploDaSpec() {
        val p = e()
        assertEquals(80000, p.disponivelMesCents)
        assertEquals(17, p.diasRestantes)
        assertEquals(4823, p.porDiaCents)
        assertEquals(2823, p.hojeCents)
        assertEquals(5000, p.amanhaCents)
        assertEquals(EstadoPodeGastar.FOLGA, p.estado)
    }

    @Test fun ultimoDiaDoMes() {
        val p = e(hoje = LocalDate.of(2026, 12, 31), gastosHoje = 0)
        assertEquals(1, p.diasRestantes)
        assertEquals(80000, p.porDiaCents)
        assertEquals(80000, p.hojeCents)
        // amanhã já é janeiro: renda configurada / 31 dias (não o disponível de dezembro inteiro)
        assertEquals(500000L / 31, p.amanhaCents)
    }

    @Test fun ultimoDiaSemRendaConfiguradaOmiteAmanha() {
        val p = e(hoje = LocalDate.of(2026, 11, 30), renda = 0, ganhos = 500000, gastosHoje = 0)
        assertEquals(1, p.diasRestantes)
        assertEquals(0, p.amanhaCents)
    }

    @Test fun penultimoDiaContinuaDividindoODisponivel() {
        val p = e(hoje = LocalDate.of(2026, 12, 30), gastosHoje = 0)
        assertEquals(80000, p.amanhaCents)
    }

    @Test fun disponivelNegativoZeraSemNumeroNegativo() {
        val p = e(gastos = 450000, gastosHoje = 3000)
        assertEquals(-50000, p.disponivelMesCents)
        assertEquals(0, p.hojeCents)
        assertEquals(0, p.amanhaCents)
        assertEquals(0, p.porDiaCents)
        assertEquals(EstadoPodeGastar.ZERADO, p.estado)
    }

    @Test fun semRendaUsaGanhos() {
        val p = e(renda = 0, ganhos = 500000)
        assertEquals(80000, p.disponivelMesCents)
        assertEquals(2823, p.hojeCents)
    }

    @Test fun rendaMaiorEntreConfiguradaEGanhos() {
        assertEquals(180000, e(renda = 500000, ganhos = 600000).disponivelMesCents)
    }

    @Test fun gastoDeHojeAcimaDoDiaNuncaNegativo() {
        val p = e(gastosHoje = 10000, gastos = 328000)
        // disponível 72000; porDia = 82000/17 = 4823; hoje = max(0, 4823 - 10000)
        assertEquals(4823, p.porDiaCents)
        assertEquals(0, p.hojeCents)
        assertEquals(EstadoPodeGastar.ZERADO, p.estado)
    }

    @Test fun justoAbaixoDe20Reais() {
        val p = e(reservado = 150000, gastosHoje = 0) // disponível 30000 / 17 = 1764
        assertEquals(1764, p.porDiaCents)
        assertEquals(EstadoPodeGastar.JUSTO, p.estado)
    }

    @Test fun semDados() {
        assertEquals(EstadoPodeGastar.SEM_DADOS, e(renda = 0, gastos = 0, gastosHoje = 0, reservado = 0).estado)
    }

    @Test fun reservadoSoDoQueFalta() {
        val contas = listOf(ContaReserva("a", "Luz", 20000, 10, pagaNoMes = true), ContaReserva("b", "Aluguel", 150000, 5, pagaNoMes = false))
        val dividas = listOf(DividaReserva(10000, 20000, 25000), DividaReserva(15000, 0, 20000))
        val metas = listOf(MetaReserva(30000, 10000), MetaReserva(5000, 8000))
        // contas: 150000; dívidas: 5000 + 0; metas: 20000 + 0
        assertEquals(175000, PodeGastarHoje.reservado(contas, dividas, metas))
    }
}
