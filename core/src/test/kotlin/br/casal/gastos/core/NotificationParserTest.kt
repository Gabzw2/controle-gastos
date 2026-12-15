package br.casal.gastos.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class NotificationParserTest {
    private val now = 1_700_000_000_000L
    private fun n(pkg: String, title: String, text: String) = BankNotification(pkg, title, text, now)

    @Test fun nubankCompra() {
        val r = NotificationParser.parse(n("com.nu.production", "Compra aprovada",
            "Compra de R$ 45,90 APROVADA em PADARIA PAO QUENTE para o cartão com final 1234."))!!
        assertEquals(4590L, r.amountCents)
        assertEquals(TransactionType.EXPENSE, r.type)
        assertEquals("PADARIA PAO QUENTE", r.description)
        assertEquals("Nubank", r.bankName)
        assertEquals("Alimentação", r.category)
        assertEquals(now, r.occurredAtMillis)
        assertEquals(NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, now, "PADARIA PAO QUENTE"), r.dedupKey)
    }

    @Test fun nubankRecebida() {
        val r = NotificationParser.parse(n("com.nu.production", "Transferência recebida",
            "Você recebeu uma transferência de R$ 150,00 de MARIA SILVA."))!!
        assertEquals(15000L, r.amountCents)
        assertEquals(TransactionType.INCOME, r.type)
        assertEquals("MARIA SILVA", r.description)
        assertEquals("Pix recebido", r.category)
    }

    @Test fun itauCompra() {
        val r = NotificationParser.parse(n("com.itau", "Itaú",
            "Compra aprovada no cartão final 1234: R$ 32,50 em MERCADO BOM PRECO em 11/12 às 10:22"))!!
        assertEquals(3250L, r.amountCents)
        assertEquals("MERCADO BOM PRECO", r.description)
        assertEquals("Mercado", r.category)
        assertEquals("Itaú", r.bankName)
    }

    @Test fun interPixEnviado() {
        val r = NotificationParser.parse(n("br.com.intermedium", "Pix enviado",
            "Você enviou um Pix de R$ 20,00 para JOAO SOUZA"))!!
        assertEquals(2000L, r.amountCents)
        assertEquals(TransactionType.EXPENSE, r.type)
        assertEquals("JOAO SOUZA", r.description)
        assertEquals("Transferências", r.category)
    }

    @Test fun propagandaIgnorada() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Oferta", "Ganhe R$ 50 de cashback")))
    }
    @Test fun faturaIgnorada() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Fatura", "Sua fatura fechou: R$ 1.200,00")))
    }
    @Test fun recusadaIgnorada() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Compra", "Compra de R$ 10,00 recusada")))
    }
    @Test fun appForaDaLista() {
        assertNull(NotificationParser.parse(n("com.whatsapp", "Compra aprovada", "Compra de R$ 10,00 em LOJA")))
    }
    @Test fun semValor() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Compra aprovada", "Compra aprovada")))
    }
    @Test fun semPalavraDeTipo() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Aviso", "Seu saldo é R$ 100,00")))
    }
    @Test fun descricaoLimitada() {
        val r = NotificationParser.parse(n("com.nu.production", "Compra aprovada",
            "Compra de R$ 10,00 APROVADA em " + "A".repeat(100) + " para o cartão"))
        assertNotNull(r)
        assertEquals(60, r!!.description.length)
    }
    @Test fun fallbackTitulo() {
        val r = NotificationParser.parse(n("com.picpay", "Pagamento realizado", "Pagamento de R$ 12,00 efetuado"))!!
        assertEquals("Pagamento realizado", r.description)
    }

    // ---- classificação ----
    @Test fun pixRecebidoDePessoaEhGanho() {
        val r = NotificationParser.parse(n("com.nu.production", "Pix recebido",
            "Maria Silva enviou um Pix de R$ 80,00 para você"))!!
        assertEquals(TransactionType.INCOME, r.type)
        assertEquals(8000L, r.amountCents)
        assertEquals("Maria Silva", r.description)
    }
    @Test fun voceRecebeuPix() {
        val r = NotificationParser.parse(n("br.com.intermedium", "Pix recebido", "Você recebeu um Pix de R$ 35,00 de CARLOS LIMA"))!!
        assertEquals(TransactionType.INCOME, r.type)
        assertEquals("CARLOS LIMA", r.description)
    }
    @Test fun estornoEhGanhoReembolso() {
        val r = NotificationParser.parse(n("com.nu.production", "Compra estornada",
            "O estabelecimento LOJA XYZ estornou R$ 59,90 da sua compra"))!!
        assertEquals(TransactionType.INCOME, r.type)
        assertEquals(5990L, r.amountCents)
        assertEquals("Reembolso", r.category)
    }
    @Test fun estornoComEmLoja() {
        val r = NotificationParser.parse(n("br.com.bb.android", "Estorno", "Estorno de R$ 20,00 em PADARIA SOL creditado"))!!
        assertEquals(TransactionType.INCOME, r.type)
    }
    @Test fun pagamentoDeFaturaIgnorado() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Pagamento da fatura", "Pagamento da fatura de R$ 1.500,00 recebido")))
        assertNull(NotificationParser.parse(n("com.itau", "Fatura paga", "Sua fatura paga R$ 800,00")))
        assertNull(NotificationParser.parse(n("br.com.intermedium", "Fatura", "Pagamento de fatura realizado: R$ 300,00")))
    }
    @Test fun voceE_pagouPicPay() {
        val r = NotificationParser.parse(n("com.picpay", "Pagamento enviado", "Você pagou R$ 30,00 para LANCHES DO ZE"))!!
        assertEquals(TransactionType.EXPENSE, r.type)
        assertEquals(3000L, r.amountCents)
        assertEquals("LANCHES DO ZE", r.description)
    }
    @Test fun pixRealizado() {
        val r = NotificationParser.parse(n("com.c6bank.app", "Pix realizado", "Pix realizado de R$ 120,00 para ANA PEREIRA"))!!
        assertEquals(TransactionType.EXPENSE, r.type)
        assertEquals("ANA PEREIRA", r.description)
    }
    @Test fun limiteComCompraNaoIgnora() {
        val r = NotificationParser.parse(n("com.nu.production", "Compra aprovada",
            "Compra de R$ 45,90 APROVADA em PADARIA SOL. Limite disponível: R$ 2.000,00"))!!
        assertEquals(4590L, r.amountCents)
        assertEquals("PADARIA SOL", r.description)
    }
    @Test fun limiteSozinhoIgnora() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Limite", "Seu limite disponível é R$ 2.000,00")))
    }
    @Test fun venceSozinhoIgnora() {
        assertNull(NotificationParser.parse(n("com.itau", "Boleto", "Seu boleto de R$ 250,00 vence amanhã")))
    }
    @Test fun tokenIgnora() {
        assertNull(NotificationParser.parse(n("com.itau", "Token", "Use o token 123456 para confirmar a operação de R$ 50,00")))
    }
    @Test fun compraComVenceNaoIgnora() {
        val r = NotificationParser.parse(n("com.nu.production", "Compra aprovada", "Compra de R$ 10,00 em LOJA A. Fatura vence dia 10"))!!
        assertEquals(1000L, r.amountCents)
    }
    @Test fun valorZeroIgnora() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Compra aprovada", "Compra de R$ 0,00 em LOJA")))
    }

    // ---- parcelado ----
    @Test fun parceladoTotalPrimeiro() {
        val r = NotificationParser.parse(n("com.nu.production", "Compra aprovada",
            "Compra de R$ 300,00 APROVADA em MAGAZINE LUIZA em 3x de R$ 100,00 no cartão final 1234"))!!
        assertEquals(30000L, r.amountCents)
        assertEquals("MAGAZINE LUIZA", r.description)
    }
    @Test fun parceladoSoParcela() {
        val r = NotificationParser.parse(n("com.itau", "Itaú",
            "Compra aprovada no cartão final 1234: em 3x de R$ 10,00 em LOJA DO JOAO em 11/12 às 10:22"))!!
        assertEquals(3000L, r.amountCents)
        assertEquals("LOJA DO JOAO", r.description)
    }
    @Test fun parceladoVezes() {
        val r = NotificationParser.parse(n("com.bradesco", "Bradesco",
            "Compra aprovada em CASAS BAHIA em 6 vezes de R$ 50,00"))!!
        assertEquals(30000L, r.amountCents)
        assertEquals("CASAS BAHIA", r.description)
    }

    // ---- bancos ----
    @Test fun bradescoCompra() {
        val r = NotificationParser.parse(n("com.bradesco", "Bradesco Cartões",
            "Compra aprovada no cartão final 5678 - R$ 89,90 - FARMACIA SAO JOAO - 12/12 às 14:05"))
        // sem " em ": cai no título como descrição, mas valor e tipo corretos
        assertEquals(8990L, r!!.amountCents)
        assertEquals(TransactionType.EXPENSE, r.type)
    }
    @Test fun bancoDoBrasilCompra() {
        val r = NotificationParser.parse(n("br.com.bb.android", "BB", "Compra aprovada de R$ 154,30 em SUPERMERCADO ALFA no cartão final 4321."))!!
        assertEquals(15430L, r.amountCents)
        assertEquals("SUPERMERCADO ALFA", r.description)
        assertEquals("Banco do Brasil", r.bankName)
        assertEquals("Mercado", r.category)
    }
    @Test fun bancoDoBrasilPixRecebido() {
        val r = NotificationParser.parse(n("br.com.bb.android", "Pix recebido", "Você recebeu um Pix de R$ 1.000,00 de PEDRO ALVES."))!!
        assertEquals(TransactionType.INCOME, r.type)
        assertEquals(100000L, r.amountCents)
        assertEquals("PEDRO ALVES", r.description)
    }
    @Test fun caixaPixEnviado() {
        val r = NotificationParser.parse(n("br.com.gabba.Caixa", "CAIXA", "Pix enviado: você transferiu R$ 75,00 para LUCIA MENDES"))!!
        assertEquals(TransactionType.EXPENSE, r.type)
        assertEquals(7500L, r.amountCents)
        assertEquals("LUCIA MENDES", r.description)
        assertEquals("Caixa", r.bankName)
    }
    @Test fun caixaCompraDebito() {
        val r = NotificationParser.parse(n("br.com.gabba.Caixa", "CAIXA", "Compra no débito de R$ 23,40 em PADARIA CENTRAL"))!!
        assertEquals(2340L, r.amountCents)
        assertEquals("PADARIA CENTRAL", r.description)
    }
    @Test fun santanderCompra() {
        val r = NotificationParser.parse(n("com.santander.app", "Santander", "Compra aprovada R$ 67,80 em POSTO IPIRANGA no cartão final 9876 em 11/12"))!!
        assertEquals(6780L, r.amountCents)
        assertEquals("POSTO IPIRANGA", r.description)
        assertEquals("Transporte", r.category)
    }
    @Test fun c6Compra() {
        val r = NotificationParser.parse(n("com.c6bank.app", "Compra aprovada", "Compra de R$ 19,90 aprovada em NETFLIX.COM no C6 Carbon final 1111"))!!
        assertEquals(1990L, r.amountCents)
        assertEquals("NETFLIX.COM", r.description)
        assertEquals("Assinaturas", r.category)
    }
    @Test fun picpayPagamentoComEm() {
        val r = NotificationParser.parse(n("com.picpay", "PicPay", "Você pagou R$ 30,00 em RESTAURANTE DA VOVO"))!!
        assertEquals(TransactionType.EXPENSE, r.type)
        assertEquals("RESTAURANTE DA VOVO", r.description)
    }
    @Test fun picpayRecebeu() {
        val r = NotificationParser.parse(n("com.picpay", "PicPay", "Você recebeu R$ 50,00 de JOAO PAULO"))!!
        assertEquals(TransactionType.INCOME, r.type)
        assertEquals("JOAO PAULO", r.description)
    }
    @Test fun mercadoPagoPagamento() {
        val r = NotificationParser.parse(n("com.mercadopago.wallet", "Mercado Pago", "Você pagou R$ 15,50 em LOJA DE CONVENIENCIA"))!!
        assertEquals(1550L, r.amountCents)
        assertEquals("Mercado Pago", r.bankName)
    }
    @Test fun mercadoPagoRecebeuDinheiro() {
        val r = NotificationParser.parse(n("com.mercadopago.wallet", "Mercado Pago", "Você recebeu R$ 200,00 de ROBERTO DIAS"))!!
        assertEquals(TransactionType.INCOME, r.type)
    }
    @Test fun valorGiganteIgnorado() {
        assertNull(NotificationParser.parse(n("com.nu.production", "Compra aprovada", "Compra de R$ 99999999999999999999,00 em LOJA")))
    }
}
