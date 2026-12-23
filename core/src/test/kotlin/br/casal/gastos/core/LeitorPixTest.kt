package br.casal.gastos.core

import br.casal.gastos.core.TransactionType.EXPENSE
import br.casal.gastos.core.TransactionType.INCOME
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Redações comuns de Pix (textos inventados) que o app descartava ou lia ao contrário. */
class LeitorPixTest {
    private fun ler(titulo: String, texto: String) =
        NotificationParser.parse(BankNotification("com.nu.production", titulo, texto, 1_700_000_000_000L))

    private fun confere(tipo: TransactionType, desc: String?, titulo: String, texto: String) {
        val r = ler(titulo, texto)
        assertEquals("[$titulo] $texto", tipo to 5000L, r?.let { it.type to it.amountCents })
        if (desc != null) assertEquals("[$titulo] $texto", desc, r?.description)
    }

    @Test fun pixEnviado() {
        confere(EXPENSE, "Maria Silva", "Pix", "Você fez um Pix de R$ 50,00 para Maria Silva")
        confere(EXPENSE, "Maria Silva", "Pix feito", "R$ 50,00 para Maria Silva")
        confere(EXPENSE, "Maria Silva", "Pix concluído", "Seu Pix de R$ 50,00 para Maria Silva foi concluído")
        confere(EXPENSE, "Maria", "Transferência concluída", "Sua transferência de R$ 50,00 para Maria foi concluída")
        confere(EXPENSE, "Maria Silva", "Pix enviado", "Seu Pix de R$ 50,00 para Maria Silva foi enviado")
        confere(EXPENSE, "Maria", "Pix realizado", "O Pix de R$50,00 para Maria foi realizado com sucesso.")
        confere(EXPENSE, null, "Pix", "Você enviou R$ 50,00 para sua conta em outro banco")
    }

    @Test fun pixRecebido() {
        confere(INCOME, "Maria Silva", "Pix recebido", "Maria Silva te enviou R$ 50,00")
        confere(INCOME, "Maria Silva", "Maria Silva fez um Pix pra você", "Você ganhou R$ 50,00")
        confere(INCOME, "Maria Silva", "Chegou um Pix!", "Maria Silva transferiu R$ 50,00 para você")
        confere(INCOME, "Maria Silva", "Dinheiro na conta", "Maria Silva mandou R$ 50,00 pra você via Pix")
        confere(INCOME, null, "Pix", "Caiu um Pix de R$ 50,00 na sua conta")
        confere(INCOME, "Maria Silva", "Pix", "Pix de R$ 50,00 de Maria Silva creditado")
        confere(INCOME, null, "Pix concluído", "Você recebeu R$ 50,00 de Maria")
    }

    @Test fun valorSemCifrao() = confere(INCOME, null, "CAIXA", "Pix recebido no valor de 50,00 de MARIA")

    @Test fun continuaIgnorandoOQueNaoEPixFeito() {
        assertNull(ler("Pix", "Faça um Pix de R$ 50,00 e concorra a prêmios"))
        assertNull(ler("Pix agendado", "Seu Pix de R$ 50,00 para Maria foi agendado"))
        assertNull(ler("Pix", "Seu Pix de R$ 50,00 para Maria não foi concluído"))
        assertNull(ler("Cobrança", "Maria te cobrou R$ 50,00 via Pix"))
        assertNull(ler("Novidade", "Chegou Pix parcelado: até R$ 500,00 para você"))
        assertNull(ler("Você recebeu um Pix", "Toque para ver os detalhes"))
    }

    @Test fun appsDeBancoComMaisDeUmId() {
        listOf("br.gov.caixa.superapp", "br.com.sicredi.app", "br.com.sicredimobi.smart", "com.itau.pers")
            .forEach { assertNotNull(it, BankApps.bankNameFor(it)) }
    }

    @Test fun explicaPorQueNaoEntrou() {
        assertTrue(AvisoDePix.semValor("Você recebeu um Pix", "Toque para ver"))
        assertFalse(AvisoDePix.semValor("Novidade", "Conheça o app"))
        assertTrue(AvisoDePix.temPixComValor("Pix recebido", "R$ 50,00 de Maria"))
        assertFalse(AvisoDePix.temPixComValor("Promoção", "Tênis por R$ 50,00"))
    }
}
