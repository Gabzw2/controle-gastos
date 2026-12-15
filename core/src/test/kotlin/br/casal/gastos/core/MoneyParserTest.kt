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
    @Test fun milharSemCentavos() = assertEquals(123400L, MoneyParser.parseCents("R$ 1.234"))
    @Test fun milharVariosGrupos() = assertEquals(123456700L, MoneyParser.parseCents("R$ 1.234.567"))
    @Test fun pontoDecimalSemVirgula() = assertEquals(123456L, MoneyParser.parseCents("R$1234.56"))
    @Test fun pontoDecimalUmDigito() = assertEquals(1250L, MoneyParser.parseCents("R$ 12.5"))
    @Test fun virgulaTresDigitosEhAmbiguoRejeita() = assertNull(MoneyParser.parseCents("R$ 1,234"))
    @Test fun americano() = assertEquals(123456L, MoneyParser.parseCents("R$ 1,234.56"))
    @Test fun gigantePassaDoLimite() {
        assertNull(MoneyParser.parseCents("R$ 10.000.000,01"))
        assertEquals(1_000_000_000L, MoneyParser.parseCents("R$ 10.000.000,00"))
        assertNull(MoneyParser.parseCents("R$ 99999999999999999999,00"))
        assertNull(MoneyParser.parseCents("R$ 9223372036854775807"))
    }
    @Test fun pulaInvalidoEPegaProximo() = assertEquals(2000L, MoneyParser.parseCents("R$ 1,234 ou R$ 20,00"))
    @Test fun findAll() = assertEquals(listOf(1000L, 2000L), MoneyParser.findAll("R$ 10,00 de R$ 20,00").map { it.cents })
    @Test fun format() {
        assertEquals("R$ 1.234,56", MoneyParser.formatBRL(123456))
        assertEquals("R$ 0,05", MoneyParser.formatBRL(5))
        assertEquals("R$ 1.234.567,00", MoneyParser.formatBRL(123456700))
        assertEquals("R$ 10,00", MoneyParser.formatBRL(1000))
    }
}
