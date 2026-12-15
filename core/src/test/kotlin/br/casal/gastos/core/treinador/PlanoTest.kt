package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.YearMonth

class PlanoTest {
    private val inicio = YearMonth.of(2027, 1)
    private val a = DividaPlano("A", "Cartão", 100000, 200, 10000)
    private val b = DividaPlano("B", "Cheque", 300000, 800, 15000)

    @Test fun bolaDeNeve() {
        val p = Plano.simular(listOf(a, b), 20000, Estrategia.BOLA_DE_NEVE, inicio)
        assertEquals(listOf("A", "B"), p.ordem)
        val m1 = p.meses[0]
        assertEquals(mapOf("A" to 30000L, "B" to 15000L), m1.pagamentos)
        assertEquals(26000, m1.jurosCents)
        assertEquals(72000 + 309000L, m1.saldoTotalCents)
        assertEquals(YearMonth.of(2027, 4), p.quitacaoPorDivida["A"])
        assertEquals(16, p.meses.size)
        assertEquals(YearMonth.of(2028, 4), p.quitacaoTotal)
        assertEquals(284811, p.totalJurosCents)
        assertEquals(684811, p.totalPagoCents)
        assertEquals(9811L, p.meses.last().pagamentos.values.sum())
        assertTrue(p.viavel)
        assertNull(p.travada)
    }

    @Test fun avalanche() {
        val p = Plano.simular(listOf(a, b), 20000, Estrategia.AVALANCHE, inicio)
        assertEquals(listOf("B", "A"), p.ordem)
        assertEquals(mapOf("A" to 10000L, "B" to 35000L), p.meses[0].pagamentos)
        assertEquals(92000 + 289000L, p.meses[0].saldoTotalCents)
        assertEquals(YearMonth.of(2027, 12), p.quitacaoPorDivida["A"])
        assertEquals(YearMonth.of(2028, 3), p.quitacaoPorDivida["B"])
        assertEquals(15, p.meses.size)
        assertEquals(YearMonth.of(2028, 3), p.quitacaoTotal)
        assertEquals(234672, p.totalJurosCents)
        assertEquals(634672, p.totalPagoCents)
    }

    @Test fun comparar() {
        val (neve, aval) = Plano.comparar(listOf(a, b), 20000, inicio)
        assertEquals(284811 - 234672L, neve.totalJurosCents - aval.totalJurosCents)
    }

    @Test fun zeroJuros() {
        val d = DividaPlano("X", "Amigo", 120000, 0, 30000)
        val p = Plano.simular(listOf(d), 0, Estrategia.BOLA_DE_NEVE, inicio)
        assertEquals(4, p.meses.size)
        assertEquals(0, p.totalJurosCents)
        assertEquals(3, Plano.simular(listOf(d), 10000, Estrategia.BOLA_DE_NEVE, inicio).meses.size)
    }

    @Test fun inviavel() {
        val d = DividaPlano("X", "Rotativo", 500000, 1400, 50000)
        val p = Plano.simular(listOf(d), 0, Estrategia.BOLA_DE_NEVE, inicio)
        assertFalse(p.viavel)
        assertEquals("X", p.travada)
        assertNull(p.quitacaoTotal)
    }

    @Test fun listaVaziaESaldoZero() {
        val p = Plano.simular(emptyList(), 10000, Estrategia.AVALANCHE, inicio)
        assertTrue(p.viavel)
        assertTrue(p.meses.isEmpty())
        val q = Plano.simular(listOf(DividaPlano("Z", "z", 0, 500, 1000), a), 0, Estrategia.BOLA_DE_NEVE, inicio)
        assertEquals(listOf("A"), q.ordem)
    }

    @Test fun transbordoNoMesDaQuitacao() {
        // A: 15000 sem juros, mín 10000; B: 100000 sem juros, mín 10000; extra 10000 => orçamento 30000
        val x = DividaPlano("A", "a", 15000, 0, 10000)
        val y = DividaPlano("B", "b", 100000, 0, 10000)
        val p = Plano.simular(listOf(x, y), 10000, Estrategia.BOLA_DE_NEVE, inicio)
        assertEquals(mapOf("A" to 15000L, "B" to 15000L), p.meses[0].pagamentos)
        assertEquals(listOf("A"), p.meses[0].quitadas)
        // a mínima de A, liberada, rola para B: 30000 por mês
        assertEquals(30000L, p.meses[1].pagamentos["B"])
    }

    @Test fun empateDeOrdem() {
        val x = DividaPlano("b", "b", 50000, 300, 1000)
        val y = DividaPlano("a", "a", 50000, 300, 1000)
        val z = DividaPlano("c", "c", 50000, 500, 1000)
        assertEquals(listOf("c", "a", "b"), Plano.ordenar(listOf(x, y, z), Estrategia.BOLA_DE_NEVE).map { it.id })
        assertEquals(listOf("c", "a", "b"), Plano.ordenar(listOf(x, y, z), Estrategia.AVALANCHE).map { it.id })
        val w = DividaPlano("d", "d", 10000, 100, 1000)
        assertEquals(listOf("c", "a", "b", "d"), Plano.ordenar(listOf(x, y, z, w), Estrategia.AVALANCHE).map { it.id })
        assertEquals("d", Plano.ordenar(listOf(x, y, z, w), Estrategia.BOLA_DE_NEVE).first().id)
    }

    @Test fun saldoAtualIgnoraPagamentoAnteriorABase() {
        val s = Plano.saldoAtual(100000, 1000L, listOf(500L to 20000L, 1000L to 5000L, 1500L to 30000L))
        assertEquals(70000, s)
        assertEquals(0, Plano.saldoAtual(10000, 0L, listOf(1L to 20000L)))
    }

    // ---------- pagamento x saldo base (cadastrou às 15h e pagou no mesmo dia)

    private val sp = java.time.ZoneId.of("America/Sao_Paulo")
    private fun msSp(d: Int, h: Int, m: Int = 0) =
        java.time.LocalDateTime.of(2026, 12, d, h, m).atZone(sp).toInstant().toEpochMilli()

    @Test fun pagamentoDeHojeNoDiaDoCadastroDescontaEQuita() {
        val base = msSp(15, 15)
        val agora = msSp(15, 15, 5)
        val quando = Plano.instantePagamento(java.time.LocalDate.of(2026, 12, 15), agora, base, sp)
        assertEquals(agora, quando)
        assertFalse(Plano.pagamentoJaNoSaldo(java.time.LocalDate.of(2026, 12, 15), base, sp))
        assertEquals(20000, Plano.saldoAtual(50000, base, listOf(quando to 30000L)))
        // pagou o resto: saldo zero => quitação dispara
        val saldo = Plano.saldoAtual(50000, base, listOf(quando to 30000L, quando + 1000 to 20000L))
        assertEquals(0, saldo)
        assertEquals(agora, Plano.quitadaEm(null, saldo, agora))
    }

    @Test fun pagamentoDeHojeLogoDepoisDoCadastroNoMesmoMilissegundoAindaDesconta() {
        val base = msSp(15, 15)
        val quando = Plano.instantePagamento(java.time.LocalDate.of(2026, 12, 15), base, base, sp)
        assertTrue(quando > base)
        assertEquals(0, Plano.saldoAtual(10000, base, listOf(quando to 10000L)))
    }

    @Test fun pagamentoNoDiaDaBaseMasLancadoDepoisFicaDepoisDaBase() {
        val base = msSp(10, 15) // cadastrou dia 10 às 15h
        val quando = Plano.instantePagamento(java.time.LocalDate.of(2026, 12, 10), msSp(15, 9), base, sp)
        assertTrue(quando > base)
        assertEquals(5000, Plano.saldoAtual(10000, base, listOf(quando to 5000L)))
        // dia seguinte à base: meio-dia
        assertEquals(msSp(11, 12), Plano.instantePagamento(java.time.LocalDate.of(2026, 12, 11), msSp(15, 9), base, sp))
    }

    @Test fun pagamentoAnteriorABaseJaEstaNoSaldo() {
        val base = msSp(10, 15)
        val dia = java.time.LocalDate.of(2026, 12, 5)
        assertTrue(Plano.pagamentoJaNoSaldo(dia, base, sp))
        val quando = Plano.instantePagamento(dia, msSp(15, 9), base, sp)
        assertEquals(10000, Plano.saldoAtual(10000, base, listOf(quando to 5000L))) // não desconta de novo
    }

    @Test fun quitadaEmReabreQuandoOSaldoVolta() {
        assertNull(Plano.quitadaEm(123L, 500, 999L))
        assertEquals(123L, Plano.quitadaEm(123L, 0, 999L))
        assertEquals(999L, Plano.quitadaEm(null, 0, 999L))
    }

    @Test fun semParcelaNemExtraNaoMontaPlano() {
        val p = Plano.simular(listOf(DividaPlano("a", "a", 50000, 0, 0)), 0, Estrategia.BOLA_DE_NEVE, java.time.YearMonth.of(2026, 12))
        assertTrue(p.semOrcamento)
        assertFalse(p.viavel)
        assertTrue(p.meses.isEmpty())
        val comExtra = Plano.simular(listOf(DividaPlano("a", "a", 50000, 0, 0)), 10000, Estrategia.BOLA_DE_NEVE, java.time.YearMonth.of(2026, 12))
        assertFalse(comExtra.semOrcamento)
        assertTrue(comExtra.viavel)
        assertEquals(5, comExtra.meses.size)
    }
}
