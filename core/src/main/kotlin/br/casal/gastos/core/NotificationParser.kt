package br.casal.gastos.core

/**
 * Converte notificações de apps de banco em lançamentos.
 *
 * Ordem de decisão (sobre o texto normalizado: sem acento, minúsculo):
 *  0. As palavras são avaliadas SEM o nome da loja/pessoa ("BAR DO DEPOSITO" não é depósito).
 *  1. Ignora: recusada/não autorizada/cancelada (estorno vale antes), código de segurança,
 *     cobrança, agendamento, boleto a pagar e PAGAMENTO DE FATURA (as compras já entraram uma
 *     a uma; contar o pagamento duplicaria o gasto do cartão). Propaganda só é ignorada quando
 *     não há compra/pagamento claro.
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
    // Propaganda: só derruba quando não há compra/pagamento claro.
    private val propaganda = listOf(
        "oferta", "ganhe", "cashback disponivel", "fatura fechou", "fatura fechada",
        "emprestimo", "pre aprovado", "investir",
    )
    /** "Faça uma compra a partir de..." é convite, não compra. */
    private val convite = Regex("""\b(faca|fazendo|a cada|(na|em) sua (primeira|proxima)|concorra|a partir de)\b""")
    private val compraClara = Regex(
        """\bcompra (\w+ ){0,8}?aprovada\b|\bcompra (no (credito|debito) )?de r \d|\bcompra no (credito|debito)\b|""" +
            """\bvoce (pagou|enviou|transferiu|comprou|fez (uma )?compra)\b|\b(pix|transferencia) (enviad|realizad|efetuad)[oa]\b|""" +
            """\bpagamento (\w+ ){0,8}?(realizado|efetuado|aprovado)\b""",
    )
    private val compraAprovada = Regex("""\bcompra (\w+ ){0,8}?aprovada\b""")

    private val recusada = Regex(
        """\b(recusad[ao]|negad[ao]|nao (foi )?(aprovad|autorizad|realizad|concluid|efetuad)[ao])\b""",
    )
    private val cancelada = Regex("""\bcancelad[ao]\b""")
    private val devolucao = Regex("""\b(estorno|estornad[ao]|estornou|reembols\w+|foi devolvid[ao]|valor devolvido)\b""")
    /** Aviso que fala de dinheiro, mas nada saiu nem entrou (ou é só pedido de confirmação). */
    private val semMovimento = Regex(
        """\bcodigo de (verificacao|seguranca|confirmacao|autenticacao|acesso)\b|\b(seu|use o) codigo\b|""" +
            """\bcodigo (e )?\d{4,}|\b(te cobrou|cobrou voce|te cobrando|cobranca recebida|enviou uma cobranca|""" +
            """recebeu uma cobranca|pediu um pix|pagamento pendente)\b|\b(boleto|fatura|conta de \w+)s?\b.{0,60}\bpara pagar\b""",
    )
    private val reconhece = Regex("""\breconhec\w+""")
    private val jaAconteceu = Regex("""\b(aprovada|realizad[ao]|efetuad[ao]|enviad[ao]|voce (pagou|enviou|transferiu|fez))\b""")
    private val agendado = Regex("""\bagend(ad[ao]|amento|ou)\b""")
    /** "Seu Pix agendado foi enviado": aí o dinheiro saiu de verdade. */
    private val agendadoFeito = Regex(
        """\bagendad[ao]( \w+){0,10}? (foi |acaba de ser )?(realizad|efetuad|efetivad|enviad|concluid|debitad|pag)[ao]\b""",
    )
    /** "Fatura" de luz, telefone ou internet é conta de verdade, não a do cartão. */
    private val contaDeConsumo = Regex("""\b(claro|vivo|tim|oi|energia|luz|agua|gas|internet|telefone|enel|sabesp|cemig|copel)\b""")
    /** Pagamento de fatura em outras redações; só vale sem "compra", "boleto" nem conta de consumo. */
    private val faturaPaga = Regex(
        """\bfatura\b.{0,60}\b(pagamento|debito automatico|paga|pago)\b|""" +
            """\b(pagamento|debito automatico|pago|pagou)\b.{0,60}\bfatura\b|""" +
            """\brecebemos (o )?(seu )?pagamento\b""",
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
        "reembolso", "salario", "pix recebido", "transferencia recebida", "creditado", "creditada",
    )
    private val refundWords = listOf("estorno", "estornada", "estornado", "estornou")
    private val voceDevolveu = Regex("""\bvoce devolveu\b""")
    private val devolvidoParaMim = Regex("""\b(foi devolvid[ao]|devolveu)\b""")
    private val transferimos = Regex("""\btransferimos\b""")
    private val paraMim = Regex("""\b(para voce|para (a )?sua conta|na sua conta)\b""")
    /** "Sua transferência para Ana foi enviada". */
    private val foiEnviado = Regex("""\b(pix|transferencia)\b.{0,60}\bfoi enviad[ao]\b""")
    /** "Maria transferiu R$ 50 para você", "Maria fez um Pix pra você", "Maria te mandou R$ 50". */
    private val alguemMandou = Regex(
        """\b(transferiu|enviou|mandou|(fez|realizou) (um |uma )?(pix|transferencia))\b.{0,60}\b(para|pra) (voce|(a )?sua conta)\b|""" +
            """\bte (enviou|mandou|transferiu|fez (um |uma )?(pix|transferencia))\b""",
    )
    private val euMandei = Regex("""\bvoce (enviou|transferiu|mandou|fez|realizou)\b""")
    private val chegouPix = Regex("""\b(caiu|chegou) (um |uma |seu |sua )?(pix|transferencia)\b(?! (parcelado|automatico|garantido))""")
    /** "Você fez um Pix de R$ 50", "Seu Pix ... foi concluído", "Pix feito". Só vale depois das palavras de ganho. */
    private val pixSaiu = Regex(
        """\bvoce (fez|realizou|mandou) (um |uma )?(pix|transferencia)\b|""" +
            """\b(pix|transferencia) (feit|concluid)[oa]\b|""" +
            """\b(pix|transferencia)\b.{0,60}\bfoi (feit|concluid|realizad|efetuad|enviad)[oa]\b""",
    )
    /** "Pix recebido no valor de 50,00": alguns avisos não trazem o "R$". */
    private val valorSemCifrao = Regex("""(?i)\bvalor(?: de)?:?\s+(?=\d[\d.]*,\d{2}(?!\d))""")
    private val rendeu = Regex("""\b(dinheiro|saldo|conta|caixinha|cofrinho|porquinho)\b.{0,30}\brendeu\b|\brendeu r \d""")
    /** Onde o nome da loja/pessoa acaba e começa o que aconteceu com a transação. */
    private val fimDoNome = Regex(
        """(?i)[,;!?]|\s-\s|\s(?=(foi|está|esta|não|nao|recusad[ao]|negad[ao]|cancelad[ao]|estornad[ao]|agendad[ao]|""" +
            """pendente|aprovad[ao]|creditad[ao])(?!\p{L}))""",
    )
    private val naoEhNome = Regex("""(?i)^(R\$|sua|seu|conta|d[eé]bito|cr[eé]dito|dinheiro|fatura|boleto)(?!\p{L})""")
    /** O que sobra colado no nome: "Maria Silva foi enviado". */
    private val sobraDoNome = Regex("""(?i)\s+(foi|via pix|creditad[ao])(?!\p{L}).*$""")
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
        """^(.+?)\s+(?:te\s+)?(?:enviou|mandou|transferiu|fez um pix|fez uma transfer[eê]ncia)\b""", RegexOption.IGNORE_CASE,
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
        val original = MoneyParser.normalizeSpaces(n.text).trim()
        val text = if (MoneyParser.find("$title $original") != null) original
            else original.replace(valorSemCifrao) { it.value + "R$ " }
        val full = "$title $text"
        val norm = CategoryGuesser.normalize(full)
        val cleaned = full.replace(parcela, " ").replace(Regex("\\s+"), " ").trim()
        val frase = CategoryGuesser.normalize(semNomes(cleaned))

        if (invoicePayment.any { norm.contains(it) }) return null
        val falaDeCompra = hasWord(frase, "compra") || hasWord(frase, "boleto")
        if (!falaDeCompra && !contaDeConsumo.containsMatchIn(norm) && faturaPaga.containsMatchIn(frase)) return null

        if (recusada.containsMatchIn(frase)) return null
        if (cancelada.containsMatchIn(frase) && !devolucao.containsMatchIn(frase)) return null
        if (!compraAprovada.containsMatchIn(frase)) {
            if (semMovimento.containsMatchIn(frase)) return null
            val feito = jaAconteceu.containsMatchIn(frase)
            if (!feito && (frase.contains("nao compartilhe") || reconhece.containsMatchIn(frase))) return null
            if (agendado.containsMatchIn(frase) && !agendadoFeito.containsMatchIn(frase)) return null
        }
        val chamado = convite.find(frase)
        val compra = compraClara.find(frase)
        val clara = compra != null && (chamado == null || chamado.range.first > compra.range.last)
        if (!clara && (chamado != null || propaganda.any { hasWord(frase, it) })) return null
        val clearPurchase = strongExpense.any { hasWord(frase, it) }
        if (!clearPurchase && softIgnoreWords.any { hasWord(frase, it) }) return null

        val rendimento = rendeu.containsMatchIn(frase)
        // "Seu saldo de R$ 1.000 rendeu R$ 1,23": o ganho é o que vem depois do "rendeu"
        val depoisDoRendeu = full.indexOf("rendeu", ignoreCase = true)
        val ganhoDoRendimento =
            if (rendimento && depoisDoRendeu >= 0) MoneyParser.parseCents(full.substring(depoisDoRendeu)) else null
        val amountCents = ganhoDoRendimento ?: chooseAmount(full) ?: return null
        if (amountCents <= 0) return null

        val devolveu = voceDevolveu.containsMatchIn(frase)
        val devolvido = devolvidoParaMim.containsMatchIn(frase)
        val doBanco = transferimos.containsMatchIn(frase)
        val type = when {
            devolveu -> TransactionType.EXPENSE
            devolvido || refundWords.any { hasWord(frase, it) } -> TransactionType.INCOME
            enviouParaVoce.containsMatchIn(frase) -> TransactionType.INCOME
            alguemMandou.containsMatchIn(frase) && !euMandei.containsMatchIn(frase) -> TransactionType.INCOME
            clara -> TransactionType.EXPENSE // compra/pagamento claro vence palavra de ganho
            foiEnviado.containsMatchIn(frase) && !paraMim.containsMatchIn(frase) -> TransactionType.EXPENSE
            chegouPix.containsMatchIn(frase) -> TransactionType.INCOME
            rendimento || incomeWords.any { hasWord(frase, it) } -> TransactionType.INCOME
            pixSaiu.containsMatchIn(frase) ->
                if (paraMim.containsMatchIn(frase) && !euMandei.containsMatchIn(frase)) TransactionType.INCOME
                else TransactionType.EXPENSE
            doBanco -> if (paraMim.containsMatchIn(frase)) TransactionType.INCOME else TransactionType.EXPENSE
            hasWord(frase, "enviou") && !voceEnviou.containsMatchIn(frase) -> TransactionType.INCOME // "Fulano enviou R$ 50"
            expenseWords.any { hasWord(frase, it) } -> TransactionType.EXPENSE
            else -> return null
        }

        var description = extractDescription(cleaned, title, text, type).ifBlank { title }
        description = description.replace(sobraDoNome, "")
        description = description.replace(Regex("\\s+"), " ").trim().take(60).trim().ifBlank { title.take(60) }
        val category = if (rendimento && type == TransactionType.INCOME) "Rendimentos"
            else CategoryGuesser.guess("$description $title", type)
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

    /**
     * Texto sem o nome da loja ("em X") e da pessoa ("de/para X" depois do valor). Só sai o que
     * começa com maiúscula: "em oferta" não é nome de loja.
     */
    private fun semNomes(cleaned: String): String {
        val nomes = establishment.findAll(cleaned).map { it.groupValues[1] }.toMutableList()
        MoneyParser.find(cleaned)?.let { m ->
            person.find(cleaned.substring(m.range.last + 1))?.let { nomes += it.groupValues[1] }
        }
        var s = cleaned
        for (nome in nomes) {
            val n = fimDoNome.split(nome, 2).first().trim()
            if (n.isNotEmpty() && n[0].isUpperCase() && !naoEhNome.containsMatchIn(n)) s = s.replace(n, " ")
        }
        return s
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
