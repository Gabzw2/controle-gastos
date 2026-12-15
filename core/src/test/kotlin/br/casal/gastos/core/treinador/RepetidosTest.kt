package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class RepetidosTest {
    @Test fun achaMesmoNomeNormalizadoEValor() {
        val g = Repetidos.grupos(
            listOf(
                ItemCasa("divida", "a", "Cartão Nubank", 100000),
                ItemCasa("divida", "b", "  cartao  NUBANK!", 100000),
                ItemCasa("divida", "c", "Cartão Nubank", 90000), // valor diferente
                ItemCasa("conta", "d", "Cartão Nubank", 100000), // outro tipo
                ItemCasa("meta", "e", "Viagem", 500000),
            ),
        )
        assertEquals(1, g.size)
        assertEquals(setOf("a", "b"), g.single().map { it.id }.toSet())
    }

    @Test fun semRepetidos() {
        assertTrue(Repetidos.grupos(listOf(ItemCasa("conta", "a", "Luz", 100), ItemCasa("conta", "b", "Água", 100))).isEmpty())
        assertTrue(Repetidos.grupos(listOf(ItemCasa("conta", "a", "!!", 100), ItemCasa("conta", "b", "??", 100))).isEmpty())
    }
}
