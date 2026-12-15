package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate

class SequenciaTest {
    // semana de 14 (segunda) a 20/12/2026 (domingo)
    private fun d(dia: Int, mes: Int = 12) = LocalDate.of(2026, mes, dia)
    private val F = TipoDia.FEITO
    private val C = TipoDia.CONGELADO

    @Test fun quintaVaziaHojeSextaSemCheckin() {
        val dias = mapOf(d(14) to F, d(15) to F, d(16) to F)
        val s = Sequencia.calcular(dias, d(18))
        assertEquals(3, s.atual)
        assertEquals(listOf(d(17)), s.congelarAgora)
        assertFalse(s.congelamentoDisponivel)
        assertFalse(s.feitoHoje)
        val depois = Sequencia.calcular(dias + (d(18) to F), d(18))
        assertEquals(4, depois.atual)
        assertTrue(depois.feitoHoje)
    }

    @Test fun quintaESextaVaziasHojeSabado() {
        val dias = mapOf(d(14) to F, d(15) to F, d(16) to F)
        val s = Sequencia.calcular(dias, d(19))
        assertEquals(0, s.atual)
        assertTrue(s.congelarAgora.isEmpty())
        val depois = Sequencia.calcular(dias + (d(19) to F), d(19))
        assertEquals(1, depois.atual)
        assertTrue(depois.congelarAgora.isEmpty())
    }

    @Test fun domingoESegundaVaziosCongelamOsDois() {
        // sábado 12 feito, domingo 13 vazio (semana 7-13), segunda 14 vazia (semana 14-20), hoje terça 15 feito
        val dias = mapOf(d(11) to F, d(12) to F, d(15) to F)
        val s = Sequencia.calcular(dias, d(15))
        assertEquals(3, s.atual)
        assertEquals(listOf(d(13), d(14)), s.congelarAgora)
        assertFalse(s.congelamentoDisponivel)
    }

    @Test fun hojeFeito() {
        val s = Sequencia.calcular(mapOf(d(14) to F, d(15) to F), d(15))
        assertEquals(2, s.atual)
        assertTrue(s.feitoHoje)
        assertTrue(s.congelamentoDisponivel)
        assertTrue(s.congelarAgora.isEmpty())
    }

    @Test fun congeladoGravadoNaoSomaNemQuebra() {
        val s = Sequencia.calcular(mapOf(d(14) to F, d(15) to C, d(16) to F), d(16))
        assertEquals(2, s.atual)
        assertFalse(s.congelamentoDisponivel)
    }

    @Test fun recordeDoHistorico() {
        val dias = (1..5).associate { d(it) to F } + mapOf(d(10) to F, d(11) to F)
        val s = Sequencia.calcular(dias, d(11))
        assertEquals(2, s.atual)
        assertEquals(5, s.recorde)
    }

    @Test fun segundoBuracoNaMesmaSemanaQuebra() {
        // 14 feito, 15 vazio, 16 feito, 17 vazio, hoje 18 feito
        val dias = mapOf(d(14) to F, d(16) to F, d(18) to F)
        val s = Sequencia.calcular(dias, d(18))
        assertEquals(2, s.atual)
        assertEquals(listOf(d(17)), s.congelarAgora)
    }

    @Test fun nuncaCongelaHoje() {
        val s = Sequencia.calcular(mapOf(d(14) to F), d(15))
        assertEquals(1, s.atual)
        assertTrue(s.congelarAgora.isEmpty())
        assertFalse(d(15) in s.congelarAgora)
    }

    @Test fun buracoSemFeitoAntesNaoCongela() {
        val s = Sequencia.calcular(mapOf(d(18) to F), d(18))
        assertEquals(1, s.atual)
        assertTrue(s.congelarAgora.isEmpty())
    }

    @Test fun mapaVazio() {
        val s = Sequencia.calcular(emptyMap(), d(15))
        assertEquals(EstadoSequencia(0, 0, false, true, emptyList()), s)
    }
}
