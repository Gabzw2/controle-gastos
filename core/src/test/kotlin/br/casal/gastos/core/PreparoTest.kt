package br.casal.gastos.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PreparoTest {
    private fun faltam(
        acesso: Boolean = false, captura: Boolean = true, avisa: Boolean = false, lembretes: Boolean = true,
        sync: Boolean = true, casa: Boolean = false, nome: String = "Eu", dispensados: Set<String> = emptySet(),
    ) = Preparo.faltam(acesso, captura, avisa, lembretes, sync, casa, nome, dispensados)

    @Test fun `app recem instalado mostra tudo, leitura do banco primeiro`() =
        assertEquals(listOf(PassoPreparo.LER_BANCO, PassoPreparo.AVISOS, PassoPreparo.CASAL, PassoPreparo.NOME), faltam())

    @Test fun `tudo ligado nao mostra nada`() =
        assertTrue(faltam(acesso = true, avisa = true, casa = true, nome = "Ana").isEmpty())

    @Test fun `o que foi desligado de proposito nao e cobrado`() =
        assertEquals(listOf(PassoPreparo.CASAL), faltam(captura = false, lembretes = false, nome = "Ana"))

    @Test fun `sem firebase nao oferece conectar`() = assertFalse(PassoPreparo.CASAL in faltam(sync = false))

    @Test fun `dispensado some e os outros ficam`() =
        assertEquals(listOf(PassoPreparo.LER_BANCO, PassoPreparo.NOME), faltam(dispensados = setOf("CASAL", "AVISOS")))

    @Test fun `nome padrao ou vazio conta como sem nome`() {
        assertTrue(Preparo.semNome(" eu "))
        assertTrue(Preparo.semNome(""))
        assertFalse(Preparo.semNome("Eunice"))
    }
}
