package br.casal.gastos.core.prints

import br.casal.gastos.core.CategoryGuesser
import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.prints.PrintTexto.Linha
import java.time.LocalDate

/**
 * Lê as linhas visuais de UM print e devolve os lançamentos candidatos.
 *
 * Os formatos de banco e loja foram inferidos (sem prints reais): o parser erra para o lado seguro. Na dúvida,
 * confiança BAIXA (a tela pede "Confira"); saldo, limite, total, propaganda e afins são pulados e contados em
 * [ResultadoPrint.ignoradas].
 */
object PrintParser {
    /** No máximo isso de candidatos por imagem (print de rolagem enorme não trava a tela de revisão). */
    const val MAX_CANDIDATOS = 60

    const val AVISO_PARCELA = "Compra parcelada: se o total já foi lançado na compra, não importe"

    const val AVISO_NAO_CONCLUIDO = "Parece agendado, recusado ou cancelado: marque só se o dinheiro saiu"
    const val AVISO_DATA_FUTURA = "A data ainda não chegou: marque só se já foi pago"
    const val AVISO_DUVIDOSO = "Não reconheci este print: confira antes de marcar"

    /** Por que o candidato deve vir desmarcado na revisão, ou null se pode vir marcado. */
    fun motivoParaDesmarcar(c: Candidato, tipoPrint: TipoPrint, hoje: LocalDate): String? = when {
        AVISO_NAO_CONCLUIDO in c.avisos -> AVISO_NAO_CONCLUIDO
        c.data?.isAfter(hoje) == true -> AVISO_DATA_FUTURA
        tipoPrint == TipoPrint.DESCONHECIDO && c.confianca == Confianca.BAIXA -> AVISO_DUVIDOSO
        else -> null
    }

    fun parse(linhas: List<String>, hoje: LocalDate, nomesDoUsuario: List<String> = emptyList()): ResultadoPrint {
        val ls = linhas.map { PrintTexto.preparar(it) }.filter { it.n.isNotBlank() }
        if (ls.isEmpty()) return ResultadoPrint(TipoPrint.DESCONHECIDO, emptyList(), 0)
        return when (val tipo = detectarTipo(ls, hoje)) {
            TipoPrint.COMPROVANTE -> ParserComprovante.ler(ls, hoje, nomesDoUsuario)
            TipoPrint.PEDIDO_DELIVERY, TipoPrint.PEDIDO_LOJA -> ParserPedido.ler(ls, tipo, hoje)
            else -> lista(ls, tipo, hoje)
        }
    }

    // ---------- tipo do print ----------

    private val pixDirecao = Regex("""pix (enviado|recebido|realizado)""")
    private val rotulosDePessoa = listOf(
        "destino", "destinatario", "favorecido", "recebedor", "beneficiario", "pagador", "origem",
        "quem recebeu", "quem pagou", "id da transacao", "autenticacao",
    )

    internal fun detectarTipo(ls: List<Linha>, hoje: LocalDate): TipoPrint {
        val t = ls.joinToString("\n") { it.f }
        fun tem(vararg p: String) = p.any { t.contains(it) }
        val linhaDePessoa = ls.any { val x = it.f.trimStart(); x.startsWith("de ") || x.startsWith("para ") }
        // comprovante tem um valor (às vezes mais um, de tarifa); lista com "Ver comprovante" ou "Para Fulano" não é
        val linhasComValor = ls.count { !ignoravel(it, hoje) && PrintTexto.valores(it).isNotEmpty() }
        val umValor = linhasComValor <= 2
        if (umValor && (tem("comprovante") || (pixDirecao.containsMatchIn(t) && (rotulosDePessoa.any { t.contains(it) } || linhaDePessoa)))) {
            return TipoPrint.COMPROVANTE
        }
        if (tem("taxa de entrega", "entregador") || (tem("pedido") && tem("itens"))) return TipoPrint.PEDIDO_DELIVERY
        if (tem("pedido", "compra") && tem("frete", "vendido por", "total do pedido", "unidade")) return TipoPrint.PEDIDO_LOJA
        if (tem("fatura") && tem("vencimento", "fechamento", "limite")) return TipoPrint.FATURA_CARTAO
        if (tem("extrato", "saldo do dia", "historico", "movimentacoes")) return TipoPrint.EXTRATO
        val linhasDeData = ls.count { l ->
            val d = PrintTexto.datas(l, hoje)
            PrintTexto.dataNoComeco(l, d) != null
        }
        return if (linhasDeData >= 2) TipoPrint.EXTRATO else TipoPrint.DESCONHECIDO
    }

    // ---------- modo lista (extrato, fatura, desconhecido) ----------

    private val ignorar = Regex(
        """(?<![a-z])(saldo|limite|total|subtotal|pagamento minimo|vencimento|fechamento|pagamento recebido|""" +
            """pagamento de fatura|pagamento da fatura|""" +
            """pagamento fatura|pagamento da sua fatura|pagamento de sua fatura|fatura paga|fatura do cartao paga|""" +
            """pagou a fatura|debito automatico da fatura|debito automatico fatura|aplicacao|resgate|rdb|emprestimo|oferta|ate r\$|""" +
            """frete|desconto|taxa de entrega)s?(?![a-z])""",
    )

    /** Linha de algo que não saiu nem entrou: agendado, recusado, cancelado. */
    private val semEfeito = Regex(
        """(?<![a-z])(agendamento|agendad[oa](?!\s+(foi\s+)?(enviad|realizad|efetuad|efetivad|pag))|recusad[oa]|""" +
            """cancelad[oa]|negad[oa]|nao (foi )?(autorizad|realizad)[oa])(?![a-z])""",
    )
    /** A linha é só o status: vale para o lançamento de cima. */
    private val soStatus = Regex("""^\s*(recusad[oa]|cancelad[oa]|negad[oa]|nao (autorizad|realizad)[oa]|agendad[oa])\s*$""")

    /** Estorno é dinheiro de volta, mesmo que a linha fale em cancelamento. */
    private fun naoAconteceu(f: String) = semEfeito.containsMatchIn(f) && !estornoRegex.containsMatchIn(f)

    /** Palavras de propaganda que não derrubam uma linha com cara de transação (data + valor). */
    private val ignorarSuaves = setOf("emprestimo", "emprestimos", "oferta", "ofertas")

    const val AVISO_PULADA = "Linha que eu tinha pulado (saldo, limite, total...): confira antes de incluir"
    const val AVISO_VALOR = "Confira o valor (pode ser o saldo)"

    private val operacoesGenericas = setOf(
        "pix", "pix enviado", "pix recebido", "pix realizado", "pix agendado",
        "transferencia", "transferencia enviada", "transferencia recebida", "transferencia realizada",
        "ted", "ted enviada", "ted recebida", "doc", "compra", "compra no debito", "compra no credito",
        "compra debito", "compra credito", "compra aprovada", "pagamento", "pagamento efetuado", "pagamento de boleto",
        "pagamento realizado", "boleto", "boleto pago", "debito", "credito", "deposito", "deposito recebido",
        "saque", "estorno", "lancamento",
    )

    /** Ganho em qualquer lugar da linha (estorno, Pix recebido...): vence até as palavras de gasto. */
    private val palavrasDeGanhoFortes = listOf("recebid", "estorno", "reembolso", "credito em conta")
    /** Gasto: vence as palavras de ganho fracas ("Compra no débito · Depósito de Bebidas" é gasto). */
    private val palavrasDeGasto = listOf("enviad", "compra", "pagamento", "debito", "saque", "tarifa", "boleto")
    /** Ganho só na parte de operação (nunca no nome do estabelecimento: "Depósito de Bebidas", "Bar Rendimento"). */
    private val palavrasDeGanhoFracas = listOf("deposito", "salario", "rendimento", "cashback")
    private val separadorDeOperacao = Regex("""\s[·•|]\s|\s-\s|:\s""")
    private val comecoSemTexto = Regex("""^[\d\s/:.,\-+]*""")
    private val estornoRegex = Regex("""(?<![a-z])(estornad[oa]|estorno)(\s+de)?(?![a-z])""")

    /**
     * Linha pulada de propósito (saldo, limite, total, propaganda...). "Empréstimo"/"oferta" não derrubam uma linha
     * com data e valor (ex.: "12/12 Pix empréstimo Fulano 50,00").
     */
    internal fun ignoravel(l: Linha, hoje: LocalDate): Boolean {
        val achados = ignorar.findAll(l.f).map { it.groupValues[1] }.toList()
        if (achados.isEmpty()) return false
        if (achados.all { it in ignorarSuaves } && PrintTexto.valores(l).isNotEmpty() && PrintTexto.datas(l, hoje).isNotEmpty()) {
            return false
        }
        return true
    }

    internal fun generica(desc: String): Boolean {
        val n = PrintTexto.normalizarDescricao(desc)
        return n.isEmpty() || n in operacoesGenericas
    }

    internal fun tipoPorPalavra(f: String): TransactionType? = when {
        palavrasDeGanhoFortes.any { f.contains(it) } -> TransactionType.INCOME
        palavrasDeGasto.any { f.contains(it) } -> TransactionType.EXPENSE
        palavrasDeGanhoFracas.any { parteDeOperacao(f).startsWith(it) } -> TransactionType.INCOME
        else -> null
    }

    /**
     * A parte da linha que descreve a operação: antes do separador ("Depósito recebido · Fulano"); sem separador, a
     * linha toda sem a data/valor do começo. Palavra de ganho fraca só vale quando ABRE essa parte.
     */
    private fun parteDeOperacao(f: String): String {
        val semComeco = f.replace(comecoSemTexto, "")
        val corte = separadorDeOperacao.find(semComeco)?.range?.first ?: semComeco.length
        return semComeco.substring(0, corte).trim()
    }

    private enum class Origem { PROPRIA, ADIANTE, NENHUMA }

    private fun lista(ls: List<Linha>, tipo: TipoPrint, hoje: LocalDate): ResultadoPrint {
        val fatura = tipo == TipoPrint.FATURA_CARTAO
        val algumNegativo = ls.any { l -> !ignoravel(l, hoje) && PrintTexto.valores(l).any { it.sinal == '-' } }
        val candidatos = mutableListOf<Candidato>()
        val puladas = mutableListOf<Candidato>()
        val soltas = mutableListOf<Linha>()
        var dataAtual: LocalDate? = null
        var ignoradas = 0
        var i = 0
        var proximoSemEfeito = false // título "Pix agendado" numa linha, valor na de baixo
        var linhaDoUltimo = -1
        while (i < ls.size) {
            val l = ls[i]
            i++
            val status = naoAconteceu(l.f)
            val semValor = PrintTexto.valores(l).isEmpty()
            if (status && semValor) {
                if (soStatus.matches(l.f) && linhaDoUltimo == i - 2 && candidatos.isNotEmpty()) {
                    val c = candidatos.removeAt(candidatos.lastIndex)
                    puladas += c.copy(confianca = Confianca.BAIXA, avisos = listOf(AVISO_NAO_CONCLUIDO))
                    ignoradas++
                } else {
                    proximoSemEfeito = true
                }
                soltas.clear()
                continue
            }
            if (status || (proximoSemEfeito && !semValor)) {
                proximoSemEfeito = false
                ignoradas++
                pulada(l, dataAtual, hoje)?.let {
                    if (puladas.size < MAX_CANDIDATOS) puladas += it.copy(avisos = listOf(AVISO_NAO_CONCLUIDO))
                }
                soltas.clear()
                continue
            }
            if (ignoravel(l, hoje)) {
                ignoradas++
                pulada(l, dataAtual, hoje)?.let { if (puladas.size < MAX_CANDIDATOS) puladas += it }
                soltas.clear()
                continue
            }
            val datas = PrintTexto.datas(l, hoje)
            val hora = PrintTexto.hora(l)
            val comeco = PrintTexto.dataNoComeco(l, datas)
            val valores = PrintTexto.valores(l)
            if (valores.isEmpty()) {
                if (PrintTexto.soData(l, datas, hora)) {
                    proximoSemEfeito = false
                    dataAtual = datas.first().data
                    soltas.clear()
                } else {
                    if (comeco != null) dataAtual = comeco.data
                    soltas += l
                }
                continue
            }
            if (candidatos.size >= MAX_CANDIDATOS) break

            val (v, valorIncerto) = escolherValor(l, valores)
            if (comeco != null) dataAtual = comeco.data
            val data = comeco?.data ?: datas.firstOrNull()?.data ?: dataAtual
            val parcela = PrintTexto.parcela(l, comeco)
            val remover = valores.map { it.range } + datas.map { it.range } +
                listOfNotNull(hora?.range, parcela?.range)
            var propria = PrintTexto.descricao(l, remover)

            // tipo: sinal > palavra (da própria linha, depois das soltas mais recentes) > regra do print
            val contexto = listOf(l.f) + soltas.asReversed().map { it.f }
            val palavra = contexto.firstNotNullOfOrNull { tipoPorPalavra(it) }
            var estorno = false
            val tipoTx: TransactionType
            var tipoConfiavel = true
            var tipoChute = false
            if (fatura) {
                estorno = estornoRegex.containsMatchIn(l.f)
                tipoTx = when {
                    estorno -> TransactionType.INCOME
                    // na fatura o valor negativo é crédito (estorno, ajuste), nunca compra
                    v.sinal == '-' -> TransactionType.INCOME
                    palavra == TransactionType.INCOME -> TransactionType.INCOME
                    else -> TransactionType.EXPENSE
                }
                tipoConfiavel = estorno || v.sinal != null || palavra != null
            } else {
                tipoTx = when {
                    v.sinal == '-' -> TransactionType.EXPENSE
                    v.sinal == '+' -> TransactionType.INCOME
                    palavra != null -> palavra
                    algumNegativo -> { tipoConfiavel = false; TransactionType.INCOME }
                    else -> { tipoConfiavel = false; tipoChute = true; TransactionType.EXPENSE }
                }
            }
            if (estorno) propria = PrintTexto.limpar(propria.replace(Regex("""(?i)estornad[oa](\s+de)?|estorno(\s+de)?"""), " "))

            // descrição: a própria linha; senão a última solta que não seja operação; senão 1 linha à frente
            var origem = Origem.PROPRIA
            var desc = semPrefixoDePessoa(propria).takeUnless { generica(it) }
            if (desc == null) {
                desc = soltas.asReversed()
                    .map { semPrefixoDePessoa(PrintTexto.descricao(it, PrintTexto.datas(it, hoje).map { d -> d.range })) }
                    .firstOrNull { !generica(it) && !ignoravelTexto(it) }
            }
            if (desc == null) {
                val prox = ls.getOrNull(i)
                if (prox != null && podeSerSubtitulo(prox, hoje)) {
                    val t = semPrefixoDePessoa(PrintTexto.descricao(prox, emptyList()))
                    if (!generica(t)) {
                        desc = t
                        origem = Origem.ADIANTE
                        i++
                    }
                }
            }
            if (desc == null) {
                origem = Origem.NENHUMA
                desc = propria.ifBlank {
                    soltas.lastOrNull()?.let { PrintTexto.descricao(it, emptyList()) }.orEmpty()
                }.ifBlank { if (tipoTx == TransactionType.INCOME) "Entrada" else "Saída" }
            }

            val operacoes = (listOf(propria) + soltas.map { it.n }).joinToString(" ")
            val categoria = when {
                estorno -> "Reembolso"
                else -> categoria(desc, operacoes, tipoTx)
            }
            val avisos = mutableListOf<String>()
            if (parcela != null && (parcela.atual != null || fatura)) avisos += AVISO_PARCELA

            if (valorIncerto) avisos += AVISO_VALOR
            val confianca = when {
                valorIncerto -> Confianca.BAIXA
                tipo == TipoPrint.DESCONHECIDO -> Confianca.BAIXA
                origem == Origem.NENHUMA || tipoChute -> Confianca.BAIXA
                data != null && origem == Origem.PROPRIA && tipoConfiavel -> Confianca.ALTA
                else -> Confianca.MEDIA
            }
            candidatos += Candidato(
                valorCents = v.cents,
                tipo = tipoTx,
                descricao = desc,
                data = data,
                hora = hora?.hora,
                parcelaAtual = parcela?.atual,
                parcelaTotal = parcela?.total,
                categoria = categoria,
                banco = null,
                confianca = confianca,
                avisos = avisos,
            )
            soltas.clear()
            linhaDoUltimo = i - 1
        }
        return ResultadoPrint(tipo, candidatos, ignoradas, puladas)
    }

    private val dePor = Regex("""(?<![a-z])de\s.*\spor(?![a-z])""")

    /**
     * Valor da linha. Um só: ele. "de R$ 99,90 por R$ 79,90": o último. Senão, com 2+ valores, o que tem sinal
     * (o outro costuma ser o saldo); sem sinal, o primeiro, marcado como incerto (confiança baixa + aviso).
     */
    private fun escolherValor(l: Linha, valores: List<PrintTexto.Valor>): Pair<PrintTexto.Valor, Boolean> {
        if (valores.size == 1) return valores.single() to false
        if (dePor.containsMatchIn(l.f)) return valores.last() to false
        valores.firstOrNull { it.sinal != null }?.let { return it to false }
        return valores.first() to true
    }

    /** Candidato (confiança baixa) para uma linha pulada com valor: a revisão oferece "Incluir". */
    private fun pulada(l: Linha, dataAtual: LocalDate?, hoje: LocalDate): Candidato? {
        val valores = PrintTexto.valores(l)
        if (valores.isEmpty()) return null
        val v = valores.firstOrNull { it.sinal != null } ?: valores.first()
        val datas = PrintTexto.datas(l, hoje)
        val desc = PrintTexto.descricao(l, valores.map { it.range } + datas.map { it.range }).ifBlank { "Linha do print" }
        val tipoTx = when (v.sinal) {
            '+' -> TransactionType.INCOME
            '-' -> TransactionType.EXPENSE
            else -> tipoPorPalavra(l.f) ?: TransactionType.EXPENSE
        }
        return Candidato(
            valorCents = v.cents, tipo = tipoTx, descricao = desc, data = datas.firstOrNull()?.data ?: dataAtual,
            hora = PrintTexto.hora(l)?.hora, parcelaAtual = null, parcelaTotal = null,
            categoria = CategoryGuesser.guess(desc, tipoTx), banco = null, confianca = Confianca.BAIXA,
            avisos = listOf(AVISO_PULADA),
        )
    }

    private val prefixoDePessoa = Regex("""^(?i)(para|de|pix para|pix de|enviado para|recebido de)\s+(?=\p{L})""")
    private val linkDeComprovante = Regex("""(?<![a-z])(ver comprovante|ver detalhes|comprovante)(?![a-z])""")

    /** "Para Fulano" / "De Ciclano" (listas de Pix) => "Fulano" / "Ciclano". */
    private fun semPrefixoDePessoa(s: String): String = s.replace(prefixoDePessoa, "")

    private fun ignoravelTexto(s: String): Boolean = linkDeComprovante.containsMatchIn(PrintTexto.dobrar(s))

    private fun podeSerSubtitulo(l: Linha, hoje: LocalDate): Boolean {
        if (ignoravel(l, hoje) || PrintTexto.valores(l).isNotEmpty()) return false
        val d = PrintTexto.datas(l, hoje)
        return d.isEmpty() && !ignoravelTexto(l.n)
    }

    /** Categoria pela descrição; se cair no "Outros", tenta pelas linhas de operação ("Pix enviado" => Transferências). */
    internal fun categoria(desc: String, operacoes: String, tipo: TransactionType): String {
        val c = CategoryGuesser.guess(desc, tipo)
        if (!eOutros(c)) return c
        val c2 = CategoryGuesser.guess(operacoes, tipo)
        return if (eOutros(c2)) c else c2
    }

    internal fun eOutros(c: String) = c == "Outros" || c == "Outros ganhos"
}
