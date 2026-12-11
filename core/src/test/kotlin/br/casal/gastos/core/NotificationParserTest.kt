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
        assertEquals(NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, now), r.dedupKey)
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

    // --- ganhos ---
    @Test fun pixRecebidoDeEmpresa() {
        val r = NotificationParser.parse(n("com.nu.production", "Pix recebido",
            "Você recebeu um Pix de R$ 1.500,00 de EMPRESA X LTDA"))!!
        assertEquals(150000L, r.amountCents)
        assertEquals(TransactionType.INCOME, r.type)
    }
    @Test fun salarioCreditado() {
        val r = NotificationParser.parse(n("com.itau", "Salário creditado", "Salário creditado: R$ 3.200,00"))!!
        assertEquals(320000L, r.amountCents)
        assertEquals(TransactionType.INCOME, r.type)
        assertEquals("Salário", r.category)
    }
    @Test fun depositoRealizado() {
        val r = NotificationParser.parse(n("br.com.intermedium", "Depósito recebido",
            "Depósito de R$ 200,00 realizado na sua conta"))!!
        assertEquals(20000L, r.amountCents)
        assertEquals(TransactionType.INCOME, r.type)
    }
    @Test fun itauTransferenciaRecebida() {
        val r = NotificationParser.parse(n("com.itau", "Transferência recebida",
            "Você recebeu uma transferência de R$ 350,00 de MARIA SILVA"))!!
        assertEquals(35000L, r.amountCents)
        assertEquals(TransactionType.INCOME, r.type)
        assertEquals("Itaú", r.bankName)
    }
}
