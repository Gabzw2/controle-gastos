package br.casal.gastos.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class ValorDigitadoTest {
    @Test fun formatosComuns() {
        assertEquals(123_456L, parseAmountCents("1.234,56"))
        assertEquals(123_456L, parseAmountCents("1234,56"))
        assertEquals(123_456L, parseAmountCents("1234.56"))
        assertEquals(1_230L, parseAmountCents("R$ 12,30"))
        assertEquals(4_590L, parseAmountCents("45,90"))
        assertEquals(1_234_00L, parseAmountCents("1.234"))
        assertEquals(1_200L, parseAmountCents("12"))
    }

    @Test fun invalidos() {
        assertNull(parseAmountCents(""))
        assertNull(parseAmountCents("R$ "))
        assertNull(parseAmountCents("abc"))
        assertNull(parseAmountCents("1,2,3"))
        assertNull(parseAmountCents("-5"))
        assertNull(parseAmountCents("1e5"))
        assertNull(parseAmountCents(","))
    }

    @Test fun limiteSemEstouro() {
        assertEquals(1_000_000_000L, parseAmountCents("10.000.000,00"))
        assertNull(parseAmountCents("10.000.000,01"))
        assertNull(parseAmountCents("99999999999999999999999999999"))
        assertNull(parseAmountCents("9".repeat(400) + ",99"))
    }

    @Test fun arredondaCentavosExtras() {
        assertEquals(123L, parseAmountCents("1,234"))
        assertEquals(124L, parseAmountCents("1,235"))
    }
}
