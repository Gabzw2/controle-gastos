package br.casal.gastos.sync

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.Random

class SyncLogicTest {

    // ---- id determinístico do documento

    @Test
    fun `mesmo dedupKey gera o mesmo id mesmo com UUIDs diferentes`() {
        val a = DocIds.transacao("uuid-celular-A", "NUBANK|1990|EXPENSE|1700000000")
        val b = DocIds.transacao("uuid-celular-B", "NUBANK|1990|EXPENSE|1700000000")
        assertEquals(a, b)
        assertEquals(33, a.length) // "d" + 32 hex
        assertTrue(a.drop(1).all { it in "0123456789abcdef" })
    }

    @Test
    fun `dedupKeys diferentes geram ids diferentes`() {
        assertNotEquals(DocIds.transacao("x", "k1"), DocIds.transacao("x", "k2"))
    }

    @Test
    fun `sem dedupKey usa o proprio id`() {
        assertEquals("uuid-1", DocIds.transacao("uuid-1", null))
        assertEquals("uuid-1", DocIds.transacao("uuid-1", ""))
    }

    @Test
    fun `sha256 conhecido`() {
        assertEquals(
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            DocIds.sha256Hex("abc"),
        )
    }

    // ---- backoff

    @Test
    fun `backoff dobra e para no teto de 5 minutos`() {
        assertEquals(2_000L, Backoff.atrasoMs(0))
        assertEquals(4_000L, Backoff.atrasoMs(1))
        assertEquals(8_000L, Backoff.atrasoMs(2))
        assertEquals(Backoff.TETO_MS, Backoff.atrasoMs(30))
        assertEquals(Backoff.TETO_MS, Backoff.atrasoMs(Int.MAX_VALUE))
        for (i in 0..40) assertTrue(Backoff.atrasoMs(i) in 1..Backoff.TETO_MS)
        for (i in 1..40) assertTrue(Backoff.atrasoMs(i) >= Backoff.atrasoMs(i - 1))
    }

    // ---- códigos

    @Test
    fun `codigo de convite tem 10 caracteres sem ambiguos`() {
        val r = Random(42)
        repeat(200) {
            val c = Codigos.gerar(Codigos.TAM_CONVITE, r)
            assertEquals(10, c.length)
            assertTrue(c.all { it in Codigos.ALFABETO })
            assertTrue(c.none { it in "01OI" })
            assertEquals(c, Codigos.normalizarConvite(c))
        }
    }

    @Test
    fun `normaliza convite digitado com hifen e minusculas`() {
        assertEquals("ABCDEFGHJK", Codigos.normalizarConvite(" abcde-fghjk "))
        assertEquals("ABCDE-FGHJK", Codigos.formatarConvite("ABCDEFGHJK"))
    }

    @Test
    fun `convite invalido e rejeitado`() {
        assertNull(Codigos.normalizarConvite("ABC123")) // código antigo de 6
        assertNull(Codigos.normalizarConvite("ABCDEFGHJ")) // 9
        assertNull(Codigos.normalizarConvite("ABCDEFGHJKL")) // 11
        assertNull(Codigos.normalizarConvite("ABCDEFGHJ0")) // 0 é ambíguo
        assertNull(Codigos.normalizarConvite(""))
    }

    @Test
    fun `convite expira em 24 horas`() {
        val criado = 1_000_000L
        val expira = criado + Codigos.VALIDADE_CONVITE_MS
        assertFalse(Codigos.expirou(expira, criado + 1))
        assertFalse(Codigos.expirou(expira, expira - 1))
        assertTrue(Codigos.expirou(expira, expira))
        assertEquals(24L * 3600 * 1000, Codigos.VALIDADE_CONVITE_MS)
    }

    // ---- conflito local x remoto

    @Test
    fun `sem copia local aplica o remoto, inclusive lapide`() {
        assertTrue(Mescla.aplicarRemoto(null, 5))
    }

    @Test
    fun `vence a edicao mais nova e nao a ordem de chegada`() {
        val local = Mescla.Local(updatedAtMillis = 200, aguardandoRevisao = false)
        assertFalse(Mescla.aplicarRemoto(local, 100)) // remoto velho chegando depois
        assertFalse(Mescla.aplicarRemoto(local, 200)) // igual: eco da própria escrita
        assertTrue(Mescla.aplicarRemoto(local, 201))
    }

    @Test
    fun `local em revisao cede ao remoto ja decidido`() {
        val local = Mescla.Local(updatedAtMillis = 900, aguardandoRevisao = true)
        assertTrue(Mescla.aplicarRemoto(local, 100))
    }

    @Test
    fun `carimbo nunca regride mesmo com relogio atrasado`() {
        assertEquals(1_000L, Mescla.proximoCarimbo(agoraMillis = 1_000, anteriorMillis = 500))
        assertEquals(5_001L, Mescla.proximoCarimbo(agoraMillis = 1_000, anteriorMillis = 5_000))
        assertEquals(1L, Mescla.proximoCarimbo(agoraMillis = 0, anteriorMillis = 0))
    }

    @Test
    fun `consulta do listener usa cursor menos margem`() {
        assertEquals(0L, Mescla.inicioConsulta(0))
        assertEquals(0L, Mescla.inicioConsulta(1_000)) // menor que a margem: sem filtro
        assertEquals(1_000_000L - Mescla.MARGEM_CURSOR_MS, Mescla.inicioConsulta(1_000_000))
    }

    // ---- casa: rede caindo, acesso negado, reabertura da escuta

    @Test
    fun `filiacao vem so do que o servidor disse`() {
        assertEquals(Filiacao.MEMBRO, Casa.filiacao(false, listOf("eu", "outro"), "eu"))
        assertEquals(Filiacao.FORA, Casa.filiacao(false, listOf("outro"), "eu"))
        assertEquals(Filiacao.FORA, Casa.filiacao(true, null, "eu"))
        assertEquals(Filiacao.DESCONHECIDA, Casa.filiacao(false, null, "eu"))
    }

    @Test
    fun `entrada que caiu no meio e reconhecida, mas removido nao volta com convite velho`() {
        assertTrue(Casa.jaEntrei(conviteUsadoPorMim = true, filiacao = Filiacao.MEMBRO))
        assertTrue(Casa.jaEntrei(conviteUsadoPorMim = false, filiacao = Filiacao.MEMBRO))
        assertTrue(Casa.jaEntrei(conviteUsadoPorMim = true, filiacao = Filiacao.DESCONHECIDA))
        assertFalse(Casa.jaEntrei(conviteUsadoPorMim = true, filiacao = Filiacao.FORA))
        assertFalse(Casa.jaEntrei(conviteUsadoPorMim = false, filiacao = Filiacao.DESCONHECIDA))
    }

    @Test
    fun `fora da casa so com o servidor confirmando e nao pisca com a rede`() {
        assertEquals(SyncState.FORA_DA_CASA, Casa.estadoAposQueda(SyncState.OK, Filiacao.FORA, false))
        assertEquals(SyncState.ERRO, Casa.estadoAposQueda(SyncState.OK, Filiacao.DESCONHECIDA, false))
        assertEquals(SyncState.SEM_CONEXAO, Casa.estadoAposQueda(SyncState.OK, Filiacao.DESCONHECIDA, true))
        assertEquals(SyncState.FORA_DA_CASA, Casa.estadoAposQueda(SyncState.FORA_DA_CASA, Filiacao.DESCONHECIDA, true))
        assertEquals(SyncState.ERRO, Casa.estadoAposQueda(SyncState.FORA_DA_CASA, Filiacao.MEMBRO, false))
    }

    @Test
    fun `com pendencia nao diz so sincronizado`() {
        assertEquals("Sincronizado.", textoSituacao(SyncState.OK, 0))
        assertEquals("Falta enviar 1 item.", textoSituacao(SyncState.OK, 1))
        assertEquals("Faltam enviar 3 itens.", textoSituacao(SyncState.OK, 3))
        assertTrue(textoSituacao(SyncState.SEM_CONEXAO, 2).endsWith("Faltam enviar 2 itens."))
    }

    @Test
    fun `escuta so reabre se o cursor andou`() {
        val aberto = Mescla.inicioConsulta(1_000_000_000L)
        assertFalse(Mescla.deveReabrir(aberto, 1_000_000_000L))
        assertTrue(Mescla.deveReabrir(aberto, 1_000_000_001L))
        assertFalse(Mescla.deveReabrir(0L, 0L))
        assertTrue(Mescla.deveReabrir(0L, 1_000_000_000L))
    }
}
