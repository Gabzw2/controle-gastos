package br.casal.gastos.core.prints

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.LocalTime

class PrintTextoTest {
    private val hoje = LocalDate.of(2026, 12, 15)
    private fun l(s: String) = PrintTexto.preparar(s)

    @Test fun normalizaOcrDeReaisEZero() {
        assertEquals("R$ 45,90", l("RS 45,9O").n)
        assertEquals("R$ 45,00", l("R5 45,OO").n)
        assertEquals("R$ 1.000,00", l("R$1.OOO,00").n)
        assertEquals("Compra,Outros", l("Compra,Outros").n)
    }

    @Test fun dobrarPreservaComprimento() {
        val s = "Instituição AÇÃO Café"
        assertEquals(s.length, PrintTexto.dobrar(s).length)
        assertEquals("instituicao acao cafe", PrintTexto.dobrar(s))
    }

    @Test fun valoresComSinais() {
        val v = PrintTexto.valores(l("Uber  -R$ 23,45  +R$ 0,87  1.234,56"))
        assertEquals(listOf(2345L, 87L, 123456L), v.map { it.cents })
        assertEquals(listOf('-', '+', null), v.map { it.sinal })
    }

    @Test fun valorZeroEGiganteDescartados() {
        assertTrue(PrintTexto.valores(l("R$ 0,00")).isEmpty())
        assertTrue(PrintTexto.valores(l("R$ 99.999.999,99")).isEmpty())
    }

    @Test fun datasDiversas() {
        fun primeira(s: String) = PrintTexto.datas(l(s), hoje).firstOrNull()?.data
        assertEquals(LocalDate.of(2026, 12, 12), primeira("12 DEZ 2026 - 14:32:10"))
        assertEquals(LocalDate.of(2026, 12, 9), primeira("Chegou no dia 9 de dezembro"))
        assertEquals(LocalDate.of(2026, 11, 14), primeira("14 NOV  AMAZON"))
        assertEquals(LocalDate.of(2026, 3, 2), primeira("02 mar. 2026"))
        assertEquals(LocalDate.of(2026, 12, 13), primeira("anteontem"))
        assertNull(primeira("3/12"))
        assertNull(primeira("31/02/2026"))
        assertNull(primeira("2 outros produtos"))
        assertNull(primeira("10 marcas"))
    }

    @Test fun horaComSegundos() {
        val h = PrintTexto.hora(l("12 DEZ 2026 - 14:32:10"))!!
        assertEquals(LocalTime.of(14, 32), h.hora)
        assertEquals("14:32:10", "12 DEZ 2026 - 14:32:10".substring(h.range))
        assertNull(PrintTexto.hora(l("R$ 14,32")))
    }

    @Test fun parcelas() {
        assertEquals(2 to 10, PrintTexto.parcela(l("Parcela 2/10"), null)?.let { it.atual to it.total })
        assertEquals(null to 12, PrintTexto.parcela(l("em 12x sem juros"), null)?.let { it.atual to it.total })
        val nx = PrintTexto.parcela(l("3x R$ 83,00"), null)!!
        assertEquals(8300L, nx.valorParcelaCents)
        // "a/b" solto sem data no começo não é parcela; b fora de 2..48 também não
        assertNull(PrintTexto.parcela(l("AMAZON 3/12"), null))
        val linha = l("14/11  AMAZON 3/60")
        assertNull(PrintTexto.parcela(linha, PrintTexto.dataNoComeco(linha, PrintTexto.datas(linha, hoje))))
    }

    @Test fun cabecalhoSoDeData() {
        for (s in listOf("Hoje", "Seg, 14 dez", "Segunda-feira, 14 de dezembro", "12/12/2026", "Ontem - 10:00")) {
            val x = l(s)
            assertTrue(s, PrintTexto.soData(x, PrintTexto.datas(x, hoje), PrintTexto.hora(x)))
        }
        val y = l("Concluído • 12/12/2026 às 20:41")
        assertTrue(!PrintTexto.soData(y, PrintTexto.datas(y, hoje), PrintTexto.hora(y)))
    }

    @Test fun bancosPorInstituicao() {
        assertEquals("Nubank", Bancos.porInstituicao("NU PAGAMENTOS - IP"))
        assertEquals("Banco do Brasil", Bancos.porInstituicao("BCO DO BRASIL S.A."))
        assertEquals("Itaú", Bancos.porInstituicao("ITAÚ UNIBANCO S.A."))
        assertEquals("C6 Bank", Bancos.porInstituicao("BANCO C6 S.A."))
        assertEquals("Caixa", Bancos.porInstituicao("CAIXA ECONOMICA FEDERAL"))
        assertNull(Bancos.porInstituicao("BANCO DESCONHECIDO"))
    }
}
