package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.YearMonth

class ContaPagaTest {
    private val dez = YearMonth.of(2026, 12)

    @Test fun formatosDoCampo() {
        assertEquals("2026-12", ContaPaga.marca(dez))
        assertEquals("2026-12|lancado", ContaPaga.marca(dez, jaLancado = true))
        assertEquals("2026-12|tx:abc", ContaPaga.marca(dez, txId = "abc"))
        assertEquals("abc", ContaPaga.txIdDe("2026-12|tx:abc"))
        assertNull(ContaPaga.txIdDe("2026-12"))
        assertNull(ContaPaga.mesDe(null))
        for (f in listOf("2026-12", "2026-12|lancado", "2026-12|tx:abc")) assertTrue(f, ContaPaga.pagaEm(f, dez))
        assertFalse(ContaPaga.pagaEm("2026-11|lancado", dez))
        assertFalse(ContaPaga.pagaEm(null, dez))
    }

    @Test fun semLancamentoSoQuandoNadaRepresentaOPagamento() {
        assertTrue(ContaPaga.semLancamento("2026-12", dez, emptySet()))
        assertFalse(ContaPaga.semLancamento("2026-12|lancado", dez, emptySet()))
        assertFalse(ContaPaga.semLancamento("2026-12|tx:abc", dez, setOf("abc")))
        assertTrue(ContaPaga.semLancamento("2026-12|tx:abc", dez, emptySet())) // lançamento apagado
        assertFalse(ContaPaga.semLancamento("2026-11", dez, emptySet()))
        assertFalse(ContaPaga.semLancamento(null, dez, emptySet()))
    }

    private fun escolha(hoje: LocalDate, dia: Int, paga: String? = null) = ContaPaga.mesParaPagar(hoje, dia, paga)
    private val jan = YearMonth.of(2027, 1)

    @Test fun naViradaValeOVencimentoMaisProximo() {
        assertEquals(EscolhaMes(dez, jan), escolha(LocalDate.of(2027, 1, 2), 28))
        assertEquals(EscolhaMes(jan, dez), escolha(LocalDate.of(2026, 12, 30), 5))
    }

    @Test fun mesJaPagoNaoConcorre() {
        assertEquals(jan, escolha(LocalDate.of(2027, 1, 2), 28, "2026-12|tx:a").mes)
        assertEquals(EscolhaMes(jan, null), escolha(LocalDate.of(2026, 12, 30), 5, "2026-12"))
    }

    @Test fun longeDaViradaNaoHaDuvida() {
        assertEquals(EscolhaMes(dez, null), escolha(LocalDate.of(2026, 12, 10), 28))
        assertEquals(EscolhaMes(dez, null), escolha(LocalDate.of(2026, 12, 15), 5))
    }

    @Test fun mesSeguintePagoQuitaTambemEste() {
        assertTrue(ContaPaga.quitada("2027-01|tx:a", dez))
        assertFalse(ContaPaga.quitada("2026-11", dez))
        assertTrue(ContaPaga.semLancamento("2027-01", dez, emptySet()))
    }

    @Test fun idDoLancamentoCabeNasRegras() {
        val uuid = "123e4567-e89b-12d3-a456-426614174000"
        assertEquals("conta-$uuid-2026-12", ContaPaga.lancamentoId(uuid, dez))
        assertTrue(ContaPaga.lancamentoId(uuid, dez).length <= 64)
        assertEquals("conta|$uuid|2026-12", ContaPaga.lancamentoChave(uuid, dez))
    }
}
