package br.casal.gastos.core.treinador.falas

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class TomTest {
    @Test
    fun listaTemTodasAsPalavras() {
        val esperadas = listOf(
            "culpa", "culpado", "demais", "errado", "erro seu", "vergonha", "irrespons", "bronca",
            "péssimo", "horrível", "fracass", "nunca vai", "de novo?", "estourou", "⚠️",
        )
        assertEquals(esperadas, Tom.PROIBIDAS)
    }

    @Test
    fun pegaCadaPalavraProibida() {
        Tom.PROIBIDAS.forEach { p ->
            assertFalse(p, Tom.ok("Olha só: $p aqui"))
            assertFalse(p, Tom.ok("OLHA SÓ: ${p.uppercase()} AQUI"))
        }
    }

    @Test
    fun ignoraAcentoEMaiuscula() {
        assertFalse(Tom.ok("Foi um mês PESSIMO"))
        assertFalse(Tom.ok("Que horrivel"))
        assertFalse(Tom.ok("Você é Irresponsável"))
        assertFalse(Tom.ok("Gastou de novo? Sério"))
        assertFalse(Tom.ok("O orçamento Estourou"))
        assertFalse(Tom.ok("Atenção ⚠ aqui")) // sem o seletor de variação
        assertFalse(Tom.ok("O culpado é Lazer"))
        assertFalse(Tom.ok("Alguém gastou demais"))
    }

    @Test
    fun aceitaFrasesAcolhedoras() {
        assertTrue(Tom.ok("O mês está em -R$ 120. Respira: um dia de cada vez, e eu te mostro o próximo passo 🌱"))
        assertTrue(Tom.ok("Pista do mês: Lazer levou R$ 300. Bora investigar juntos?"))
        assertTrue(Tom.ok("Bom dia! Hoje dá para gastar R$ 28,23 com tranquilidade ☀️"))
        assertNull(Tom.primeiraProibida("Tudo certo por hoje"))
    }

    @Test
    fun primeiraProibidaDizQual() {
        assertEquals("bronca", Tom.primeiraProibida("sem bronca"))
        assertEquals("⚠️", Tom.primeiraProibida("cuidado ⚠️"))
    }
}
