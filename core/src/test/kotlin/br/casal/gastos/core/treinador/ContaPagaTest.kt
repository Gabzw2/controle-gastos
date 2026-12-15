package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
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
}
