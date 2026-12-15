package br.casal.gastos.core

/**
 * Allowlist de apps de banco: packageName -> nome do banco.
 * ATENCAO: os packageNames abaixo devem ser conferidos na Play Store
 * (a URL da loja contem o id: play.google.com/store/apps/details?id=<packageName>),
 * pois alguns bancos mudam ou possuem mais de um app.
 */
object BankApps {
    val all: Map<String, String> = mapOf(
        "com.nu.production" to "Nubank",
        "com.itau" to "Itaú",
        "br.com.intermedium" to "Inter",
        "com.bradesco" to "Bradesco",
        "br.com.bb.android" to "Banco do Brasil",
        "com.santander.app" to "Santander",
        "br.com.gabba.Caixa" to "Caixa",
        "br.gov.caixa.tem" to "Caixa",
        "com.c6bank.app" to "C6 Bank",
        "com.picpay" to "PicPay",
        "com.mercadopago.wallet" to "Mercado Pago",
        "br.com.uol.ps.myaccount" to "PagBank",
        "br.com.neon" to "Neon",
        "br.com.bradesco.next" to "Next",
        "br.com.sicoobnet" to "Sicoob",
        "br.com.sicredi" to "Sicredi",
    )

    fun bankNameFor(packageName: String): String? = all[packageName]
}
