package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.YearMonth

class EnvelopesTest {
    private val hoje = LocalDate.of(2026, 12, 15)
    private val mes = YearMonth.of(2026, 12)

    private fun um(gasto: Long, limite: Long = 80000) =
        Envelopes.avaliar(mapOf("Mercado" to limite), mapOf("Mercado" to gasto), hoje).single()

    @Test fun faixas79_80_100() {
        assertEquals(NivelEnvelope.ATENCAO_80, um(64000).nivel)
        assertEquals(80, um(64000).pct)
        assertEquals(NivelEnvelope.OK, um(63999).nivel)
        assertEquals(79, um(63999).pct)
        assertEquals(NivelEnvelope.CHEIO_100, um(80000).nivel)
    }

    @Test fun restanteEPorDia() {
        val s = um(64000)
        assertEquals(16000, s.restanteCents)
        assertEquals(16000 / 17L, s.porDiaCents)
        assertEquals(0, um(90000).porDiaCents)
        assertEquals(-10000, um(90000).restanteCents)
    }

    @Test fun limiteZeroIgnorado() {
        assertTrue(Envelopes.avaliar(mapOf("Lazer" to 0L, "Pets" to -5L), mapOf("Lazer" to 100L), hoje).isEmpty())
    }

    @Test fun avisoUnico() {
        val st = listOf(um(64000))
        val avisos = Envelopes.avisosNovos(st, mes, emptySet())
        assertEquals(listOf(AvisoEnvelope("2026-12|Mercado|80", "Mercado", NivelEnvelope.ATENCAO_80)), avisos)
        assertTrue(Envelopes.avisosNovos(st, mes, avisos.map { it.chave }.toSet()).isEmpty())
        assertTrue(Envelopes.avisosNovos(listOf(um(1000)), mes, emptySet()).isEmpty())
    }

    @Test fun saltoDiretoPara100() {
        val avisos = Envelopes.avisosNovos(listOf(um(85000)), mes, emptySet())
        assertEquals(listOf("2026-12|Mercado|100"), avisos.map { it.chave })
        // já tinha o de 80: agora vem o de 100
        assertEquals(1, Envelopes.avisosNovos(listOf(um(85000)), mes, setOf("2026-12|Mercado|80")).size)
    }

    @Test fun chavesDeOutrosMesesSaoLimpas() {
        val k = Envelopes.chavesDoMes(setOf("2026-11|Mercado|80", "2026-12|Lazer|100"), mes)
        assertEquals(setOf("2026-12|Lazer|100"), k)
    }

    @Test fun sobras() {
        val st = Envelopes.avaliar(mapOf("Mercado" to 80000L, "Lazer" to 20000L), mapOf("Mercado" to 70000L, "Lazer" to 25000L), LocalDate.of(2026, 11, 30))
        assertEquals(listOf("Mercado" to 10000L), Envelopes.sobras(st))
    }
}
