package br.casal.gastos.core

/**
 * Allowlist de apps de banco: packageName -> nome do banco.
 * O id é o da URL da Play Store (details?id=<packageName>). Os novos foram conferidos em 23/12/2026 no
 * ranking de finanças do Brasil. Alguns bancos têm mais de um app: id errado ou faltando = aviso ignorado.
 */
object BankApps {
    val all: Map<String, String> = mapOf(
        "com.nu.production" to "Nubank",
        "com.itau" to "Itaú",
        "com.itau.pers" to "Itaú",
        "br.com.intermedium" to "Inter",
        "com.bradesco" to "Bradesco",
        "br.com.bradesco.cartoes" to "Bradesco",
        "br.com.bb.android" to "Banco do Brasil",
        "com.santander.app" to "Santander",
        "br.com.gabba.Caixa" to "Caixa",
        "br.gov.caixa.tem" to "Caixa",
        "br.gov.caixa.superapp" to "Caixa", // "Novo App CAIXA"
        "com.c6bank.app" to "C6 Bank",
        "com.picpay" to "PicPay",
        "com.mercadopago.wallet" to "Mercado Pago",
        "br.com.uol.ps.myaccount" to "PagBank",
        "br.com.neon" to "Neon",
        "br.com.bradesco.next" to "Next",
        "br.com.sicoobnet" to "Sicoob",
        "br.com.sicredi" to "Sicredi",
        "br.com.sicredi.app" to "Sicredi",
        "br.com.sicredimobi.smart" to "Sicredi",
        "com.btg.pactual.banking" to "BTG Pactual",
        "com.pay99.wallet" to "99Pay",
        "com.recarga.recarga" to "RecargaPay",
        "io.cloudwalk.infinitepaydash" to "InfinitePay",
        "br.com.digio.uber" to "Uber Conta",
        "br.com.bancopan.cartoes" to "Banco PAN",
        "br.com.agipag.app" to "Agibank",
        "com.mercantil" to "Mercantil",
        "br.com.banrisul" to "Banrisul",
        "br.com.banese.android" to "Banese",
    )

    fun bankNameFor(packageName: String): String? = all[packageName]
}
