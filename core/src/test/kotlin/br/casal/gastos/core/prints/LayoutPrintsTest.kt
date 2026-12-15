package br.casal.gastos.core.prints

import br.casal.gastos.core.TransactionType
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate

class LayoutPrintsTest {
    private fun caixa(t: String, esq: Int, topo: Int, altura: Int = 40, largura: Int = 300) =
        LinhaOcr(t, esq, topo, esq + largura, topo + altura)

    @Test fun duasColunasViramUmaLinha() {
        val r = LayoutPrints.linhasVisuais(listOf(caixa("R$ 18,50", 800, 100), caixa("Padaria do Zé", 40, 102)))
        assertEquals(listOf("Padaria do Zé  R$ 18,50"), r)
    }

    @Test fun ordemPorTopo() {
        val r = LayoutPrints.linhasVisuais(listOf(caixa("terceira", 40, 300), caixa("primeira", 40, 100), caixa("segunda", 40, 200)))
        assertEquals(listOf("primeira", "segunda", "terceira"), r)
    }

    @Test fun caixasLevementeDesalinhadas() {
        // centros a 20 px (< 0,6 x 40 = 24) ficam juntos; a 30 px (> 24) separam
        val r = LayoutPrints.linhasVisuais(
            listOf(
                caixa("Uber *Trip", 40, 100), caixa("-R$ 23,45", 800, 120),
                caixa("Rendimento", 40, 200), caixa("+R$ 0,87", 800, 230),
            ),
        )
        assertEquals(listOf("Uber *Trip  -R$ 23,45", "Rendimento", "+R$ 0,87"), r)
    }

    @Test fun listaVaziaECaixasEmBranco() {
        assertTrue(LayoutPrints.linhasVisuais(emptyList()).isEmpty())
        assertTrue(LayoutPrints.linhasVisuais(listOf(caixa("   ", 0, 0))).isEmpty())
    }

    @Test fun tresColunasNaMesmaLinhaOrdenadasPelaEsquerda() {
        val r = LayoutPrints.linhasVisuais(listOf(caixa("-50,00", 900, 10), caixa("12/12", 10, 12), caixa("PIX TRANSF MARIA", 200, 8)))
        assertEquals(listOf("12/12  PIX TRANSF MARIA  -50,00"), r)
    }

    @Test fun linhaVisualAlimentaOParser() {
        val ocr = listOf(
            caixa("Extrato", 40, 20), caixa("Hoje", 40, 120),
            caixa("Padaria do Zé", 40, 200), caixa("- R$ 18,50", 800, 205),
            caixa("Saldo do dia", 40, 300), caixa("R$ 1.204,33", 800, 298),
        )
        val r = PrintParser.parse(LayoutPrints.linhasVisuais(ocr), LocalDate.of(2026, 12, 15))
        val c = r.candidatos.single()
        assertEquals(1850L, c.valorCents)
        assertEquals(TransactionType.EXPENSE, c.tipo)
        assertEquals("Padaria do Zé", c.descricao)
        assertEquals(1, r.ignoradas)
    }
}
