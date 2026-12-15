package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Test

class SaudeTest {
    private val eps = 1e-9

    @Test fun exemploDaSpec() {
        val s = Saude.calcular(EntradaSaude(500000, 450000, 400000, 300000, 30000, 300000, 4, 3, 7))
        assertEquals(22.5, s.fluxo, eps)
        assertEquals(10.0, s.dividas, eps)
        assertEquals(1.5, s.reserva, eps)
        assertEquals(7.5, s.envelopes, eps)
        assertEquals(10.0, s.habito, eps)
        assertEquals(52, s.valor)
        assertEquals(FaixaSaude.EQUILIBRADO, s.faixa)
    }

    @Test fun tudoZerado() {
        val s = Saude.calcular(EntradaSaude(0, 0, 0, 0, 0, 0, 0, 0, 0))
        assertEquals(15.0, s.fluxo, eps)
        assertEquals(25.0, s.dividas, eps)
        assertEquals(0.0, s.reserva, eps)
        assertEquals(5.0, s.envelopes, eps)
        assertEquals(0.0, s.habito, eps)
        assertEquals(45, s.valor)
        assertEquals(FaixaSaude.CUIDANDO, s.faixa)
    }

    @Test fun semDividaVale25() {
        assertEquals(25.0, Saude.calcular(EntradaSaude(100, 50, 0, 0, 0, 0, 0, 0, 0)).dividas, eps)
    }

    @Test fun limitesDasPartes() {
        val gastouODobro = Saude.calcular(EntradaSaude(100000, 300000, 100000, 500000, 0, 0, 0, 0, 30))
        assertEquals(0.0, gastouODobro.fluxo, eps)
        assertEquals(5.0, gastouODobro.dividas, eps)
        assertEquals(20.0, gastouODobro.habito, eps)
        val sobrouTudo = Saude.calcular(EntradaSaude(100000, 0, 0, 0, 500, 100, 0, 0, 0))
        assertEquals(30.0, sobrouTudo.fluxo, eps)
        assertEquals(15.0, sobrouTudo.reserva, eps)
    }

    @Test fun faixas() {
        assertEquals(FaixaSaude.RECOMECANDO, Saude.faixa(24))
        assertEquals(FaixaSaude.CUIDANDO, Saude.faixa(25))
        assertEquals(FaixaSaude.CUIDANDO, Saude.faixa(49))
        assertEquals(FaixaSaude.EQUILIBRADO, Saude.faixa(50))
        assertEquals(FaixaSaude.EQUILIBRADO, Saude.faixa(74))
        assertEquals(FaixaSaude.FLORESCENDO, Saude.faixa(75))
    }

    @Test fun arredondaMeioParaCima() {
        // 15 + 25 + 5 + 20*1/14 = 46,43 => 46
        assertEquals(46, Saude.calcular(EntradaSaude(0, 0, 0, 0, 0, 0, 0, 0, 1)).valor)
        // 15 + 25 + 10*1/4 = 42,5 => 43
        assertEquals(43, Saude.calcular(EntradaSaude(0, 0, 0, 0, 0, 0, 4, 1, 0)).valor)
    }
}
