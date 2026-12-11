package br.casal.gastos.core

object NotificationParser {
    private val ignoreWords = listOf(
        "oferta", "ganhe", "cashback disponivel", "limite disponivel", "fatura fechou", "fatura fechada",
        "vence", "vencimento", "emprestimo", "pre aprovado", "investir", "codigo de verificacao", "token",
        "recusada", "recusado", "negada", "negado", "nao aprovada", "cancelada",
    )
    private val incomeWords = listOf(
        "recebeu", "recebido", "recebida", "deposito", "credito em conta", "entrada", "estorno",
        "reembolso", "salario", "pix recebido", "transferencia recebida",
    )
    private val expenseWords = listOf(
        "compra", "aprovada", "pagamento", "pago", "pix enviado", "transferencia enviada", "enviou",
        "debito", "saque", "boleto",
    )

    private val establishment = Regex(
        """ em (.+?)(?= para | no cartão| no cartao| com | às | as | em \d{1,2}/|\.\s|\.$|$)""",
        RegexOption.IGNORE_CASE,
    )
    private val person = Regex(
        """^\s*(?:de|para)\s+(.+?)(?=\.\s|\.$|\s+às\s|\s+em\s+\d|$)""",
        RegexOption.IGNORE_CASE,
    )

    private fun hasWord(norm: String, w: String) = Regex("(^| )" + Regex.escape(w) + "( |$)").containsMatchIn(norm)

    fun parse(n: BankNotification): ParsedTransaction? {
        val bank = BankApps.bankNameFor(n.packageName) ?: return null
        val title = MoneyParser.normalizeSpaces(n.title).trim()
        val text = MoneyParser.normalizeSpaces(n.text).trim()
        val full = "$title $text"
        val amount = MoneyParser.find(full) ?: return null
        val norm = CategoryGuesser.normalize(full)

        if (ignoreWords.any { hasWord(norm, it) }) return null
        val type = when {
            incomeWords.any { hasWord(norm, it) } -> TransactionType.INCOME
            expenseWords.any { hasWord(norm, it) } -> TransactionType.EXPENSE
            else -> return null
        }

        val description = extractDescription(full, amount.range).ifBlank { title }
            .replace(Regex("\\s+"), " ").trim().take(60).trim().ifBlank { title.take(60) }
        val category = CategoryGuesser.guess("$description $title", type)
        return ParsedTransaction(
            amountCents = amount.cents,
            type = type,
            description = description,
            bankName = bank,
            category = category,
            occurredAtMillis = n.postedAtMillis,
            dedupKey = NotificationDedup.key(bank, amount.cents, type, n.postedAtMillis),
        )
    }

    private fun extractDescription(full: String, amountRange: IntRange): String {
        establishment.find(full)?.groupValues?.get(1)?.let { if (it.isNotBlank()) return it }
        val after = full.substring(amountRange.last + 1)
        person.find(after)?.groupValues?.get(1)?.let { if (it.isNotBlank()) return it }
        return ""
    }
}
