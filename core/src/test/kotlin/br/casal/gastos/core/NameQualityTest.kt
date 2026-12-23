package br.casal.gastos.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class NameQualityTest {
    @Test fun pagGatewayEstranho() = assertTrue(NameQuality.isStrange("PAG*JOSEFADASILVA"))
    @Test fun mercadoNaoEstranho() = assertFalse(NameQuality.isStrange("MERCADO BOM PRECO"))
    @Test fun ifdEstranho() = assertTrue(NameQuality.isStrange("IFD*IFOOD.COM AGENCIA"))
    @Test fun pessoaNaoEstranha() = assertFalse(NameQuality.isStrange("MARIA SILVA"))
    @Test fun mpEstranho() = assertTrue(NameQuality.isStrange("MP*LOJADOZE"))
    @Test fun pgEspacoEstranho() = assertTrue(NameQuality.isStrange("PG *PADARIA"))
    @Test fun ecEspacoEstranho() = assertTrue(NameQuality.isStrange("EC *CAFE"))
    @Test fun ltdaSozinhoEstranho() = assertTrue(NameQuality.isStrange("LTDA"))
    @Test fun muitosDigitosEstranho() = assertTrue(NameQuality.isStrange("LOJA 12345"))
    @Test fun poucasLetrasEstranho() = assertTrue(NameQuality.isStrange("AB"))
    @Test fun siglaSemVogalEstranha() = assertTrue(NameQuality.isStrange("BRB"))
    @Test fun vazioEstranho() = assertTrue(NameQuality.isStrange("  "))
    @Test fun empresaComLtdaNaoEstranha() = assertFalse(NameQuality.isStrange("PADARIA PAO QUENTE LTDA"))

    @Test fun prettifyMercado() = assertEquals("Mercado Bom Preco", NameQuality.prettify("MERCADO BOM PRECO"))
    @Test fun prettifyPreposicoes() = assertEquals("Casa do Pao de Queijo", NameQuality.prettify("CASA DO PAO DE QUEIJO"))
    @Test fun prettifyGateway() = assertEquals("Josefadasilva", NameQuality.prettify("PAG*JOSEFADASILVA"))
    @Test fun prettifyIfood() = assertEquals("Ifood.com Agencia", NameQuality.prettify("IFD*IFOOD.COM AGENCIA"))
    @Test fun prettifySufixoENumero() = assertEquals("Padaria Estrela", NameQuality.prettify("PADARIA ESTRELA LTDA 123"))
    @Test fun prettifyMantemCaixaMista() = assertEquals("Maria Silva", NameQuality.prettify("Maria Silva"))
    @Test fun prettifySoSufixo() = assertEquals("LTDA", NameQuality.prettify("LTDA"))

    @Test fun normalizeKeySemAcentos() = assertEquals("padaria sao joao", NameQuality.normalizeKey("  PADARIA São-João! "))
    @Test fun normalizeKeyGateway() = assertEquals("pag josefadasilva", NameQuality.normalizeKey("PAG*JOSEFADASILVA"))

    @Test fun textoGenericoNaoViraMemoria() {
        for (t in listOf("Pix recebido", "Compra aprovada", "Pagamento realizado", "Transferência enviada", ""))
            assertEquals(t, null, NameQuality.chaveDaMemoria(t, TransactionType.EXPENSE))
    }
    @Test fun memoriaIgnoraCaixaEAcento() = assertEquals(
        NameQuality.chaveDaMemoria("PADARIA SÃO JOÃO", TransactionType.EXPENSE),
        NameQuality.chaveDaMemoria("padaria sao joao", TransactionType.EXPENSE),
    )
    @Test fun memoriaSeparaGastoDeGanho() = assertFalse(
        NameQuality.chaveDaMemoria("MARIA SILVA", TransactionType.EXPENSE) ==
            NameQuality.chaveDaMemoria("MARIA SILVA", TransactionType.INCOME),
    )
}
