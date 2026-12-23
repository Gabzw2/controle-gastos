package br.casal.gastos.core

import java.text.Normalizer

object CategoryGuesser {
    val expenseCategories = listOf(
        "Mercado", "Alimentação", "Transporte", "Moradia", "Saúde", "Lazer",
        "Assinaturas", "Compras", "Educação", "Pets", "Transferências", "Dívidas", "Outros",
    )
    val incomeCategories = listOf("Salário", "Pix recebido", "Rendimentos", "Reembolso", "Outros ganhos")
    val categories: List<String> = expenseCategories + incomeCategories

    /** Nomes que contêm palavra de outra categoria ("uber", "posto", "show"): olhados antes. */
    private val expenseEspecificos: List<Pair<String, List<String>>> = listOf(
        "Pets" to listOf("veterinari"),
        "Alimentação" to listOf("uber eats", "ubereats", "cacau show"),
        "Saúde" to listOf("posto de saude", "posto saude", "farmacia", "drogaria", "extra farma"),
    )
    /** A maquininha/carteira "Mercado Pago" não diz o que foi comprado. */
    private val mercadoPago = Regex("""\bmercado ?pago\b""")

    // Ordem importa: a primeira categoria com palavra-chave encontrada vence.
    private val expenseKeywords: List<Pair<String, List<String>>> = listOf(
        "Assinaturas" to listOf("netflix", "spotify", "amazon prime", "prime video", "disney", "youtube premium", "hbo", "globoplay", "deezer", "apple com bill", "icloud"),
        "Pets" to listOf("petz", "cobasi", "petshop", "pet shop", "veterinari"),
        "Compras" to listOf("mercado livre", "mercadolivre", "amazon", "shopee", "magalu", "magazine luiza", "americanas", "shein", "renner", "zara", "aliexpress"),
        "Alimentação" to listOf("ifood", "rappi", "padaria", "restaurante", "lanchonete", "pizzaria", "hamburgueria", "burger", "mcdonald", "sorveteria", "cafeteria", "acai", "churrascaria"),
        "Transporte" to listOf("uber", "99app", "99 pop", "posto", "shell", "ipiranga", "petrobras", "estacionamento", "pedagio", "sem parar", "combustivel"),
        "Saúde" to listOf("drogasil", "raia", "pague menos", "farmacia", "drogaria", "hospital", "clinica", "unimed", "laboratorio", "dentista"),
        "Mercado" to listOf("supermercado", "mercado", "atacadao", "assai", "carrefour", "pao de acucar", "hortifruti", "sacolao", "extra", "dia"),
        "Moradia" to listOf("enel", "sabesp", "aluguel", "condominio", "claro", "vivo", "tim", "cemig", "copel", "iptu", "energia", "internet"),
        "Educação" to listOf("escola", "faculdade", "curso", "udemy", "universidade", "livraria", "mensalidade"),
        "Lazer" to listOf("cinema", "ingresso", "teatro", "show", "bar", "steam", "playstation", "viagem", "hotel", "airbnb"),
        "Transferências" to listOf("pix", "transferencia", "ted", "doc"),
    )

    private val incomeKeywords: List<Pair<String, List<String>>> = listOf(
        "Salário" to listOf("salario", "folha de pagamento", "pagamento de salario"),
        "Reembolso" to listOf("reembolso", "estorn"),
        "Rendimentos" to listOf("rendimento", "rendeu", "dividendo", "juros", "cashback"),
        "Pix recebido" to listOf("pix", "transferencia"),
    )

    internal fun normalize(s: String): String =
        Normalizer.normalize(s, Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
            .lowercase()
            .replace(Regex("[^a-z0-9]+"), " ")
            .trim()

    private fun matches(padded: String, kw: String): Boolean =
        // palavras curtas exigem fronteira de palavra para evitar falsos positivos (tim, dia, bar...)
        if (kw.length <= 5) padded.contains(" $kw ") else padded.contains(kw)

    fun guess(description: String, type: TransactionType): String {
        val padded = " ${normalize(description).replace(mercadoPago, " ")} "
        val table = if (type == TransactionType.INCOME) incomeKeywords else expenseEspecificos + expenseKeywords
        for ((cat, kws) in table) if (kws.any { matches(padded, it) }) return cat
        return if (type == TransactionType.INCOME) "Outros ganhos" else "Outros"
    }
}
