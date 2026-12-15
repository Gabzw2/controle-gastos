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
            ContaTreinador("c2", "Luz", 30000, 10, "Moradia", ativa = true, pagaMes = "2026-12"),
            ContaTreinador("c3", "Antiga", 50000, 10, "Moradia", ativa = false, pagaMes = null),
        )
        val p = MontarPainel.montar(entrada(txs, renda = 500000, contas = contas)).painel
        assertEquals(100000, p.reservadoRestanteCents)
        assertEquals(2823, p.podeGastar.hojeCents)
        assertEquals(320000, p.gastosMesCents)
        assertTrue(p.temDados)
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
}
