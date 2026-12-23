package br.casal.gastos.core.treinador

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.YearMonth

class RecorrenciaTest {
    private val dez = YearMonth.of(2026, 12)
    private fun gasto(tx: String = "t1", nome: String = "Internet", valor: Long = 10_000, mes: YearMonth = dez, cat: String = "Moradia") =
        GastoRecorrente(tx, nome, valor, cat, mes)
    private fun conta(id: String = "c1", nome: String = "Internet", valor: Long = 10_000, ativa: Boolean = true, paga: String? = null) =
        ContaRecorrente(id, nome, valor, 10, "Moradia", ativa, paga)
    private fun achar(tx: String, nome: String, contas: List<ContaRecorrente>, valor: Long = 10_000) =
        Recorrencia.contaDo(tx, nome, valor, contas) { it }?.id

    @Test fun achaPeloVinculoAntesDoNome() {
        val contas = listOf(conta("a"), conta("b", nome = "Outra", paga = "2026-12|tx:t1"))
        assertEquals("b", achar("t1", "Internet", contas))
        assertEquals("a", achar("t2", " internet ", contas))
        assertNull(achar("t2", "Luz", contas))
        assertNull(achar("t2", "  ", listOf(conta(nome = ""))))
    }

    @Test fun nomeRepetidoPrefereAtivaEDepoisMesmoValor() {
        val contas = listOf(conta("pausada", ativa = false), conta("outroValor", valor = 5), conta("certa"))
        assertEquals("certa", achar("t", "Internet", contas))
        assertEquals("outroValor", achar("t", "Internet", contas.dropLast(1)))
    }

    @Test fun contaNovaJaNascePagaPeloProprioGasto() {
        val c = Recorrencia.aoMarcar(null, "novo", null, gasto(), 10, dez)
        assertEquals(ContaRecorrente("novo", "Internet", 10_000, 10, "Moradia", true, "2026-12|tx:t1"), c)
    }

    @Test fun gastoDeMesPassadoNaoPagaOMesAtual() {
        assertNull(Recorrencia.aoMarcar(null, "n", null, gasto(mes = dez.minusMonths(1)), 10, dez).pagaMes)
    }

    @Test fun naoTrocaOPagamentoJaRegistradoNoMes() {
        assertEquals("2026-12|lancado", Recorrencia.aoMarcar(conta(paga = "2026-12|lancado"), "n", null, gasto(), 10, dez).pagaMes)
        val futuro = gasto(mes = dez.plusMonths(1))
        assertEquals("2026-12|lancado", Recorrencia.aoMarcar(conta(paga = "2026-12|lancado"), "n", null, futuro, 10, dez).pagaMes)
    }

    @Test fun pausadaVoltaComOsDadosNovos() {
        val c = Recorrencia.aoMarcar(conta(valor = 1, ativa = false, paga = "2026-10"), "n", gasto(), gasto(), 5, dez)
        assertTrue(c.ativa)
        assertEquals("c1", c.id)
        assertEquals(10_000L, c.valorCents)
        assertEquals(5, c.diaVencimento)
    }

    @Test fun edicaoSoLevaOQueMudou() {
        val c = conta(valor = 9_000, paga = "2026-12|tx:t1")
        assertEquals(9_000L, Recorrencia.aoMarcar(c, "n", gasto(), gasto(), 10, dez).valorCents) // só mexeu na observação
        assertEquals(12_000L, Recorrencia.aoMarcar(c, "n", gasto(), gasto(valor = 12_000), 10, dez).valorCents)
        assertEquals("Fibra", Recorrencia.aoMarcar(c, "n", gasto(), gasto(nome = "Fibra"), 10, dez).nome)
    }

    @Test fun corrigirMesAntigoNaoMudaOsProximos() {
        val velho = dez.minusMonths(2)
        val c = Recorrencia.aoMarcar(conta(paga = "2026-12"), "n", gasto(mes = velho), gasto(valor = 1, mes = velho), 10, dez)
        assertEquals(conta(paga = "2026-12"), c)
    }
}
