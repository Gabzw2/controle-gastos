package br.casal.gastos.core

/** Qualidade de nomes de estabelecimentos/pessoas vindos de notificações bancárias. */
object NameQuality {
    private val gatewayPrefix = Regex(
        """^\s*(?:PAG|PG|MP|IFD|EC|MERCPAG|MERCADOPAGO|SUMUP|PAGSEGURO|PICPAY|ZIG)\s*\*\s*""",
        RegexOption.IGNORE_CASE,
    )
    private val companySuffixes = setOf("ltda", "me", "eireli", "sa", "s/a", "epp", "mei")
    private val lowercaseWords = setOf("de", "da", "do", "dos", "das", "e")
    private val vowels = "aeiou"
    private val siglaComPontos = Regex("""(\p{L}\.){2,}""")

    private fun tokens(s: String) = s.trim().split(Regex("\\s+")).filter { it.isNotEmpty() }

    fun normalizeKey(name: String): String = CategoryGuesser.normalize(name)

    /** Palavras que os bancos usam quando não dizem de quem é o lançamento. */
    private val genericas = setOf(
        "pix", "compra", "pagamento", "transferencia", "deposito", "debito", "credito", "cartao", "boleto", "saque",
        "ted", "doc", "fatura", "conta", "dinheiro", "valor", "lancamento", "transacao", "movimentacao",
        "recebido", "recebida", "recebeu", "enviado", "enviada", "enviou", "realizado", "realizada", "efetuado", "efetuada",
        "aprovado", "aprovada", "creditado", "creditada", "debitado", "debitada", "pago", "paga", "concluido", "concluida",
        "confirmado", "confirmada", "novo", "nova", "voce", "sua", "seu", "um", "uma", "no", "na", "em", "de", "do", "da",
        "por", "com", "via", "e", "foi", "banco", "salario",
    )

    /** "Pix recebido", "Compra aprovada": não identifica pessoa nem loja. */
    fun semNomeProprio(name: String): Boolean = normalizeKey(name).split(' ').all { it.isEmpty() || it in genericas }

    /** Chave da memória de nomes, ou null quando o texto não identifica ninguém. */
    fun chaveDaMemoria(name: String, type: TransactionType): String? =
        if (semNomeProprio(name)) null else "${type.name}|${normalizeKey(name)}"

    fun isStrange(name: String): Boolean {
        val raw = name.trim()
        if (raw.isEmpty()) return true
        if (gatewayPrefix.containsMatchIn(raw) || raw.contains('*')) return true

        val words = tokens(raw)
        val meaningful = words.filter { it.lowercase() !in companySuffixes }
        if (meaningful.isEmpty()) return true // só "LTDA", "ME"...

        if (raw.count { it.isDigit() } >= 4) return true

        val letters = normalizeKey(raw).filter { it in 'a'..'z' }
        if (letters.length < 3) return true

        // só siglas sem vogais (ex.: "BRB", "CNPJ SP")
        val lettered = normalizeKey(raw).split(' ').filter { t -> t.any { it in 'a'..'z' } }
        if (lettered.all { t -> t.none { it in vowels } }) return true

        // nome colado e longo, típico de gateway (ex.: JOSEFADASILVA)
        if (words.size == 1 && letters.length >= 14) return true
        return false
    }

    fun prettify(name: String): String {
        val original = name.trim().replace(Regex("\\s+"), " ")
        var s = original.replace(gatewayPrefix, "").replace('*', ' ')
        s = s.replace(Regex("\\s+"), " ").trim()
        // números finais (ex.: "LOJA 123", "PADARIA 12/03")
        s = s.replace(Regex("(?:\\s+[\\d/.\\-]+)+$"), "").trim()
        // sufixos societários
        val ws = tokens(s)
        val kept = ws.filter { it.lowercase() !in companySuffixes }
        if (kept.isEmpty()) return original
        s = kept.joinToString(" ")
        if (s.any { it.isLowerCase() }) return s // já tem caixa mista: mantém
        return titleCase(s)
    }

    private fun titleCase(s: String): String =
        tokens(s).mapIndexed { i, w ->
            val lower = w.lowercase()
            if (siglaComPontos.matches(w)) w.uppercase() // "S.A." não vira "S.a."
            else if (i > 0 && lower in lowercaseWords) lower
            else lower.replaceFirstChar { it.uppercaseChar() }
        }.joinToString(" ")
}
