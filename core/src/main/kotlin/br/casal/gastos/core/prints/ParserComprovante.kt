package br.casal.gastos.core.prints

import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.prints.PrintTexto.Linha
import java.time.LocalDate

/** Comprovante de Pix, transferência ou pagamento: sempre 1 candidato. */
internal object ParserComprovante {

    // "quem recebeu" / "dados do pagador" são rótulos de lado, nunca a direção do comprovante
    private val rotuloDestino = Regex(
        """^(dados de quem recebeu|dados do recebedor|dados do destino|dados do favorecido|quem recebeu|destino|""" +
            """destinatario|favorecido|beneficiario|recebedor|para)(?![a-z])[\s:.\-]*""",
    )
    private val rotuloOrigem = Regex(
        """^(dados de quem pagou|dados do pagador|dados da origem|quem pagou|quem enviou|origem|pagador|remetente|de)""" +
            """(?![a-z])[\s:.\-]*""",
    )
    private val rotuloNome = Regex("""^(nome|razao social)(?![a-z])[\s:.\-]*""")
    private val rotuloInstituicao = Regex("""^(instituicao|banco|inst\.)(?![a-z])[\s:.\-]*""")
    private val rotuloCampo = Regex(
        """^(cpf|cnpj|chave|instituicao|banco|agencia|conta|tipo|valor|data|hora|id |codigo|autenticacao|documento|""" +
            """cpf/cnpj|ispb|descricao|mensagem)""",
    )
    /** Direção só pelo título: "Pix recebido", "Você recebeu", "Transferência recebida" (e o oposto, envio). */
    private val tituloEntrada = Regex(
        """(?<![a-z])(pix recebido|voce recebeu|transferencia recebida|ted recebida|doc recebido|deposito recebido)(?![a-z])""",
    )
    private val tituloSaida = Regex(
        """(?<![a-z])(pix enviado|voce enviou|transferencia enviada|ted enviada|doc enviado|voce pagou|pix realizado|""" +
            """transferencia realizada|pagamento (efetuado|realizado))(?![a-z])""",
    )

    /** true = entrada, false = saída, null = título sem direção. Linhas de rótulo de lado não contam. */
    private fun direcaoPeloTitulo(ls: List<Linha>): Boolean? {
        for (l in ls) {
            val f = l.f.trimStart()
            if (rotuloDestino.containsMatchIn(f) || rotuloOrigem.containsMatchIn(f)) continue
            val e = tituloEntrada.find(f)
            val sa = tituloSaida.find(f)
            if (e != null || sa != null) return when {
                sa == null -> true
                e == null -> false
                else -> e.range.first < sa.range.first
            }
        }
        return null
    }

    /** Comprovante de agendamento ou de operação que falhou (rodapés de ajuda não casam). */
    private val naoConcluido = Regex(
        """comprovante de agendamento|agendamento (de|do) |(pix|pagamento|transferencia|boleto|ted) agendad[oa]|""" +
            """(pix|pagamento|transferencia|compra|ted) (recusad|cancelad|negad|nao (autorizad|realizad|concluid))[oa]|""" +
            """^\s*((status|situacao)[\s:]*)?(recusad|cancelad|agendad|negad)[oa]\s*$""",
    )
    private val agendadoFeito = Regex("""agendad[oa]\s+(foi\s+)?(enviad|realizad|efetuad|efetivad)""")

    data class Lado(val nome: String?, val instituicao: String?)

    fun ler(ls: List<Linha>, hoje: LocalDate, nomesDoUsuario: List<String>): ResultadoPrint {
        val linhaValor = ls.firstOrNull { (it.f.contains("valor pago") || it.f.contains("valor total")) && PrintTexto.valores(it).isNotEmpty() }
            ?: ls.firstOrNull { it.f.contains("valor") && PrintTexto.valores(it).isNotEmpty() }
            ?: ls.firstOrNull { !PrintParser.ignoravel(it, hoje) && PrintTexto.valores(it).isNotEmpty() }
            ?: return ResultadoPrint(TipoPrint.COMPROVANTE, emptyList(), 0)
        val valor = PrintTexto.valores(linhaValor).first()

        val destino = lado(ls, rotuloDestino, rotuloOrigem, hoje)
        val origem = lado(ls, rotuloOrigem, rotuloDestino, hoje)
        val texto = ls.joinToString("\n") { it.f }
        val entrada = direcaoPeloTitulo(ls) ?: (destino.nome != null && bateComUsuario(destino.nome, nomesDoUsuario))
        val tipo = if (entrada) TransactionType.INCOME else TransactionType.EXPENSE

        val outro = if (entrada) origem else destino
        val meu = if (entrada) destino else origem
        val pixOuTransf = texto.contains("pix") || texto.contains("transferencia") || texto.contains(" ted")
        val descricao = outro.nome ?: when {
            texto.contains("pix") -> if (entrada) "Pix recebido" else "Pix enviado"
            texto.contains("transferencia") -> if (entrada) "Transferência recebida" else "Transferência enviada"
            else -> if (entrada) "Entrada" else "Pagamento"
        }

        // data: a linha com data e hora; "vencimento" nunca é a data do pagamento
        val comData = ls.filter { !it.f.contains("vencimento") && !it.f.contains("validade") }
            .mapNotNull { l -> PrintTexto.datas(l, hoje).firstOrNull()?.let { l to it } }
        val escolhida = comData.firstOrNull { PrintTexto.hora(it.first) != null } ?: comData.firstOrNull()
        val data = escolhida?.second?.data
        val hora = escolhida?.let { PrintTexto.hora(it.first)?.hora }

        val semEfeito = ls.any { naoConcluido.containsMatchIn(it.f) && !agendadoFeito.containsMatchIn(it.f) }
        var categoria = PrintParser.categoria(descricao, "", tipo)
        if (PrintParser.eOutros(categoria) && pixOuTransf) {
            categoria = if (entrada) "Pix recebido" else "Transferências"
        }
        val confianca = when {
            outro.nome != null && data != null -> Confianca.ALTA
            outro.nome != null || data != null -> Confianca.MEDIA
            else -> Confianca.BAIXA
        }
        val candidato = Candidato(
            valorCents = valor.cents,
            tipo = tipo,
            descricao = descricao,
            data = data,
            hora = hora,
            parcelaAtual = null,
            parcelaTotal = null,
            categoria = categoria,
            banco = meu.instituicao?.let { Bancos.porInstituicao(it) },
            confianca = confianca,
            avisos = if (semEfeito) listOf(PrintParser.AVISO_NAO_CONCLUIDO) else emptyList(),
        )
        return ResultadoPrint(TipoPrint.COMPROVANTE, listOf(candidato), 0)
    }

    /**
     * Nome e instituição de um lado. Rótulo com o nome na mesma linha ("Beneficiário  CPFL"), ou bloco
     * ("Destino" / "Nome  Maria" / "Instituição  BB") que vai até o rótulo do outro lado.
     */
    private fun lado(ls: List<Linha>, rotulo: Regex, outroLado: Regex, hoje: LocalDate): Lado {
        for ((i, l) in ls.withIndex()) {
            val f = l.f.trimStart()
            val m = rotulo.find(f) ?: continue
            val recuo = l.f.length - f.length
            val resto = PrintTexto.limpar(l.n.substring(recuo + m.range.last + 1))
            val restoF = PrintTexto.dobrar(resto)
            if (resto.isNotEmpty() && PrintTexto.valores(PrintTexto.preparar(resto)).isEmpty()) {
                // "Para  Nome  Maria"? tira o "Nome"
                val semNome = rotuloNome.find(restoF)?.let { PrintTexto.limpar(resto.substring(it.range.last + 1)) } ?: resto
                if (semNome.isNotEmpty()) return Lado(semNome, instituicaoNoBloco(ls, i + 1, outroLado))
            }
            if (resto.isNotEmpty()) continue
            // bloco
            var nome: String? = null
            var instituicao: String? = null
            var primeiroLivre: String? = null
            for (j in i + 1 until minOf(ls.size, i + 8)) {
                val b = ls[j]
                val bf = b.f.trimStart()
                if (outroLado.containsMatchIn(bf) || rotulo.containsMatchIn(bf)) break
                val bRecuo = b.f.length - bf.length
                rotuloNome.find(bf)?.let { nm ->
                    if (nome == null) nome = PrintTexto.limpar(b.n.substring(bRecuo + nm.range.last + 1)).ifEmpty { null }
                }
                rotuloInstituicao.find(bf)?.let { im ->
                    if (instituicao == null) instituicao = PrintTexto.limpar(b.n.substring(bRecuo + im.range.last + 1)).ifEmpty { null }
                }
                if (primeiroLivre == null && !rotuloCampo.containsMatchIn(bf) && !rotuloNome.containsMatchIn(bf) &&
                    PrintTexto.valores(b).isEmpty() && PrintTexto.datas(b, hoje).isEmpty() &&
                    bf.any { it.isLetter() }
                ) {
                    primeiroLivre = PrintTexto.limpar(b.n)
                }
            }
            val n = nome ?: primeiroLivre
            if (n != null) return Lado(n, instituicao)
        }
        return Lado(null, null)
    }

    private fun instituicaoNoBloco(ls: List<Linha>, de: Int, outroLado: Regex): String? {
        for (j in de until minOf(ls.size, de + 4)) {
            val bf = ls[j].f.trimStart()
            if (outroLado.containsMatchIn(bf)) return null
            val m = rotuloInstituicao.find(bf) ?: continue
            return PrintTexto.limpar(ls[j].n.substring(ls[j].f.length - bf.length + m.range.last + 1)).ifEmpty { null }
        }
        return null
    }

    /** "Maria Souza" bate com "Maria Souza Lima": todas as palavras do nome do usuário aparecem no nome. */
    internal fun bateComUsuario(nome: String, nomesDoUsuario: List<String>): Boolean {
        val palavras = PrintTexto.normalizarDescricao(nome).split(' ').toSet()
        return nomesDoUsuario.any { u ->
            val pu = PrintTexto.normalizarDescricao(u).split(' ').filter { it.length >= 2 }
            pu.isNotEmpty() && pu.sumOf { it.length } >= 3 && palavras.containsAll(pu)
        }
    }
}

/** Nome da instituição no comprovante -> nome do banco usado no app (os mesmos de BankApps). */
internal object Bancos {
    private val tabela: List<Pair<Regex, String>> = listOf(
        "nu pagamentos|nubank|(?<![a-z])nu (financeira|instituicao)" to "Nubank",
        "itau" to "Itaú",
        "banco inter|(?<![a-z])inter s ?a|intermedium|(?<![a-z])inter dtvm" to "Inter",
        "banco do brasil|bco do brasil|(?<![a-z])bb s ?a(?![a-z])" to "Banco do Brasil",
        "bradesco" to "Bradesco",
        "santander" to "Santander",
        "caixa economica|(?<![a-z])cef(?![a-z])|(?<![a-z])caixa(?![a-z])" to "Caixa",
        "(?<![a-z0-9])c6(?![a-z0-9])|banco c6" to "C6 Bank",
        "picpay" to "PicPay",
        "mercado pago|mercadopago" to "Mercado Pago",
        "pagseguro|pagbank" to "PagBank",
        "(?<![a-z])neon(?![a-z])" to "Neon",
        "sicoob" to "Sicoob",
        "sicredi" to "Sicredi",
    ).map { (p, b) -> Regex(p) to b }

    fun porInstituicao(nome: String): String? {
        val f = PrintTexto.normalizarDescricao(nome)
        return tabela.firstOrNull { it.first.containsMatchIn(f) }?.second
    }
}
