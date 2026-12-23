package br.casal.gastos.core.prints

import br.casal.gastos.core.CategoryGuesser
import br.casal.gastos.core.NameQuality
import br.casal.gastos.core.TransactionType.EXPENSE
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.LocalDateTime

class PrintBancaTest {
    private val hoje = LocalDate.of(2026, 12, 23)
    private fun parse(vararg l: String) = PrintParser.parse(l.toList(), hoje, listOf("Carlos Souza"))
    private fun nenhum(vararg l: String) = assertEquals(l.joinToString(" / "), 0, parse(*l).candidatos.size)

    @Test fun agendadoRecusadoCanceladoEFaturaFicamDeFora() {
        nenhum("Extrato", "Hoje", "Pix agendado · Ana Lima  R$ 50,00")
        nenhum("Extrato", "22/12 Compra recusada LOJA X R$ 90,00")
        nenhum("Extrato", "22/12 Compra cancelada LOJA X R$ 90,00")
        nenhum("Extrato", "22/12 Pagamento fatura cartão -R$ 1.200,00")
        nenhum("Extrato", "Hoje", "Pix agendado", "Ana Lima  R$ 50,00")
        nenhum("Extrato", "Hoje", "LOJA X  -R$ 90,00", "Recusada")
    }

    @Test fun statusNaoLevaOVizinho() {
        val r = parse("Extrato", "Hoje", "Pix agendado", "Ana Lima  R$ 50,00", "Padaria Sol  -R$ 9,00")
        assertEquals(listOf(900L), r.candidatos.map { it.valorCents })
        assertEquals(1, r.puladas.size)
        assertEquals(1, parse("Extrato", "22/12 Pix agendado enviado Ana -R$ 5,00").candidatos.size)
        assertEquals(1, parse("Extrato", "22/12 Pagamento de boleto -R$ 5,00").candidatos.size)
    }

    @Test fun comprovanteDeAgendamentoVemDesmarcado() {
        val r = parse("Comprovante de agendamento", "Pix agendado", "Valor R$ 100,00", "Para Ana Lima", "Data 05/01/2027")
        val c = r.candidatos.single()
        assertEquals(PrintParser.AVISO_NAO_CONCLUIDO, PrintParser.motivoParaDesmarcar(c, r.tipoPrint, hoje))
    }

    @Test fun comprovanteComumVemMarcado() {
        val r = parse("Comprovante de Pix", "Valor R$ 100,00", "Destino", "Nome Ana Lima", "23/12/2026 10:00")
        assertNull(PrintParser.motivoParaDesmarcar(r.candidatos.single(), r.tipoPrint, hoje))
    }

    @Test fun duvidosoOuFuturoVemDesmarcado() {
        val r = parse("Oi, me passa R$ 30,00")
        assertEquals(TipoPrint.DESCONHECIDO, r.tipoPrint)
        assertEquals(PrintParser.AVISO_DUVIDOSO, PrintParser.motivoParaDesmarcar(r.candidatos.single(), r.tipoPrint, hoje))
        val f = parse("Extrato", "24/12 Padaria Sol -R$ 9,00")
        assertEquals(PrintParser.AVISO_DATA_FUTURA, PrintParser.motivoParaDesmarcar(f.candidatos.single(), f.tipoPrint, hoje))
    }

    @Test fun umExistenteCasaComUmSo() {
        val c = Candidato(500, EXPENSE, "Padaria Sol", hoje, null, null, null, "Outros", null, Confianca.ALTA, emptyList())
        val e = Existente("1", 500, EXPENSE, "Padaria Sol", LocalDateTime.of(2026, 12, 23, 8, 0), false, true)
        assertEquals(
            listOf(Duplicidade.CERTO, Duplicidade.NOVO),
            DedupPrints.compararLote(listOf(c, c), listOf(e), hoje).map { it.duplicidade },
        )
        // "Já lançado" escolhe antes de "Parecido", mesmo vindo depois
        val outro = c.copy(descricao = "Outra coisa")
        assertEquals(
            listOf(Duplicidade.NOVO, Duplicidade.CERTO),
            DedupPrints.compararLote(listOf(outro, c), listOf(e), hoje).map { it.duplicidade },
        )
    }

    @Test fun categoriasENomes() {
        fun cat(s: String) = CategoryGuesser.guess(s, EXPENSE)
        assertEquals("Alimentação", cat("UBER EATS"))
        assertEquals("Alimentação", cat("CACAU SHOW"))
        assertEquals("Saúde", cat("POSTO DE SAUDE"))
        assertEquals("Saúde", cat("EXTRA FARMA"))
        assertEquals("Outros", cat("MERCADOPAGO *JOAO"))
        assertEquals("Outros", cat("Mercado Pago"))
        assertEquals("Mercado", cat("SUPERMERCADO PAGO MENOS"))
        assertEquals("Transporte", cat("UBER TRIP"))
        assertEquals("Compras", cat("MERCADO LIVRE"))
        assertTrue(NameQuality.prettify("SUPERMERCADO SAO JOSE S.A.").endsWith("S.A."))
    }
}
