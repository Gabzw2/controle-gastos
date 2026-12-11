package br.casal.gastos.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class MoneyParserTest {
    @Test fun milhar() = assertEquals(123456L, MoneyParser.parseCents("R$ 1.234,56"))
    @Test fun semEspaco() = assertEquals(4590L, MoneyParser.parseCents("R$45,90"))
    @Test fun semCentavos() = assertEquals(1000L, MoneyParser.parseCents("R$ 10"))
    @Test fun negativo() = assertEquals(500L, MoneyParser.parseCents("-R$ 5,00"))
    @Test fun nbsp() = assertEquals(123456L, MoneyParser.parseCents("Total R$ 1.234,56 hoje"))
    @Test fun primeiroValor() = assertEquals(1000L, MoneyParser.parseCents("R$ 10,00 de R$ 20,00"))
    @Test fun umaCasa() = assertEquals(1050L, MoneyParser.parseCents("R$ 10,5"))
    @Test fun semValor() = assertNull(MoneyParser.parseCents("sem valor"))
    @Test fun format() {
        assertEquals("R$ 1.234,56", MoneyParser.formatBRL(123456))
        assertEquals("R$ 0,05", MoneyParser.formatBRL(5))
        assertEquals("R$ 1.234.567,00", MoneyParser.formatBRL(123456700))
        assertEquals("R$ 10,00", MoneyParser.formatBRL(1000))
    }
}
