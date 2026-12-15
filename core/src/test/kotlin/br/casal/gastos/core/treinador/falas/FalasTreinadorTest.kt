package br.casal.gastos.core.treinador.falas

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.DayOfWeek
import java.time.YearMonth

class FalasTreinadorTest {

    private fun ctx(
        hora: Int = 15,
        primeiraVezHoje: Boolean = false,
        estado: String = "FOLGA",
        hoje: Long = 2823,
        amanha: Long = 5000,
        checkinFeito: Boolean = true,
        sequencia: Int = 0,
        pergunta: Triple<String, Long, String>? = null,
        envelopes: List<Triple<String, Int, Long>> = emptyList(),
        contas: List<Triple<String, Long, Int>> = emptyList(),
        contasIds: List<String> = emptyList(),
        desejos: List<Triple<String, String, Long>> = emptyList(),
        conquistas: List<String> = emptyList(),
        saldoPrevisto: Long? = null,
        congelouOntem: Boolean = false,
        semGastoOntem: Boolean = false,
        atividadeOntem: Boolean = false,
        diasSemGasto: Int = 0,
        quitou: String? = null,
        meta: Pair<String, Int>? = null,
        gatilho: String? = null,
        dividaAlvo: String? = null,
        quitacao: YearMonth? = null,
        poupado: Long = 0,
        faixa: String = "EQUILIBRADO",
    ) = ContextoFalas(
        hora = hora, diaSemana = DayOfWeek.TUESDAY, primeiraVezHoje = primeiraVezHoje, faixaSaude = faixa,
        podeGastarHojeCents = hoje, podeGastarAmanhaCents = amanha, podeGastarEstado = estado,
        checkinFeito = checkinFeito, sequencia = sequencia, congelouOntem = congelouOntem, pergunta = pergunta,
        envelopesAviso = envelopes, contasProximas = contas, desejosProntos = desejos, conquistasNovas = conquistas,
        dividaAlvo = dividaAlvo, quitacaoPrevista = quitacao, quitouAgora = quitou, metaMarco = meta, gatilho = gatilho,
        diasSemGasto = diasSemGasto, semGastoOntem = semGastoOntem, saldoPrevistoCents = saldoPrevisto,
        poupadoEmDesejosCents = poupado, contasIds = contasIds, atividadeOntem = atividadeOntem,
    )

    private val cheio = ctx(
        hora = 18, primeiraVezHoje = true, checkinFeito = false, sequencia = 4,
        pergunta = Triple("tx1", 38000, "Magalu"),
        envelopes = listOf(Triple("Lazer", 100, 0), Triple("Mercado", 80, 16000)),
        contas = listOf(Triple("Luz", 18000, 1)), contasIds = listOf("c1"),
        desejos = listOf(Triple("d1", "Fone JBL", 24900)),
        conquistas = listOf("Primeiro passo"), saldoPrevisto = -133328, congelouOntem = true, semGastoOntem = true, atividadeOntem = true,
        diasSemGasto = 2, quitou = "Cartão", meta = "Reserva" to 50, gatilho = "Sextas à noite, em Alimentação",
        dividaAlvo = "Cartão", quitacao = YearMonth.of(2028, 3), poupado = 24900,
    )

    @Test
    fun ordemPorPrioridade() {
        val falas = FalasTreinador.gerar(cheio, 0)
        val prior = falas.map { it.prioridade }
        assertEquals(prior.sortedDescending(), prior)
        assertEquals(TiposFala.PERGUNTA_MOTIVO, falas.first().tipo)
        assertEquals(TiposFala.CHECKIN, falas[1].tipo) // 18h, primeiraVez mas não é manhã => pode gastar vai para 45
        assertTrue(falas.any { it.tipo == TiposFala.CONTA_VENCE && it.prioridade == 85 })
        assertTrue(falas.any { it.tipo == TiposFala.LIMITE && it.prioridade == 80 })
        assertTrue(falas.any { it.tipo == TiposFala.LIMITE && it.prioridade == 70 })
    }

    @Test
    fun perguntaTraz3BotoesEOTxId() {
        val f = FalasTreinador.gerar(ctx(pergunta = Triple("tx-9", 38000, "Magalu")), 0).first()
        assertEquals(TiposFala.PERGUNTA_MOTIVO, f.tipo)
        assertEquals(100, f.prioridade)
        assertEquals("tx-9", f.alvo)
        assertEquals(listOf("motivo:NECESSARIO", "motivo:PLANEJADO", "motivo:IMPULSO"), f.acoes.map { it.id })
        assertEquals(listOf("Necessário", "Planejado", "Impulso"), f.acoes.map { it.rotulo })
        assertTrue(f.texto, f.texto.contains("R$ 380"))
        assertTrue(f.texto.contains("Magalu"))
    }

    @Test
    fun noMaximoUmaPergunta() {
        for (seed in 0..5) {
            val n = FalasTreinador.gerar(cheio, seed).count { it.tipo == TiposFala.PERGUNTA_MOTIVO }
            assertEquals(1, n)
        }
    }

    @Test
    fun manhaXRestoDoDia() {
        val manha = FalasTreinador.gerar(ctx(hora = 8, primeiraVezHoje = true), 0).first { it.tipo == TiposFala.PODE_GASTAR }
        assertEquals(97, manha.prioridade)
        assertTrue(manha.texto, manha.texto.startsWith("Bom dia"))
        assertTrue(manha.texto.contains("R$ 28,23"))
        assertEquals("abrir:treinador", manha.acoes.single().id)

        val tarde = FalasTreinador.gerar(ctx(hora = 14, primeiraVezHoje = true), 0).first { it.tipo == TiposFala.PODE_GASTAR }
        assertEquals(45, tarde.prioridade)
        assertFalse(tarde.texto.startsWith("Bom dia"))

        val segundaVez = FalasTreinador.gerar(ctx(hora = 9, primeiraVezHoje = false), 0).first { it.tipo == TiposFala.PODE_GASTAR }
        assertEquals(45, segundaVez.prioridade)
    }

    @Test
    fun zeradoSemNumeroNegativo() {
        for (hora in listOf(8, 20)) for (amanha in listOf(0L, 5000L)) {
            val f = FalasTreinador.gerar(ctx(hora = hora, primeiraVezHoje = true, estado = "ZERADO", hoje = 0, amanha = amanha, saldoPrevisto = -50000), 0)
            f.forEach { assertFalse(it.texto, it.texto.contains("-R$") || it.texto.contains("- R$")) }
            val pg = f.first { it.tipo == TiposFala.PODE_GASTAR }
            if (amanha == 0L) assertFalse(pg.texto, pg.texto.contains("R$")) else assertTrue(pg.texto.contains("R$ 50"))
        }
    }

    @Test
    fun zeradoNoFimDoDiaUsaFraseDoPlano() {
        val f = FalasTreinador.gerar(ctx(estado = "ZERADO", hoje = 0, amanha = 4000), 0).first { it.tipo == TiposFala.PODE_GASTAR }
        assertEquals("Por hoje fechamos. Amanhã recomeça com R$ 40 🌱", f.texto)
    }

    @Test
    fun semDadosConvida() {
        val f = FalasTreinador.gerar(ctx(estado = "SEM_DADOS", hoje = 0, amanha = 0), 0).first { it.tipo == TiposFala.PODE_GASTAR }
        assertTrue(f.texto.contains("renda"))
        assertFalse(f.texto.contains("R$"))
    }

    @Test
    fun nenhumCheckinSeJaFeito() {
        val f = FalasTreinador.gerar(ctx(hora = 21, checkinFeito = true, sequencia = 10), 0)
        assertTrue(f.none { it.tipo == TiposFala.CHECKIN })
    }

    @Test
    fun checkinDepoisDas17OuComSequencia() {
        assertTrue(FalasTreinador.gerar(ctx(hora = 17, checkinFeito = false), 0).any { it.tipo == TiposFala.CHECKIN })
        assertTrue(FalasTreinador.gerar(ctx(hora = 10, checkinFeito = false), 0).none { it.tipo == TiposFala.CHECKIN })
        val comSeq = FalasTreinador.gerar(ctx(hora = 10, checkinFeito = false, sequencia = 3), 0).first { it.tipo == TiposFala.CHECKIN }
        assertEquals(95, comSeq.prioridade)
        assertEquals("checkin:abrir", comSeq.acoes.single().id)
    }

    @Test
    fun contaSoHojeOuAmanhaEComId() {
        val f = FalasTreinador.gerar(
            ctx(contas = listOf(Triple("Luz", 18000, 0), Triple("Água", 9000, 2)), contasIds = listOf("c1", "c2")), 0,
        ).filter { it.tipo == TiposFala.CONTA_VENCE }
        assertEquals(1, f.size)
        assertEquals("c1", f.single().alvo)
        assertEquals("conta:paga", f.single().acoes.single().id)
        assertTrue(f.single().texto.contains("hoje"))
    }

    @Test
    fun desejoTemTresBotoes() {
        val f = FalasTreinador.gerar(ctx(desejos = listOf(Triple("d1", "Fone JBL", 24900))), 0).first { it.tipo == TiposFala.DESEJO }
        assertEquals("Ainda quer Fone JBL (R$ 249)?", f.texto)
        assertEquals("d1", f.alvo)
        assertEquals(listOf("desejo:COMPROU", "desejo:ESPERAR", "desejo:DESISTIU"), f.acoes.map { it.id })
    }

    @Test
    fun envelope80TextoDoExemplo() {
        val f = FalasTreinador.gerar(ctx(envelopes = listOf(Triple("Mercado", 80, 16000))), 0).first { it.tipo == TiposFala.LIMITE }
        assertEquals("Mercado está em 80%. Ainda cabem R$ 160 até o fim do mês", f.texto)
    }

    @Test
    fun sequenciaSoNosMarcos() {
        assertTrue(FalasTreinador.gerar(ctx(sequencia = 7), 0).any { it.tipo == TiposFala.SEQUENCIA })
        assertTrue(FalasTreinador.gerar(ctx(sequencia = 8), 0).none { it.tipo == TiposFala.SEQUENCIA })
    }

    @Test
    fun diaSemGastoSoComAtividadeOntem() {
        // sem check-in nem lançamento ontem, "sem gasto" pode ser só o app esquecido: não comemora
        assertTrue(FalasTreinador.gerar(ctx(semGastoOntem = true, diasSemGasto = 3), 0).none { it.tipo == TiposFala.SEM_GASTO })
        val f = FalasTreinador.gerar(ctx(semGastoOntem = true, atividadeOntem = true, diasSemGasto = 3), 0)
            .single { it.tipo == TiposFala.SEM_GASTO }
        assertTrue(f.texto, f.texto.startsWith("Ontem foi dia sem gasto"))
        assertTrue(FalasTreinador.gerar(ctx(semGastoOntem = false, atividadeOntem = true), 0).none { it.tipo == TiposFala.SEM_GASTO })
    }

    @Test
    fun agradecimentoDoPlanejadoEhNeutro() {
        assertEquals("Anotado, obrigado por contar ✨", FalasTreinador.agradecimento("PLANEJADO").texto)
    }

    @Test
    fun ofertaEsperaEAgradecimentoTemTomBom() {
        assertTrue(Tom.ok(FalasTreinador.ofertaEspera().texto))
        assertTrue(Tom.ok(FalasTreinador.agradecimento("PLANEJADO").texto))
        assertTrue(Tom.ok(FalasTreinador.agradecimento("NECESSARIO").texto))
    }

    /** Todas as falas de todas as combinações relevantes passam pelo Tom. */
    @Test
    fun tomOkEmTudo() {
        val estados = listOf("SEM_DADOS", "FOLGA", "JUSTO", "ZERADO")
        val faixas = listOf("FLORESCENDO", "EQUILIBRADO", "CUIDANDO", "RECOMECANDO")
        var total = 0
        for (estado in estados) for (faixa in faixas) for (hora in listOf(7, 13, 19)) for (prim in listOf(true, false))
            for (amanha in listOf(0L, 3000L)) for (saldo in listOf(null, -133328L, 0L, 90000L)) for (seed in 0..3) {
                val base = cheio.copy(
                    hora = hora, primeiraVezHoje = prim, podeGastarEstado = estado, faixaSaude = faixa,
                    podeGastarAmanhaCents = amanha, podeGastarHojeCents = if (estado == "ZERADO") 0 else 2823,
                    saldoPrevistoCents = saldo, checkinFeito = seed % 2 == 0, sequencia = listOf(0, 3, 7, 30)[seed],
                    metaMarco = "Viagem" to listOf(25, 50, 75, 100)[seed],
                )
                for (f in FalasTreinador.gerar(base, seed)) {
                    total++
                    assertTrue("Fala com tom ruim (${Tom.primeiraProibida(f.texto)}): ${f.texto}", Tom.ok(f.texto))
                    assertTrue(f.texto.isNotBlank())
                    assertTrue(f.acoes.size <= 3)
                }
            }
        assertTrue(total > 1000)
    }

    @Test
    fun contextoVazioGeraSoPodeGastar() {
        val f = FalasTreinador.gerar(ctx(), 0)
        assertEquals(1, f.size)
        assertEquals(TiposFala.PODE_GASTAR, f.single().tipo)
        assertNull(f.single().alvo)
        assertNotNull(f.single().texto)
    }
}
