package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class RotaExternaTest {
    private val conhecidas = setOf("treinador", "dividas", "metas")
    private val id = "123e4567-e89b-12d3-a456-426614174000"

    @Test fun aceitaRotaConhecidaEDividaComUuid() {
        assertEquals("metas" to null, RotaExterna.validar("metas", conhecidas))
        assertEquals("divida" to id, RotaExterna.validar("divida:$id", conhecidas))
    }

    @Test fun recusaRotaDesconhecidaOuMalFormada() {
        assertNull(RotaExterna.validar(null, conhecidas))
        assertNull(RotaExterna.validar("edit?id=x", conhecidas))
        assertNull(RotaExterna.validar("settings", conhecidas))
        assertNull(RotaExterna.validar("divida:abc", conhecidas))
        assertNull(RotaExterna.validar("divida:../../x", conhecidas))
        assertNull(RotaExterna.validar("divida:$id&x=1", conhecidas))
        assertNull(RotaExterna.validar("METAS", conhecidas))
        assertFalse(RotaExterna.formatoOk("a".repeat(100)))
        assertTrue(RotaExterna.idValido(id))
        assertFalse(RotaExterna.idValido("$id/"))
    }
}
