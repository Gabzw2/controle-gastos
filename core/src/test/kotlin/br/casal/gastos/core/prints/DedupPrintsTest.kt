package br.casal.gastos.core.prints

import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.TransactionType.EXPENSE
import br.casal.gastos.core.TransactionType.INCOME
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime

class DedupPrintsTest {
    private val hoje = LocalDate.of(2026, 12, 15)

    private fun cand(
        valor: Long = 1850, desc: String = "Padaria do Zé", data: LocalDate? = hoje, hora: LocalTime? = null,
        tipo: TransactionType = EXPENSE, parcelaAtual: Int? = null, parcelaTotal: Int? = null,
    ) = Candidato(valor, tipo, desc, data, hora, parcelaAtual, parcelaTotal, "Outros", null, Confianca.ALTA, emptyList())

    private fun ex(
        valor: Long = 1850, desc: String = "PADARIA DO ZE LTDA", quando: LocalDateTime = hoje.atTime(9, 0),
        tipo: TransactionType = EXPENSE, pendente: Boolean = false, horaConfiavel: Boolean = true, id: String = "e1",
    ) = Existente(id, valor, tipo, desc, quando, pendente, horaConfiavel)

    // ---------- comparar ----------

    @Test fun certoPorDescricaoNoMesmoDia() {
        assertEquals(Veredito(Duplicidade.CERTO, "e1"), DedupPrints.comparar(cand(), listOf(ex()), hoje))
    }

    @Test fun certoPorHoraConfiavelMesmoComDescricaoDiferente() {
        val c = cand(desc = "Pix enviado", hora = LocalTime.of(9, 8))
        val e = ex(desc = "Fulano", quando = hoje.atTime(9, 0))
        assertEquals(Duplicidade.CERTO, DedupPrints.comparar(c, listOf(e), hoje).duplicidade)
    }

    @Test fun horaLongeOuNaoConfiavelNaoECerto() {
        val c = cand(desc = "Pix enviado", hora = LocalTime.of(9, 30))
        assertEquals(Duplicidade.PROVAVEL, DedupPrints.comparar(c, listOf(ex(desc = "Fulano")), hoje).duplicidade)
        val c2 = cand(desc = "Pix enviado", hora = LocalTime.of(9, 5))
        assertEquals(Duplicidade.PROVAVEL, DedupPrints.comparar(c2, listOf(ex(desc = "Fulano", horaConfiavel = false)), hoje).duplicidade)
    }

    @Test fun provavelComUmDiaDeDiferenca() {
        val v = DedupPrints.comparar(cand(desc = "Outra loja"), listOf(ex(quando = hoje.minusDays(1).atTime(20, 0))), hoje)
        assertEquals(Veredito(Duplicidade.PROVAVEL, "e1"), v)
    }

    @Test fun faturaContraNotificacaoComTresDias() {
        val c = cand(desc = "IFOOD *PIZZARIA BELLA", data = hoje.minusDays(3), valor = 6490)
        val e = ex(desc = "Pizzaria Bella", quando = hoje.atTime(21, 0), valor = 6490)
        assertEquals(Duplicidade.PROVAVEL, DedupPrints.comparar(c, listOf(e), hoje).duplicidade)
        // 3 dias sem descrição parecida: novo
        val e2 = ex(desc = "Mercado Lua", quando = hoje.atTime(21, 0), valor = 6490)
        assertEquals(Duplicidade.NOVO, DedupPrints.comparar(c, listOf(e2), hoje).duplicidade)
        // 4 dias: novo mesmo parecido
        val c4 = c.copy(data = hoje.minusDays(4))
        assertEquals(Duplicidade.NOVO, DedupPrints.comparar(c4, listOf(e), hoje).duplicidade)
    }

    @Test fun parcelaContraCompraPeloTotal() {
        val c = cand(desc = "MAGAZINE LUIZA", valor = 12990, parcelaAtual = 2, parcelaTotal = 10, data = LocalDate.of(2026, 12, 6))
        val total = ex(desc = "Magazine Luiza", valor = 129905, quando = LocalDateTime.of(2026, 10, 6, 15, 0), id = "notif")
        assertEquals(Veredito(Duplicidade.PROVAVEL, "notif"), DedupPrints.comparar(c, listOf(total), hoje))
        // fora da tolerância de N centavos
        assertEquals(Duplicidade.NOVO, DedupPrints.comparar(c, listOf(total.copy(valorCents = 129911)), hoje).duplicidade)
        // depois da parcela não conta
        assertEquals(Duplicidade.NOVO, DedupPrints.comparar(c, listOf(total.copy(quando = LocalDateTime.of(2026, 12, 10, 9, 0))), hoje).duplicidade)
        // mais de 400 dias antes não conta
        assertEquals(Duplicidade.NOVO, DedupPrints.comparar(c, listOf(total.copy(quando = LocalDateTime.of(2025, 10, 31, 9, 0))), hoje).duplicidade)
    }

    @Test fun valorOuTipoDiferenteENovo() {
        assertEquals(Veredito(Duplicidade.NOVO, null), DedupPrints.comparar(cand(valor = 1851), listOf(ex()), hoje))
        assertEquals(Duplicidade.NOVO, DedupPrints.comparar(cand(tipo = INCOME), listOf(ex()), hoje).duplicidade)
    }

    @Test fun pendenteDaFilaTambemConta() {
        assertEquals(Duplicidade.CERTO, DedupPrints.comparar(cand(), listOf(ex(pendente = true)), hoje).duplicidade)
    }

    @Test fun semDataUsaHoje() {
        assertEquals(Duplicidade.CERTO, DedupPrints.comparar(cand(data = null), listOf(ex()), hoje).duplicidade)
    }

    @Test fun certoVenceProvavel() {
        val perto = ex(id = "ontem", desc = "Padaria do Zé", quando = hoje.minusDays(1).atTime(9, 0))
        val mesmo = ex(id = "hoje")
        assertEquals(Veredito(Duplicidade.CERTO, "hoje"), DedupPrints.comparar(cand(), listOf(perto, mesmo), hoje))
    }

    @Test fun semelhancaIgnoraPalavrasGenericasEAcentos() {
        assertEquals(1.0, DedupPrints.semelhanca("Pix enviado Padaria do Zé", "PADARIA ZE"), 0.0)
        assertEquals(0.0, DedupPrints.semelhanca("Pix enviado", "Pix enviado"), 0.0)
        assertEquals(1.0 / 3, DedupPrints.semelhanca("Uber Trip", "Uber Eats"), 1e-9)
    }

    // ---------- unirLote ----------

    @Test fun unirLoteEntreImagensEntraUmaVez() {
        val a = cand(); val b = cand(valor = 500, desc = "Café")
        val r = DedupPrints.unirLote(listOf(listOf(a, b), listOf(cand(desc = "PADARIA DO ZÉ"), cand(valor = 900, desc = "Feira"))))
        assertEquals(listOf(1850L, 500L, 900L), r.map { it.valorCents })
    }

    @Test fun unirLoteRepetidoNaMesmaImagemFica() {
        val cafe = cand(valor = 500, desc = "Café")
        assertEquals(2, DedupPrints.unirLote(listOf(listOf(cafe, cafe))).size)
        // a segunda imagem mostra os mesmos dois cafés e um terceiro
        val r = DedupPrints.unirLoteIndexado(listOf(listOf(cafe, cafe), listOf(cafe, cafe, cafe)))
        assertEquals(listOf(0, 0, 1), r.map { it.first })
    }

    @Test fun unirLoteDiferenciaDataETipo() {
        val r = DedupPrints.unirLote(listOf(listOf(cand()), listOf(cand(data = hoje.minusDays(1)), cand(tipo = INCOME))))
        assertEquals(3, r.size)
    }

    // ---------- chave ----------

    @Test fun chaveEstavelENormalizada() {
        val k = DedupPrints.chave(cand(desc = "Padaria do Zé!"), hoje, 0)
        assertEquals("print|EXPENSE|1850|${hoje.toEpochDay()}|padaria do ze|0", k)
        assertEquals(k, DedupPrints.chave(cand(desc = "PADARIA  DO ZE"), hoje, 0))
    }

    @Test fun chaveComOrdinalEDescricaoCortada() {
        assertNotEquals(DedupPrints.chave(cand(), hoje, 0), DedupPrints.chave(cand(), hoje, 1))
        val longa = DedupPrints.chave(cand(desc = "a".repeat(80)), hoje, 0)
        assertEquals("a".repeat(40), longa.split('|')[4])
    }

    @Test fun chavesDoLoteNumeramIguais() {
        val cafe = cand(valor = 500, desc = "Café")
        val ks = DedupPrints.chaves(listOf(cafe to hoje, cand() to hoje, cafe to hoje))
        assertEquals(listOf("0", "0", "1"), ks.map { it.substringAfterLast('|') })
        // reler o mesmo print gera as mesmas chaves
        assertEquals(ks, DedupPrints.chaves(listOf(cafe to hoje, cand() to hoje, cafe to hoje)))
    }

    @Test fun marcadoAMaoSobreDuplicadoGanhaOrdinalNovo() {
        val cafe = cand(desc = "Café")
        val ja = DedupPrints.chaves(listOf(cafe to hoje)).single()
        // sem forçar: mesma chave (o banco descarta)
        assertEquals(listOf(ja), DedupPrints.chaves(listOf(cafe to hoje), listOf(false), setOf(ja)))
        // forçado: pula o ordinal ocupado
        val nova = DedupPrints.chaves(listOf(cafe to hoje), listOf(true), setOf(ja)).single()
        assertNotEquals(ja, nova)
        assertEquals(DedupPrints.chave(cafe, hoje, 1), nova)
        // dois forçados no mesmo lote com 0 e 1 ocupados
        val ocup = setOf(DedupPrints.chave(cafe, hoje, 0), DedupPrints.chave(cafe, hoje, 1))
        val ks = DedupPrints.chaves(listOf(cafe to hoje, cafe to hoje), listOf(true, true), ocup)
        assertEquals(2, ks.toSet().size)
        assertTrue(ks.none { it in ocup })
        // forçado sem conflito fica como está
        assertEquals(listOf(ja), DedupPrints.chaves(listOf(cafe to hoje), listOf(true), emptySet()))
    }
}
