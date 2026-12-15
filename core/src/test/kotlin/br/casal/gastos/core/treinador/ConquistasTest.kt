package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ConquistasTest {
    private val zero = FatosConquista(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)

    private fun so(f: FatosConquista) = Conquistas.avaliar(f)

    @Test fun nadaComFatosZerados() = assertTrue(so(zero).isEmpty())

    @Test fun cadaCondicao() {
        assertEquals(setOf(Conquista.PRIMEIRO_PASSO), so(zero.copy(checkins = 1)))
        assertEquals(setOf(Conquista.TRES_DIAS), so(zero.copy(recordeSequencia = 3)))
        assertEquals(setOf(Conquista.TRES_DIAS, Conquista.SEMANA_CHEIA), so(zero.copy(recordeSequencia = 7)))
        assertEquals(setOf(Conquista.TRES_DIAS, Conquista.SEMANA_CHEIA, Conquista.MES_FIRME), so(zero.copy(recordeSequencia = 30)))
        assertEquals(setOf(Conquista.CORAGEM), so(zero.copy(dividasCadastradas = 1, dividasAtivas = 1)))
        assertEquals(setOf(Conquista.PRIMEIRO_PAGAMENTO), so(zero.copy(pagamentos = 1, dividasAtivas = 1)))
        assertEquals(setOf(Conquista.DIVIDA_QUITADA), so(zero.copy(dividasQuitadas = 1, dividasAtivas = 1)))
        assertEquals(setOf(Conquista.DIVIDA_QUITADA, Conquista.LIVRE), so(zero.copy(dividasQuitadas = 1, dividasAtivas = 0)))
        assertEquals(setOf(Conquista.RESERVA_25), so(zero.copy(reservaPct = 25)))
        assertEquals(emptySet<Conquista>(), so(zero.copy(reservaPct = 24)))
        assertEquals(setOf(Conquista.RESERVA_25, Conquista.RESERVA_CHEIA), so(zero.copy(reservaPct = 100)))
        assertEquals(setOf(Conquista.META_CUMPRIDA), so(zero.copy(metasConcluidas = 1)))
        assertEquals(setOf(Conquista.DENTRO_DO_LIMITE), so(zero.copy(mesesDentroDosLimites = 1)))
        assertEquals(setOf(Conquista.TRES_SEM_GASTO), so(zero.copy(diasSemGasto = 3)))
        assertEquals(emptySet<Conquista>(), so(zero.copy(diasSemGasto = 2)))
        assertEquals(setOf(Conquista.ESPEROU_24H), so(zero.copy(desejosEsperados = 1)))
        assertEquals(setOf(Conquista.PRIMEIRO_PRINT), so(zero.copy(printsLidos = 1)))
        assertEquals(setOf(Conquista.SE_CONHECENDO), so(zero.copy(motivosRespondidos = 10)))
        assertEquals(emptySet<Conquista>(), so(zero.copy(motivosRespondidos = 9)))
    }

    @Test fun liberadasComLegado() {
        val l = Conquistas.liberadas(setOf("PRIMEIRO_PASSO", "TRES_SEM_GASTO", "INEXISTENTE"), setOf("moldura:escudo"))
        assertEquals(setOf("moldura:broto", "moldura:escudo"), l)
    }

    @Test fun skinsEEstacoesNuncaTemCadeado() {
        assertNull(Conquistas.bloqueio("skin:gato_cosmico"))
        assertNull(Conquistas.bloqueio("estacao:INVERNO"))
        assertTrue(Conquistas.estaLiberado("skin:dragao_cosmico", emptySet(), emptySet()))
        assertTrue(Conquista.entries.none { it.recompensa?.startsWith("skin:") == true || it.recompensa?.startsWith("estacao:") == true })
    }

    @Test fun extrasNovosTemCadeadoAteGanhar() {
        assertEquals(Conquista.RESERVA_CHEIA, Conquistas.bloqueio("moldura:escudo"))
        assertFalse(Conquistas.estaLiberado("moldura:escudo", emptySet(), emptySet()))
        assertTrue(Conquistas.estaLiberado("moldura:escudo", setOf("RESERVA_CHEIA"), emptySet()))
    }

    @Test fun recompensasUnicasEComPrefixoConhecido() {
        val r = Conquista.entries.mapNotNull { it.recompensa }
        assertEquals(r.size, r.toSet().size)
        assertTrue(r.all { it.substringBefore(':') in setOf("titulo", "moldura", "emblema") })
        assertEquals("Moldura corrente partida", Conquistas.descreverRecompensa("moldura:corrente_partida"))
    }
}
