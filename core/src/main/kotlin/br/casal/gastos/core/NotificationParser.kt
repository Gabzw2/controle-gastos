package br.casal.gastos.core

/**
 * Converte notificações de apps de banco em lançamentos.
 *
 * Ordem de decisão (sobre o texto normalizado: sem acento, minúsculo):
 *  1. Ignora sempre: propaganda, recusada/negada/cancelada, código/token de verificação,
 *     fatura fechada e PAGAMENTO DE FATURA (as compras já entraram uma a uma; contar o
 *     pagamento duplicaria o gasto do cartão).
 *  2. Avisos "moles" (limite disponível, vence/vencimento, token) só ignoram se NÃO houver
 *     compra/pagamento claro na mesma mensagem ("Compra aprovada ... Limite disponível R$ 2.000").
 *  3. Tipo: estorno -> INCOME (o modelo só tem EXPENSE/INCOME; estorno devolve dinheiro,
 *     e a categoria "Reembolso" é escolhida pelo CategoryGuesser); entrada explícita
 *     ("recebeu", "enviou ... para você", "Fulano enviou") -> INCOME; saída -> EXPENSE.
 *  4. Parcelado ("em 3x de R$ 10,00"): usa o primeiro valor que não é parcela (o total que o
 *     banco informa); se só houver a parcela, o valor é parcela x N (total da compra).
 *     A descrição é a loja; o trecho da parcela é removido antes de procurar a loja.
 */
object NotificationParser {
    // Sempre ignorar.
    private val ignoreWords = listOf(
        "oferta", "ganhe", "cashback disponivel", "fatura fechou", "fatura fechada",
        "emprestimo", "pre aprovado", "investir", "codigo de verificacao",
        "recusada", "recusado", "negada", "negado", "nao aprovada", "cancelada",
    )
    private val invoicePayment = listOf(
        "pagamento da fatura", "pagamento de fatura", "pagamento da sua fatura", "pagamento fatura",
        "fatura paga", "fatura foi paga", "pagou a fatura", "pagou sua fatura", "pagamos sua fatura",
        "pagamento recebido da fatura",
    )
    // Só ignorar se não houver compra/pagamento claro.
    private val softIgnoreWords = listOf("limite disponivel", "vence", "vencimento", "token")

    private val strongExpense = listOf(
        "compra", "pagou", "pix realizado", "pix enviado", "pix efetuado", "voce enviou",
        "voce transferiu", "transferencia enviada", "transferencia realizada", "pagamento realizado",
        "pagamento efetuado", "pagamento aprovado", "debito", "saque",
    )
    private val incomeWords = listOf(
        "recebeu", "recebido", "recebida", "deposito", "credito em conta", "entrada",
        "reembolso", "salario", "pix recebido", "transferencia recebida",
    )
    private val refundWords = listOf("estorno", "estornada", "estornado", "estornou")
    private val expenseWords = listOf(
        "compra", "aprovada", "pagamento", "pago", "pagou", "pix enviado", "pix realizado", "pix efetuado",
        "transferencia enviada", "transferencia realizada", "transferiu", "enviou", "debito", "saque", "boleto",
    )

    private val enviouParaVoce = Regex("""\benviou\b.*\bpara voce\b""")
    private val voceEnviou = Regex("""\bvoce (?:enviou|transferiu)\b""")

    private val establishment = Regex(
        """ em (.+?)(?= para | no cartão| no cartao| no c6| final \d| com | às | as | em \d|\.\s|\.$|$)""",
        RegexOption.IGNORE_CASE,
    )
    private val person = Regex(
        """^\s*(?:de|para)\s+(.+?)(?=\.\s|\.$|\s+às\s|\s+em\s+\d|$)""",
        RegexOption.IGNORE_CASE,
    )
    private val senderBeforeEnviou = Regex(
        """^(.+?)\s+enviou\b""", RegexOption.IGNORE_CASE,
    )
    // "em 3x de R$ 10,00", "3x R$ 10", "em 3 vezes de R$ 10,00", "em 3x"
    private val parcela = Regex(
        """(?:\bem\s+)?(?<![\d.,])(\d{1,2})\s?(?:x|vezes)\b(?:\s+de)?(?:\s*R\$\s*\d+(?:[.,]\d+)*)?""",
        RegexOption.IGNORE_CASE,
    )

    private fun hasWord(norm: String, w: String) = Regex("(^| )" + Regex.escape(w) + "( |$)").containsMatchIn(norm)

    fun parse(n: BankNotification): ParsedTransaction? {
        val bank = BankApps.bankNameFor(n.packageName) ?: return null
        val title = MoneyParser.normalizeSpaces(n.title).trim()
        val text = MoneyParser.normalizeSpaces(n.text).trim()
        val full = "$title $text"
        val norm = CategoryGuesser.normalize(full)

        if (invoicePayment.any { norm.contains(it) }) return null
        if (ignoreWords.any { hasWord(norm, it) }) return null
        val clearPurchase = strongExpense.any { hasWord(norm, it) }
        if (!clearPurchase && softIgnoreWords.any { hasWord(norm, it) }) return null

        val amountCents = chooseAmount(full) ?: return null
        if (amountCents <= 0) return null

        val type = when {
            refundWords.any { hasWord(norm, it) } -> TransactionType.INCOME
            enviouParaVoce.containsMatchIn(norm) -> TransactionType.INCOME
            incomeWords.any { hasWord(norm, it) } -> TransactionType.INCOME
            hasWord(norm, "enviou") && !voceEnviou.containsMatchIn(norm) -> TransactionType.INCOME // "Fulano enviou R$ 50"
            expenseWords.any { hasWord(norm, it) } -> TransactionType.EXPENSE
            else -> return null
        }

        val cleaned = full.replace(parcela, " ").replace(Regex("\\s+"), " ").trim()
        val description = extractDescription(cleaned, title, text, type).ifBlank { title }
            .replace(Regex("\\s+"), " ").trim().take(60).trim().ifBlank { title.take(60) }
        val category = CategoryGuesser.guess("$description $title", type)
        return ParsedTransaction(
            amountCents = amountCents,
            type = type,
            description = description,
            bankName = bank,
            category = category,
            occurredAtMillis = n.postedAtMillis,
            dedupKey = NotificationDedup.key(bank, amountCents, type, n.postedAtMillis, description),
        )
    }

    /** Primeiro valor que não seja parcela; se só há parcela, parcela x N. */
    private fun chooseAmount(full: String): Long? {
        val amounts = MoneyParser.findAll(full)
        if (amounts.isEmpty()) return null
        val norm = MoneyParser.normalizeSpaces(full)
        val parcelas = parcela.findAll(norm).filter { it.value.contains("R$", ignoreCase = true) }.toList()
        fun isParcel(m: MoneyParser.Match) = parcelas.any { m.range.first >= it.range.first && m.range.last <= it.range.last }
        amounts.firstOrNull { !isParcel(it) }?.let { return it.cents }
        val p = parcelas.firstOrNull() ?: return amounts.first().cents
        val n = p.groupValues[1].toLongOrNull() ?: 1L
        val total = amounts.first().cents * n
        return if (total > MoneyParser.MAX_CENTS) null else total
    }

    private fun extractDescription(cleaned: String, title: String, text: String, type: TransactionType): String {
        for (m in establishment.findAll(cleaned)) {
            val g = m.groupValues[1].trim()
            if (g.isNotBlank() && !g[0].isDigit()) return g
        }
        val amount = MoneyParser.find(cleaned)
        val after = if (amount != null) cleaned.substring(amount.range.last + 1) else cleaned
        person.find(after)?.groupValues?.get(1)?.trim()?.let {
            if (it.isNotBlank() && CategoryGuesser.normalize(it) != "voce") return it
        }
        if (type == TransactionType.INCOME) {
            // "Maria Silva enviou um Pix de R$ 50,00 para você": remetente antes do "enviou"
            for (src in listOf(text, title)) {
                val nome = senderBeforeEnviou.find(src)?.groupValues?.get(1)?.trim() ?: continue
                val nn = CategoryGuesser.normalize(nome)
                // "Você"/título genérico não é nome de pessoa
                if (nome.isNotBlank() && nome.split(' ').size <= 5 && nn != "voce" && !nn.startsWith("pix")) return nome
            }
        }
        return ""
    }
}
