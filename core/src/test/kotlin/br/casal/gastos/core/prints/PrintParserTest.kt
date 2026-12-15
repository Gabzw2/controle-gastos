package br.casal.gastos.core.prints

import br.casal.gastos.core.TransactionType.EXPENSE
import br.casal.gastos.core.TransactionType.INCOME
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.LocalTime

class PrintParserTest {
    private val hoje = LocalDate.of(2026, 12, 15)
    private fun d(dia: Int, mes: Int = 12, ano: Int = 2026) = LocalDate.of(ano, mes, dia)
    private fun parse(vararg linhas: String, nomes: List<String> = emptyList()) = PrintParser.parse(linhas.toList(), hoje, nomes)

    private val ex1 = arrayOf(
        "Comprovante de transferência", "12 DEZ 2026 - 14:32:10", "Valor  R$ 150,00", "Tipo de transferência  Pix",
        "Destino", "Nome  Maria Souza Lima", "Instituição  BCO DO BRASIL S.A.",
        "Origem", "Nome  João Pereira", "Instituição  NU PAGAMENTOS - IP",
    )

    // ---------- os 14 exemplos da spec ----------

    @Test fun ex01ComprovanteTransferenciaEnviada() {
        val r = parse(*ex1)
        assertEquals(TipoPrint.COMPROVANTE, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(15000L, c.valorCents)
        assertEquals(EXPENSE, c.tipo)
        assertEquals("Maria Souza Lima", c.descricao)
        assertEquals(d(12), c.data)
        assertEquals(LocalTime.of(14, 32), c.hora)
        assertEquals("Transferências", c.categoria)
        assertEquals("Nubank", c.banco)
        assertEquals(Confianca.ALTA, c.confianca)
    }

    @Test fun ex02ComprovanteComNomeDoUsuarioNoDestinoViraEntrada() {
        val c = parse(*ex1, nomes = listOf("Maria Souza")).candidatos.single()
        assertEquals(15000L, c.valorCents)
        assertEquals(INCOME, c.tipo)
        assertEquals("João Pereira", c.descricao)
        assertEquals("Pix recebido", c.categoria)
        assertEquals("Banco do Brasil", c.banco)
    }

    @Test fun ex03PixRecebido() {
        val r = parse("Pix recebido", "R$ 1.250,00", "De  ACME LTDA", "Data  10/12/2026 09:05")
        assertEquals(TipoPrint.COMPROVANTE, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(125000L, c.valorCents)
        assertEquals(INCOME, c.tipo)
        assertEquals("ACME LTDA", c.descricao)
        assertEquals(d(10), c.data)
        assertEquals(LocalTime.of(9, 5), c.hora)
        assertEquals("Pix recebido", c.categoria)
    }

    @Test fun ex04ExtratoComHojeEOntem() {
        val r = parse(
            "Extrato", "Hoje", "Transferência enviada", "Padaria do Zé", "R$ 18,50",
            "Ontem", "Compra no débito", "Supermercado Dia", "R$ 232,17",
            "Transferência recebida", "Ana Paula", "R$ 300,00", "Saldo do dia  R$ 1.204,33",
        )
        assertEquals(TipoPrint.EXTRATO, r.tipoPrint)
        assertEquals(1, r.ignoradas)
        assertEquals(3, r.candidatos.size)
        val (a, b, c) = r.candidatos
        assertEquals(listOf(1850L, EXPENSE, "Padaria do Zé", d(15)), listOf(a.valorCents, a.tipo, a.descricao, a.data))
        assertEquals(listOf(23217L, EXPENSE, "Supermercado Dia", d(14), "Mercado"), listOf(b.valorCents, b.tipo, b.descricao, b.data, b.categoria))
        assertEquals(listOf(30000L, INCOME, "Ana Paula", d(14)), listOf(c.valorCents, c.tipo, c.descricao, c.data))
        assertEquals(Confianca.ALTA, a.confianca)
    }

    @Test fun ex05ExtratoEstiloItau() {
        val r = parse(
            "12/12  PIX TRANSF MARIA S12/12  -50,00", "12/12  SISPAG SALARIO  4.200,00",
            "11/12  RSHOP-POSTO IPIRANG  -180,45", "SALDO DO DIA  3.969,55",
        )
        assertEquals(TipoPrint.EXTRATO, r.tipoPrint)
        assertEquals(1, r.ignoradas)
        val (a, b, c) = r.candidatos
        assertEquals(listOf(5000L, EXPENSE, "PIX TRANSF MARIA S", d(12)), listOf(a.valorCents, a.tipo, a.descricao, a.data))
        assertNull(a.parcelaAtual)
        assertEquals(listOf(420000L, INCOME, "SISPAG SALARIO", "Salário"), listOf(b.valorCents, b.tipo, b.descricao, b.categoria))
        assertEquals(listOf(18045L, EXPENSE, "RSHOP-POSTO IPIRANG", d(11), "Transporte"), listOf(c.valorCents, c.tipo, c.descricao, c.data, c.categoria))
    }

    @Test fun ex06SinalExplicitoComDiaDaSemana() {
        val r = parse("Seg, 14 dez", "Uber *Trip  -R$ 23,45", "Rendimento da conta  +R$ 0,87")
        val (a, b) = r.candidatos
        assertEquals(listOf(2345L, EXPENSE, "Uber *Trip", d(14), "Transporte"), listOf(a.valorCents, a.tipo, a.descricao, a.data, a.categoria))
        assertEquals(listOf(87L, INCOME, "Rendimento da conta", "Rendimentos"), listOf(b.valorCents, b.tipo, b.descricao, b.categoria))
    }

    @Test fun ex07FaturaDeCartao() {
        val r = parse(
            "Fatura de dezembro", "Vencimento 20/12/2026", "Total da fatura  R$ 1.830,40",
            "05/12  IFOOD *PIZZARIA BELLA  R$ 64,90", "06/12  MAGAZINE LUIZA  Parcela 2/10  R$ 129,90",
            "07/12  UBER *TRIP  R$ 23,45", "08/12  Pagamento recebido  -R$ 1.500,00",
            "09/12  Estorno NETFLIX.COM  -R$ 39,90", "Limite disponível  R$ 3.200,00",
        )
        assertEquals(TipoPrint.FATURA_CARTAO, r.tipoPrint)
        assertEquals(4, r.ignoradas)
        assertEquals(4, r.candidatos.size)
        val (a, b, c, e) = r.candidatos
        assertEquals(listOf(6490L, EXPENSE, "IFOOD *PIZZARIA BELLA", d(5), "Alimentação"), listOf(a.valorCents, a.tipo, a.descricao, a.data, a.categoria))
        assertEquals(listOf(12990L, EXPENSE, "MAGAZINE LUIZA", 2, 10, "Compras"), listOf(b.valorCents, b.tipo, b.descricao, b.parcelaAtual, b.parcelaTotal, b.categoria))
        assertTrue(b.avisos.contains(PrintParser.AVISO_PARCELA))
        assertEquals(listOf(2345L, EXPENSE, "UBER *TRIP"), listOf(c.valorCents, c.tipo, c.descricao))
        assertEquals(listOf(3990L, INCOME, "NETFLIX.COM", "Reembolso", d(9)), listOf(e.valorCents, e.tipo, e.descricao, e.categoria, e.data))
    }

    @Test fun ex08FaturaComParcelaSoltaEMesAbreviado() {
        val r = parse("Fatura atual", "Fechamento 28/11", "14 NOV  AMAZON MARKETPLACE 3/12  89,90")
        assertEquals(TipoPrint.FATURA_CARTAO, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(listOf(8990L, EXPENSE, "AMAZON MARKETPLACE", d(14, 11), 3, 12, "Compras"),
            listOf(c.valorCents, c.tipo, c.descricao, c.data, c.parcelaAtual, c.parcelaTotal, c.categoria))
    }

    @Test fun ex09PedidoDelivery() {
        val r = parse(
            "Pedido nº 4821", "Pizzaria Bella Napoli", "Concluído • 12/12/2026 às 20:41",
            "1x Pizza grande calabresa  R$ 62,00", "1x Refrigerante 2L  R$ 12,00", "Subtotal  R$ 74,00",
            "Taxa de entrega  R$ 6,99", "Desconto  -R$ 10,00", "Total  R$ 70,99",
        )
        assertEquals(TipoPrint.PEDIDO_DELIVERY, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(listOf(7099L, EXPENSE, "Pizzaria Bella Napoli", d(12), LocalTime.of(20, 41), "Alimentação", Confianca.ALTA),
            listOf(c.valorCents, c.tipo, c.descricao, c.data, c.hora, c.categoria, c.confianca))
    }

    @Test fun ex10PedidoLojaComDataDeEntregaEParcelamento() {
        val r = parse(
            "Compra #2000012345", "Chegou no dia 9 de dezembro", "Fone Bluetooth JBL Tune 520", "1 unidade",
            "Produto  R$ 249,00", "Frete  Grátis", "Total  R$ 249,00", "Mastercard **** 1234  3x R$ 83,00 sem juros",
            "Vendido por LOJAOFICIALJBL",
        )
        assertEquals(TipoPrint.PEDIDO_LOJA, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(listOf(24900L, EXPENSE, "Fone Bluetooth JBL Tune 520 - LOJAOFICIALJBL", d(9), 3, "Compras", Confianca.MEDIA),
            listOf(c.valorCents, c.tipo, c.descricao, c.data, c.parcelaTotal, c.categoria, c.confianca))
        assertNull(c.parcelaAtual)
        assertTrue(c.avisos.contains(ParserPedido.AVISO_DATA_ENTREGA))
    }

    @Test fun ex11ListaDePedidosDescartaCancelado() {
        val r = parse(
            "Meus pedidos", "Loja Oficial Xiaomi", "Carregador Turbo 33W", "x1  R$ 59,90", "Total do pedido: R$ 67,80",
            "Concluído", "Casa & Cia", "Jogo de toalhas 4 peças", "x1  R$ 89,00", "Total do pedido: R$ 89,00", "Cancelado",
        )
        assertEquals(TipoPrint.PEDIDO_LOJA, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(listOf(6780L, EXPENSE, "Loja Oficial Xiaomi", Confianca.MEDIA, "Compras"),
            listOf(c.valorCents, c.tipo, c.descricao, c.confianca, c.categoria))
        assertNull(c.data)
    }

    @Test fun ex12ComprovanteDeBoletoIgnoraVencimento() {
        val r = parse(
            "Comprovante de pagamento", "Beneficiário  CPFL ENERGIA", "Valor pago  R$ 187,32",
            "Data do pagamento  10/12/2026", "Vencimento  15/12/2026",
        )
        assertEquals(TipoPrint.COMPROVANTE, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(listOf(18732L, EXPENSE, "CPFL ENERGIA", d(10), "Moradia"), listOf(c.valorCents, c.tipo, c.descricao, c.data, c.categoria))
    }

    @Test fun ex13OcrSujoSemData() {
        val r = parse("Pix enviado", "RS 45,9O")
        val c = r.candidatos.single()
        assertEquals(listOf(4590L, EXPENSE, "Pix enviado", Confianca.BAIXA), listOf(c.valorCents, c.tipo, c.descricao, c.confianca))
        assertNull(c.data)
    }

    @Test fun ex14SoLimiteEPropaganda() {
        val r = parse("Limite disponível  R$ 5.000,00", "Pegue um empréstimo de até R$ 10.000,00")
        assertTrue(r.candidatos.isEmpty())
        assertEquals(2, r.ignoradas)
    }

    // ---------- bordas ----------

    @Test fun valorSemReaisNaoPegaCpfHoraNemNumeroDePedido() {
        val r = parse(
            "Extrato", "CPF 123.456.789-00", "Pedido 2000012345 às 14:32", "Agência 0001 Conta 12345-6",
            "14/12  Padaria Sol  -12,50",
        )
        assertEquals(1, r.candidatos.size)
        assertEquals(1250L, r.candidatos[0].valorCents)
        assertEquals("Padaria Sol", r.candidatos[0].descricao)
    }

    @Test fun milharSemCentavosNaoEValor() {
        val r = parse("Extrato", "14/12  Mercado Lua  1.234", "14/12  Mercado Sol  R$ 1.234")
        assertTrue(r.candidatos.isEmpty())
    }

    @Test fun valorComSinalUnicodeEEspacoDuro() {
        val r = parse("Extrato", "14/12  Padaria Sol  −R$ 45,90", "14/12  Feira  – 12,00")
        val (a, b) = r.candidatos
        assertEquals(listOf(4590L, EXPENSE, "Padaria Sol"), listOf(a.valorCents, a.tipo, a.descricao))
        assertEquals(listOf(1200L, EXPENSE), listOf(b.valorCents, b.tipo))
    }

    @Test fun sinalDepoisDoReais() {
        val c = parse("Extrato", "14/12  Padaria Sol  R$ -45,90").candidatos.single()
        assertEquals(EXPENSE, c.tipo)
        assertEquals(4590L, c.valorCents)
    }

    @Test fun reaisSeparadoDoNumeroPorEspacoEMilhar() {
        val c = parse("Extrato", "14/12  Aluguel  - R$ 1.800,00").candidatos.single()
        assertEquals(180000L, c.valorCents)
        assertEquals("Moradia", c.categoria)
    }

    @Test fun janeiroLidoEmDezembroNaoVaiParaOFuturo() {
        val c = parse("Extrato", "05/01  Padaria Sol  -10,00", "16/12  Cinema  -30,00").candidatos
        assertEquals(LocalDate.of(2026, 1, 5), c[0].data)
        // amanhã ainda é aceito (fuso, fatura do dia seguinte)
        assertEquals(LocalDate.of(2026, 12, 16), c[1].data)
    }

    @Test fun depoisDeAmanhaSemAnoVaiParaOAnoPassado() {
        val c = parse("Extrato", "20/12  Cinema  -30,00", "21/12  Teatro  -30,00").candidatos
        assertEquals(LocalDate.of(2025, 12, 20), c[0].data)
    }

    @Test fun ontemNaViradaDoMes() {
        val r = PrintParser.parse(listOf("Extrato", "Ontem", "Padaria Sol  -R$ 8,00"), LocalDate.of(2027, 1, 1))
        assertEquals(LocalDate.of(2026, 12, 31), r.candidatos.single().data)
    }

    @Test fun dataComAnoDeDoisDigitosEPorExtenso() {
        val c = parse("Extrato", "10/12/26  Padaria Sol  -8,00", "Seg, 9 de dezembro de 2026", "Feira  -5,00").candidatos
        assertEquals(d(10), c[0].data)
        assertEquals(d(9), c[1].data)
    }

    @Test fun cortaNa61aLinha() {
        val linhas = listOf("Extrato") + (1..70).map { "14/12  Loja $it  -${it},00" }
        val r = PrintParser.parse(linhas, hoje)
        assertEquals(PrintParser.MAX_CANDIDATOS, r.candidatos.size)
        assertEquals("Loja 60", r.candidatos.last().descricao)
    }

    @Test fun precoRiscadoValeOUltimo() {
        val c = parse("Extrato", "14/12  Tênis Corrida  de R$ 399,90 por R$ 299,90").candidatos.single()
        assertEquals(29990L, c.valorCents)
    }

    @Test fun pedidoIgnoraFreteECashback() {
        val c = parse(
            "Pedido #123", "Vendido por Loja X", "Camiseta Azul", "1 unidade  R$ 50,00", "Frete  R$ 12,00",
            "Cashback  R$ 5,00", "Total pago  R$ 62,00",
        ).candidatos.single()
        assertEquals(6200L, c.valorCents)
        assertEquals("Camiseta Azul - Loja X", c.descricao)
    }

    @Test fun pedidoSemTotalUsaParcelasVezesValor() {
        val r = parse("Compra #77", "Notebook Gamer", "1 unidade", "Frete  Grátis", "10x de R$ 350,00 sem juros")
        val c = r.candidatos.single()
        assertEquals(350000L, c.valorCents)
        assertEquals(10, c.parcelaTotal)
    }

    @Test fun pedidoCanceladoUnicoNaoGeraCandidato() {
        val r = parse("Pedido nº 99", "Lanchonete Boa", "Pedido cancelado", "2 itens", "Total  R$ 40,00")
        assertTrue(r.candidatos.isEmpty())
    }

    @Test fun subtituloDebaixoDoValorMarcaMedia() {
        val r = parse("Extrato", "Hoje", "Pix enviado  -R$ 50,00", "Joana Dark", "Ontem", "Pix enviado  -R$ 10,00")
        val (a, b) = r.candidatos
        assertEquals("Joana Dark", a.descricao)
        assertEquals(Confianca.MEDIA, a.confianca)
        assertEquals("Pix enviado", b.descricao)
        assertEquals(Confianca.BAIXA, b.confianca)
        assertEquals(d(14), b.data)
    }

    @Test fun extratoSemSinalComOutroNegativoViraEntrada() {
        val r = parse("Extrato", "14/12  Fulano de Tal  100,00", "14/12  Padaria Sol  -10,00")
        val a = r.candidatos[0]
        assertEquals(INCOME, a.tipo)
        assertEquals(Confianca.MEDIA, a.confianca)
    }

    @Test fun extratoSemSinalNemPalavraEGastoBaixa() {
        val r = parse("Extrato", "14/12  Fulano de Tal  100,00")
        assertEquals(EXPENSE, r.candidatos.single().tipo)
        assertEquals(Confianca.BAIXA, r.candidatos.single().confianca)
    }

    @Test fun faturaComParcelaPorExtensoECredito() {
        val r = parse("Fatura de novembro", "Fechamento 28/11", "10/11  LOJAS RENNER  parcela 1 de 3  R$ 100,00", "11/11  Ajuste  -R$ 5,00")
        val (a, b) = r.candidatos
        assertEquals(listOf(1, 3), listOf(a.parcelaAtual, a.parcelaTotal))
        assertEquals("LOJAS RENNER", a.descricao)
        assertEquals(INCOME, b.tipo)
    }

    @Test fun parcelaComZeroAEsquerdaNaFatura() {
        val c = parse("Fatura atual", "Vencimento 10/01", "05/12  SHOPEE  01/06  R$ 40,00").candidatos.single()
        assertEquals(listOf(1, 6), listOf(c.parcelaAtual, c.parcelaTotal))
        assertEquals("SHOPEE", c.descricao)
    }

    @Test fun printVazioOuSoLixo() {
        assertTrue(PrintParser.parse(emptyList(), hoje).candidatos.isEmpty())
        val r = parse("  ", "Minha conta", "R$ ••••")
        assertEquals(TipoPrint.DESCONHECIDO, r.tipoPrint)
        assertTrue(r.candidatos.isEmpty())
    }

    @Test fun comprovanteComParaNaMesmaLinha() {
        val r = parse("Pix enviado", "Para  Carlos Alberto", "R$ 80,00", "15/12/2026 - 08:10")
        assertEquals(TipoPrint.COMPROVANTE, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(listOf(8000L, EXPENSE, "Carlos Alberto", d(15), LocalTime.of(8, 10), "Transferências"),
            listOf(c.valorCents, c.tipo, c.descricao, c.data, c.hora, c.categoria))
    }

    @Test fun comprovanteSemNomeUsaOperacaoComConfiancaMenor() {
        val c = parse("Comprovante Pix", "Valor  R$ 12,00").candidatos.single()
        assertEquals("Pix enviado", c.descricao)
        assertEquals(Confianca.BAIXA, c.confianca)
    }

    @Test fun deteccaoDeExtratoPorDuasLinhasDeData() {
        val r = parse("12/12  Padaria Sol  -8,00", "13/12  Feira  -5,00")
        assertEquals(TipoPrint.EXTRATO, r.tipoPrint)
    }

    @Test fun horaComHNoMeio() {
        val c = parse("Extrato", "14/12 08h15  Padaria Sol  -8,00").candidatos.single()
        assertEquals(LocalTime.of(8, 15), c.hora)
        assertEquals("Padaria Sol", c.descricao)
    }
}

class PrintParserListasDePixTest {
    private val hoje = LocalDate.of(2026, 12, 15)

    @Test fun listaDeAtividadesComParaEDeNaoViraComprovante() {
        val r = PrintParser.parse(
            listOf(
                "Atividade", "Hoje", "Pix enviado", "Para Fulano de Tal", "- R$ 50,00",
                "Pix recebido", "De Ciclano Souza", "R$ 20,00", "Ontem", "Pix enviado", "Para Beltrano", "- R$ 7,00",
            ),
            hoje,
        )
        assertEquals(TipoPrint.EXTRATO, r.tipoPrint)
        assertEquals(listOf("Fulano de Tal", "Ciclano Souza", "Beltrano"), r.candidatos.map { it.descricao })
        assertEquals(listOf(EXPENSE, INCOME, EXPENSE), r.candidatos.map { it.tipo })
        assertEquals(listOf(hoje, hoje, hoje.minusDays(1)), r.candidatos.map { it.data })
    }

    @Test fun verComprovanteNaListaNaoViraDescricaoNemComprovante() {
        val r = PrintParser.parse(
            listOf("Histórico", "14 DEZ", "Transferência enviada", "Maria Lima", "R$ 30,00", "Ver comprovante",
                "Compra no débito", "Padaria Sol", "R$ 9,90", "Ver comprovante", "Compra no débito", "R$ 4,00"),
            hoje,
        )
        assertEquals(TipoPrint.EXTRATO, r.tipoPrint)
        assertEquals(listOf("Maria Lima", "Padaria Sol", "Compra no débito"), r.candidatos.map { it.descricao })
    }
}

class PrintParserRevisaoTest {
    private val hoje = LocalDate.of(2026, 12, 15)
    private fun parse(vararg linhas: String) = PrintParser.parse(linhas.toList(), hoje)

    // ---------- revisão: direção do comprovante só pelo título ----------

    @Test fun comprovanteDeEnvioComDadosDeQuemRecebeuContinuaGasto() {
        val r = parse(
            "Comprovante de Pix", "Pix enviado", "R$ 80,00", "12/12/2026 - 10:15",
            "Dados de quem recebeu", "Nome  Maria Souza", "Instituição  ITAU UNIBANCO",
            "Dados de quem pagou", "Nome  João Pereira", "Instituição  NU PAGAMENTOS - IP",
        )
        assertEquals(TipoPrint.COMPROVANTE, r.tipoPrint)
        val c = r.candidatos.single()
        assertEquals(EXPENSE, c.tipo)
        assertEquals(8000L, c.valorCents)
        assertEquals("Maria Souza", c.descricao)
        assertEquals("Nubank", c.banco)
    }

    @Test fun comprovanteVoceRecebeuComQuemPagouViraGanho() {
        val r = parse(
            "Comprovante", "Você recebeu um Pix", "R$ 80,00", "12/12/2026 10:15",
            "Quem pagou", "Maria Souza", "CPF ***.123.456-**",
            "Quem recebeu", "João Pereira", "Instituição  NU PAGAMENTOS - IP",
        )
        val c = r.candidatos.single()
        assertEquals(INCOME, c.tipo)
        assertEquals("Maria Souza", c.descricao)
        assertEquals("Nubank", c.banco)
    }

    @Test fun dadosDoRecebedorEDoPagadorSaoRotulosDeLado() {
        val c = parse(
            "Comprovante de transferência", "Transferência enviada", "Valor  R$ 45,00", "10/12/2026 08:00",
            "Dados do recebedor", "Nome  Padaria Central", "Dados do pagador", "Nome  João Pereira",
        ).candidatos.single()
        assertEquals(EXPENSE, c.tipo)
        assertEquals("Padaria Central", c.descricao)
    }

    // ---------- revisão: palavras de operação x nome do estabelecimento ----------

    @Test fun compraNoDebitoEmDepositoDeBebidasEhGasto() {
        val c = parse("Extrato", "12/12  Compra no débito · Depósito de Bebidas  45,90", "13/12  Mercado Bom  10,00").candidatos.first()
        assertEquals(4590L, c.valorCents)
        assertEquals(EXPENSE, c.tipo)
    }

    @Test fun palavraDeGanhoSoNaParteDeOperacao() {
        assertEquals(EXPENSE, PrintParser.tipoPorPalavra(PrintTexto.preparar("Compra no débito · Depósito de Bebidas").f))
        assertEquals(INCOME, PrintParser.tipoPorPalavra(PrintTexto.preparar("Depósito recebido · Fulano").f))
        assertEquals(INCOME, PrintParser.tipoPorPalavra(PrintTexto.preparar("12/12 Salário ACME").f))
        assertEquals(INCOME, PrintParser.tipoPorPalavra(PrintTexto.preparar("Cashback").f))
        assertNull(PrintParser.tipoPorPalavra(PrintTexto.preparar("Bar Rendimento").f))
        assertEquals(INCOME, PrintParser.tipoPorPalavra(PrintTexto.preparar("Estorno de compra").f))
    }

    // ---------- revisão: linhas puladas ----------

    @Test fun emprestimoComDataEValorNaoEhPulado() {
        val r = parse("Extrato", "12/12  Pix empréstimo Fulano  -50,00", "13/12  Mercado Bom  -10,00")
        assertEquals(2, r.candidatos.size)
        assertEquals(5000L, r.candidatos.first().valorCents)
        assertEquals(0, r.ignoradas)
    }

    @Test fun ignorarTemFronteiraADireita() {
        // "totalmente"/"limitesse" não são "total"/"limite"
        val r = parse("Extrato", "12/12  Totalmente Natural  -30,00", "13/12  Mercado Bom  -10,00")
        assertEquals(2, r.candidatos.size)
        assertEquals(0, r.ignoradas)
    }

    @Test fun linhasPuladasComValorVoltamParaIncluir() {
        val r = parse("Extrato", "12/12  Mercado Bom  -10,00", "Saldo do dia  R$ 1.204,33", "13/12  Padaria  -5,00")
        assertEquals(2, r.candidatos.size)
        assertEquals(1, r.ignoradas)
        val p = r.puladas.single()
        assertEquals(120433L, p.valorCents)
        assertEquals(Confianca.BAIXA, p.confianca)
        assertEquals(listOf(PrintParser.AVISO_PULADA), p.avisos)
    }

    // ---------- revisão: dois valores na linha ----------

    @Test fun doisValoresSemSinalUsaOPrimeiroComConfiancaBaixa() {
        val r = parse("Extrato", "12/12 PIX MARIA 50,00 1.234,56", "13/12 PIX JOAO 20,00 1.214,56")
        val c = r.candidatos.first()
        assertEquals(5000L, c.valorCents)
        assertEquals(Confianca.BAIXA, c.confianca)
        assertTrue(c.avisos.contains(PrintParser.AVISO_VALOR))
    }

    @Test fun doisValoresPrefereOComSinal() {
        val c = parse("Extrato", "12/12 PIX MARIA 1.234,56 -50,00", "13/12 PIX JOAO -20,00").candidatos.first()
        assertEquals(5000L, c.valorCents)
        assertEquals(EXPENSE, c.tipo)
        assertTrue(c.avisos.none { it == PrintParser.AVISO_VALOR })
    }

    @Test fun deVirgulaPorUsaOUltimo() {
        val c = parse("Extrato", "12/12 Loja X de R$ 99,90 por R$ 79,90", "13/12 Loja Y 10,00").candidatos.first()
        assertEquals(7990L, c.valorCents)
    }
}
