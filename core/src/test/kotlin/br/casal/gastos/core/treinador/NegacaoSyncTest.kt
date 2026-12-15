package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class NegacaoSyncTest {
    @Test fun versaoVelhaSoComRemotoMaisNovoOuIgual() {
        assertTrue(NegacaoSync.versaoVelha(true, 200, 100))
        assertTrue(NegacaoSync.versaoVelha(true, 100, 100))
        assertFalse(NegacaoSync.versaoVelha(true, 50, 100)) // remoto mais velho: negação é de esquema
        assertFalse(NegacaoSync.versaoVelha(false, null, 100))
        assertFalse(NegacaoSync.versaoVelha(true, null, 100))
    }

    @Test fun esperasDeReabertura() {
        assertEquals(60_000L, NegacaoSync.esperaReabrirMs(0))
        assertEquals(300_000L, NegacaoSync.esperaReabrirMs(1))
        assertEquals(900_000L, NegacaoSync.esperaReabrirMs(2))
        assertEquals(900_000L, NegacaoSync.esperaReabrirMs(10))
        assertEquals(60_000L, NegacaoSync.esperaReabrirMs(-1))
    }
}
