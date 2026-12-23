package br.casal.gastos.core

import br.casal.gastos.core.TransactionType.EXPENSE
import br.casal.gastos.core.TransactionType.INCOME
import org.junit.Assert.assertEquals
import org.junit.Test

/** Casos da banca (textos inventados) e não regressão de avisos comuns. */
class LeitorAvisosBancaTest {
    private val falhas = mutableListOf<String>()

    private fun p(t: String, x: String) =
        NotificationParser.parse(BankNotification("com.nu.production", t, x, 1_700_000_000_000L))

    private fun gasto(x: String, cents: Long, desc: String? = null, t: String = "Aviso") = espera(t, x, EXPENSE, cents, desc)
    private fun ganho(x: String, cents: Long, desc: String? = null, t: String = "Aviso") = espera(t, x, INCOME, cents, desc)
    private fun nada(x: String, t: String = "Aviso") {
        p(t, x)?.let { falhas += "[$t] $x -> esperava nada, veio ${it.type} ${it.amountCents}" }
    }
    private fun espera(t: String, x: String, tipo: TransactionType, cents: Long, desc: String?) {
        val r = p(t, x)
        if (r == null || r.type != tipo || r.amountCents != cents || (desc != null && r.description != desc)) {
            falhas += "[$t] $x -> esperava $tipo $cents $desc, veio ${r?.type} ${r?.amountCents} ${r?.description}"
        }
    }
    private fun confere() = assertEquals("", falhas.joinToString("\n"))

    @Test fun nomeDaLojaNaoDecide() {
        gasto("Compra de R$ 20,00 aprovada em EMPORIO DA OFERTA", 2000, "EMPORIO DA OFERTA")
        gasto("Compra de R$ 20,00 aprovada em BAR DO DEPOSITO", 2000, "BAR DO DEPOSITO")
        gasto("Compra de R$ 20,00 aprovada em CASA DA ENTRADA", 2000)
        gasto("Compra de R$ 20,00 em LOJA GANHE MAIS", 2000)
        gasto("Você enviou um Pix de R$ 20,00 para Maria Recebida", 2000)
        gasto("Você ganhou pontos! Compra de R$ 20,00 aprovada em LOJA X. Ganhe mais usando o cartão.", 2000)
        gasto("Compra de R$ 20,00 aprovada em MERCADO no cartão virtual. Token do cartão atualizado.", 2000)
        gasto("Compra de R$ 20,00 aprovada em LOJA X. Concorra a prêmios!", 2000)
        gasto("Compra de R$ 20,00 aprovada em LOJA X. Não reconhece? Bloqueie o cartão.", 2000)
        confere()
    }

    @Test fun propagandaContinuaFora() {
        nada("Ganhe R$ 50 de cashback na sua próxima compra")
        nada("Ganhe R$ 10,00 na sua primeira compra aprovada")
        nada("Faça uma compra a partir de R$ 50,00 e concorra a prêmios.")
        nada("Oferta: seu empréstimo de R$ 3.000,00 está pré-aprovado")
        nada("Você tem R$ 3.000,00 de crédito pessoal pré-aprovado.")
        nada("Proteja suas compras por apenas R$ 4,99 por mês.")
        nada("Boa notícia! Seu limite agora é de R$ 5.000,00 para compras.")
        confere()
    }

    @Test fun recusadaECancelada() {
        nada("Compra de R$ 300,00 em LOJA Y não autorizada.")
        nada("Compra de R$ 300,00 em LOJA Y não foi realizada: saldo insuficiente.")
        nada("Sua compra de R$ 300,00 foi negada por falta de limite.")
        nada("Compra de R$ 300,00 recusada em LOJA Y")
        nada("A compra de R$ 59,90 em LOJA X foi cancelada.")
        ganho("A compra de R$ 59,90 em LOJA X foi cancelada e o valor estornado.", 5990)
        ganho("Sua compra de R$ 59,90 em LOJA X foi estornada.", 5990)
        confere()
    }

    @Test fun naoSaiuDinheiro() {
        nada("Seu código é 123456 para a compra de R$ 89,00 em LOJA X. Não compartilhe.", "Código de segurança")
        nada("Você reconhece a compra de R$ 89,00 em LOJA X? Toque para confirmar.", "Confirme sua compra")
        nada("Você tem um boleto de R$ 320,00 para pagar (DDA).", "Boleto")
        nada("Pagamento de boleto de R$ 250,00 agendado para 05/01.", "Pagamento agendado")
        nada("Seu Pix de R$ 100,00 para João foi agendado para 10/01.", "Pix agendado")
        nada("João te cobrou R$ 30,00 no PicPay.", "Cobrança recebida")
        nada("Ana pediu um Pix de R$ 30,00. Pagamento pendente.", "Pix Automático")
        gasto("Seu Pix agendado de R$ 100,00 para João foi enviado.", 10000)
        confere()
    }

    @Test fun pagamentoDeFatura() {
        nada("Recebemos o pagamento de R$ 1.200,00 da sua fatura.", "Fatura paga")
        nada("Recebemos o seu pagamento de R$ 1.200,00. Obrigado!", "Pagamento recebido")
        nada("Fatura do cartão: pagamento de R$ 1.200,00 efetuado.", "Pagamento efetuado")
        nada("Débito automático da fatura do cartão: R$ 1.200,00.", "Débito automático")
        nada("A fatura de dezembro no valor de R$ 1.200,00 já está fechada.", "Sua fatura fechou")
        nada("Pagamento de R$ 1.200,00 para Fatura do cartão efetuado.")
        gasto("Débito automático da fatura Claro de R$ 80,00 efetuado.", 8000)
        gasto("Você usou o saldo da conta para pagar R$ 20,00. Pagamento realizado.", 2000)
        gasto("Boleto de R$ 320,00 pago com sucesso.", 32000)
        gasto("Pagamento de boleto de R$ 320,00 efetuado.", 32000)
        gasto("Compra de R$ 20,00 aprovada em LOJA X. Pagamento só na próxima fatura.", 2000)
        confere()
    }

    @Test fun dinheiroQueFaltava() {
        ganho("Pix de R$ 15,00 creditado na sua conta.", 1500)
        ganho("TED de R$ 3.000,00 creditada em sua conta.", 300000)
        ganho("Seu dinheiro rendeu R$ 1,23 hoje.", 123, t = "Rendimento")
        ganho("Seu saldo de R$ 1.000,00 rendeu R$ 1,23 hoje.", 123)
        ganho("Seu Pix de R$ 40,00 para Ana Lima foi devolvido.", 4000, "Ana Lima", "Pix devolvido")
        gasto("Você devolveu um Pix de R$ 40,00 para Ana Lima.", 4000, "Ana Lima", "Pix devolvido")
        gasto("Transferimos R$ 70,00 para Ana Lima via Pix.", 7000, "Ana Lima", "PIX")
        ganho("Devolução de Pix recebida: R$ 40,00 de Ana Lima.", 4000)
        assertEquals("Rendimentos", p("Aviso", "Seu dinheiro rendeu R$ 1,23 hoje.")?.category)
        confere()
    }

    @Test fun comunsContinuam() {
        gasto("Compra de R$ 45,90 APROVADA em IFOOD para o cartão com final 1234.", 4590, "IFOOD")
        gasto("Você fez uma compra no débito de R$ 12,00 em PADARIA SOL.", 1200, "PADARIA SOL")
        gasto("Sua transferência de R$ 50,00 para Ana Lima foi enviada.", 5000)
        gasto("Saque de R$ 200,00 no Banco24Horas.", 20000)
        gasto("Compra no crédito de R$ 90,00 em 3x aprovada em LOJA Z.", 9000, "LOJA Z")
        ganho("Você recebeu R$ 1,20 de cashback na compra em LOJA X.", 120)
        ganho("Ana Lima te enviou um Pix de R$ 70,00.", 7000)
        ganho("R$ 70,00 de Ana Lima caíram na sua conta.", 7000, t = "Você recebeu um Pix")
        ganho("Seu salário de R$ 3.000,00 foi depositado.", 300000, t = "Salário")
        confere()
    }
}
