package br.casal.gastos.core.treinador

import br.casal.gastos.core.TransactionType
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.ZoneOffset

class MontarPainelTest {
    private val zona = ZoneOffset.UTC
    private val hoje = LocalDate.of(2026, 12, 15)
    private val agora = LocalDateTime.of(2026, 12, 15, 10, 0)
    private fun ms(t: LocalDateTime) = t.toInstant(zona).toEpochMilli()

    private fun tx(id: String, valor: Long, quando: LocalDateTime, cat: String = "Mercado", tipo: TransactionType = TransactionType.EXPENSE, pessoa: String = "Ana") =
        TxTreinador(id, valor, tipo, "desc $id", cat, pessoa, quando, ms(quando), ms(quando), deNotificacao = false, dePrint = false)

    private fun entrada(
        txs: List<TxTreinador> = emptyList(),
        renda: Long = 0,
        dividas: List<DividaTreinador> = emptyList(),
        movimentos: List<MovTreinador> = emptyList(),
        contas: List<ContaTreinador> = emptyList(),
        checkins: Map<LocalDate, TipoDia> = emptyMap(),
        motivos: Map<String, Motivo> = emptyMap(),
        conquistas: Map<String, Boolean> = emptyMap(),
        limites: Map<String, Long> = emptyMap(),
    ) = EntradaPainel(
        hoje, ms(agora), zona, "Ana", 15000, renda, Estrategia.BOLA_DE_NEVE, 0,
        txs, dividas, emptyList(), movimentos, limites, contas, emptyList(), checkins, motivos, conquistas, emptySet(), 2,
    )

    @Test fun vazioNaoTemDados() {
        val r = MontarPainel.montar(entrada())
        assertFalse(r.painel.temDados)
        assertEquals(EstadoPodeGastar.SEM_DADOS, r.painel.podeGastar.estado)
        assertNull(r.painel.plano)
        assertEquals(2, r.painel.pendentesRevisao)
        assertTrue(r.desbloquear.isEmpty())
    }

    @Test fun podeGastarComContaFixaReservada() {
        val txs = listOf(
            tx("g1", 318000, LocalDateTime.of(2026, 12, 3, 12, 0)),
            tx("g2", 2000, LocalDateTime.of(2026, 12, 15, 8, 0)),
            tx("velho", 99999, LocalDateTime.of(2026, 11, 3, 12, 0)),
        )
        val contas = listOf(
            ContaTreinador("c1", "Aluguel", 100000, 20, "Moradia", ativa = true, pagaMes = null),
            ContaTreinador("c2", "Luz", 30000, 10, "Moradia", ativa = true, pagaMes = "2026-12|lancado"),
            ContaTreinador("c3", "Antiga", 50000, 10, "Moradia", ativa = false, pagaMes = null),
        )
        val p = MontarPainel.montar(entrada(txs, renda = 500000, contas = contas)).painel
        assertEquals(100000, p.reservadoRestanteCents)
        assertEquals(2823, p.podeGastar.hojeCents)
        assertEquals(320000, p.gastosMesCents)
        assertEquals(0, p.guardadoMesCents)
        assertTrue(p.temDados)
    }

    @Test fun contaPagaSemLancamentoNaoInflaOPodeGastar() {
        val txs = listOf(tx("g1", 318000, LocalDateTime.of(2026, 12, 3, 12, 0)), tx("g2", 2000, LocalDateTime.of(2026, 12, 15, 8, 0)))
        val aluguel = ContaTreinador("c1", "Aluguel", 100000, 20, "Moradia", ativa = true, pagaMes = null)
        fun painel(pagaMes: String?, extras: List<TxTreinador> = emptyList()) =
            MontarPainel.montar(entrada(txs + extras, renda = 500000, contas = listOf(aluguel.copy(pagaMes = pagaMes)))).painel
        val aPagar = painel(null)
        // "Já paguei" sem lançamento: sai do reservado, mas conta como pago no mês (mesmo pode gastar)
        val soMarcada = painel("2026-12")
        assertEquals(0, soMarcada.reservadoRestanteCents)
        assertEquals(100000, soMarcada.guardadoMesCents)
        assertEquals(aPagar.podeGastar.hojeCents, soMarcada.podeGastar.hojeCents)
        assertEquals(aPagar.podeGastar.disponivelMesCents, soMarcada.podeGastar.disponivelMesCents)
        // lançada como gasto (lançamento vinculado existe): o gasto já está nos gastos do mês, nada a mais
        val lanc = tx("tx-aluguel", 100000, LocalDateTime.of(2026, 12, 15, 9, 0), cat = "Moradia")
        val vinculada = painel(ContaPaga.marca(java.time.YearMonth.of(2026, 12), txId = "tx-aluguel"), listOf(lanc))
        assertEquals(0, vinculada.guardadoMesCents)
        assertEquals(aPagar.podeGastar.disponivelMesCents, vinculada.podeGastar.disponivelMesCents)
        // lançamento vinculado apagado: volta a contar como pago sem gasto
        val semTx = painel(ContaPaga.marca(java.time.YearMonth.of(2026, 12), txId = "tx-aluguel"))
        assertEquals(100000, semTx.guardadoMesCents)
        // paga no mês passado: neste mês continua reservada
        val mesPassado = painel("2026-11")
        assertEquals(100000, mesPassado.reservadoRestanteCents)
        assertEquals(0, mesPassado.guardadoMesCents)
    }

    @Test fun copiaDaMesmaNotificacaoNaoContaEmDobro() {
        val aluguel = ContaTreinador("c1", "desc g1", 100000, 20, "Moradia", ativa = true, pagaMes = "2026-12|tx:de-outro-celular")
        val copia = tx("g1", 100000, LocalDateTime.of(2026, 12, 3, 12, 0))
        fun p(vararg c: ContaTreinador) = MontarPainel.montar(entrada(listOf(copia), renda = 500000, contas = c.toList())).painel
        assertEquals(0, p(aluguel).guardadoMesCents)
        // um gasto só não cobre duas contas, e valor diferente não casa
        assertEquals(100000, p(aluguel, aluguel.copy(id = "c2")).guardadoMesCents)
        assertEquals(90000, p(aluguel.copy(valorCents = 90000)).guardadoMesCents)
    }

    @Test fun mesSeguintePagoAdiantadoNaoReservaNemLembra() {
        // hoje 15/12, vencimento dia 16
        val c = ContaTreinador("c1", "Luz", 30000, 16, "Moradia", ativa = true, pagaMes = "2027-01|lancado")
        val p = MontarPainel.montar(entrada(renda = 500000, contas = listOf(c))).painel
        assertEquals(0, p.reservadoRestanteCents)
        assertTrue(p.contasProximas.isEmpty())
    }

    @Test fun pagamentoDeDividaSemLancamentoContaComoGuardado() {
        val d = DividaTreinador("d1", "Cartão", 100000, 100000, 0, 200, 10000, 10, null)
        val mov = MovTreinador("m1", true, "d1", 10000, ms(LocalDateTime.of(2026, 12, 10, 9, 0)), null)
        val p = MontarPainel.montar(entrada(renda = 500000, dividas = listOf(d), movimentos = listOf(mov))).painel
        assertEquals(10000, p.guardadoMesCents)
        assertEquals(0, p.reservadoRestanteCents) // parcela do mês já paga
        assertEquals(90000, p.dividas.single().saldoAtualCents)
        assertTrue(p.dividas.single().alvoDoPlano)
        assertEquals(java.time.YearMonth.of(2027, 1), p.plano!!.meses.first().mes) // mês corrente já pago: começa no próximo
    }

    @Test fun perguntaSoDoProprioGastoGrandeSemMotivo() {
        val txs = listOf(
            tx("meu", 38000, LocalDateTime.of(2026, 12, 15, 9, 0)),
            tx("outro", 50000, LocalDateTime.of(2026, 12, 15, 9, 30), pessoa = "Beto"),
            tx("pequeno", 1000, LocalDateTime.of(2026, 12, 15, 9, 40)),
            tx("antigo", 90000, LocalDateTime.of(2026, 12, 12, 9, 0)),
        )
        val p = MontarPainel.montar(entrada(txs)).painel
        assertEquals(listOf("meu"), p.perguntas.map { it.txId })
        assertTrue(MontarPainel.montar(entrada(txs, motivos = mapOf("meu" to Motivo.IMPULSO))).painel.perguntas.isEmpty())
    }

    @Test fun conquistasEDesbloqueio() {
        val checkins = mapOf(LocalDate.of(2026, 12, 13) to TipoDia.FEITO, LocalDate.of(2026, 12, 14) to TipoDia.FEITO, hoje to TipoDia.FEITO)
        val r = MontarPainel.montar(entrada(checkins = checkins, conquistas = mapOf("PRIMEIRO_PASSO" to true)))
        assertEquals(setOf("TRES_DIAS"), r.desbloquear)
        assertEquals(listOf("TRES_DIAS"), r.painel.conquistasNovas)
        assertTrue("PRIMEIRO_PASSO" in r.painel.conquistas)
        assertEquals(3, r.painel.sequencia.atual)
    }

    @Test fun congelouOntem() {
        val checkins = mapOf(LocalDate.of(2026, 12, 13) to TipoDia.FEITO)
        val p = MontarPainel.montar(entrada(checkins = checkins)).painel
        assertEquals(listOf(LocalDate.of(2026, 12, 14)), p.sequencia.congelarAgora)
        assertTrue(p.congelouOntem)
    }

    @Test fun avisoDeEnvelope() {
        val txs = listOf(tx("g", 64000, LocalDateTime.of(2026, 12, 2, 12, 0)))
        val p = MontarPainel.montar(entrada(txs, limites = mapOf("Mercado" to 80000L))).painel
        assertEquals(listOf("2026-12|Mercado|80"), p.avisosEnvelope.map { it.chave })
    }

    @Test fun atividadeOntemPorCheckinLancamentoOuMovimento() {
        val ontem = hoje.minusDays(1)
        assertFalse(MontarPainel.montar(entrada()).painel.atividadeOntem)
        assertTrue(MontarPainel.montar(entrada(checkins = mapOf(ontem to TipoDia.FEITO))).painel.atividadeOntem)
        assertFalse(MontarPainel.montar(entrada(checkins = mapOf(ontem to TipoDia.CONGELADO))).painel.atividadeOntem)
        val ganho = tx("r", 1000, LocalDateTime.of(2026, 12, 14, 9, 0), tipo = TransactionType.INCOME)
        assertTrue(MontarPainel.montar(entrada(txs = listOf(ganho))).painel.atividadeOntem)
        val mov = MovTreinador("m", false, "meta", 500, ms(LocalDateTime.of(2026, 12, 14, 20, 0)), null)
        assertTrue(MontarPainel.montar(entrada(movimentos = listOf(mov))).painel.atividadeOntem)
    }
}
