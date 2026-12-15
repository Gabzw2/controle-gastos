package br.casal.gastos.core.prints

import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.prints.PrintTexto.Linha
import java.time.LocalDate

/**
 * Pedido de loja ou de delivery: 1 candidato; numa lista de pedidos ("Meus pedidos"), 1 por bloco terminado
 * no total. O valor é sempre o total (nunca subtotal, desconto, frete, taxa, cashback nem preço de item).
 */
internal object ParserPedido {

    const val AVISO_DATA_ENTREGA = "A data do print é a da entrega, não a da compra: confira"
    const val AVISO_SEM_TOTAL = "Não achei o total do pedido: confira o valor"

    private val linhaTotal = Regex("""(?<![a-z])total(?![a-z])""")
    private val naoTotal = Regex("""subtotal|total (de|dos) (itens|produtos)|total sem|total economizado|economia total""")
    private val cancelado = Regex("""^(pedido\s+)?(cancelad[oa]|reembolsad[oa]|devolvid[oa]|estornad[oa])""")
    private val status = Regex(
        """^(pedido\s+)?(concluid|entregue|chegou|cancelad|reembolsad|devolvid|a caminho|em preparo|em preparacao|""" +
            """saiu para|confirmad|em transito|aguardando|pagamento aprovado|aprovad|enviad|preparando|finalizad|""" +
            """realizad|feito|chega |previsao|entrega prevista|em separacao|pronto)""",
    )
    private val cabecalho = Regex("""^(pedido|compra|meus pedidos|minhas compras|detalhes|resumo|historico)(?![a-z])""")
    private val cabecalhoDelivery = Regex("""^pedido(?![a-z])""")
    private val quantidade = Regex("""^(\d+\s*x(?![a-z])|x\s*\d+|\d+\s+unidades?|qtd|quantidade)""")
    private val dataDaCompra = Regex("""realizad|feito|concluid|efetuad|pedido em|comprado em|compra em|data do pedido|data da compra""")
    private val dataDeEntrega = Regex("""chegou|entregue|entrega|chega |previsao|receba""")
    private val vendidoPor = Regex("""vendido (por|e entregue por)[\s:]*""")

    private val emNx = Regex("""(?<![a-z])em\s+\d{1,2}\s*x(?![a-z])""")
    private val semValorDeCompra = Regex("""frete|desconto|taxa|cashback|economi|cupom""")
    private val naoEhNome = Regex(
        """^(produto|item|itens|frete|entrega|pagamento|forma de|cartao|mastercard|visa|elo|pix|endereco|rastre)""",
    )

    private data class Bloco(val inicio: Int, val fim: Int, val total: Int?)

    fun ler(ls: List<Linha>, tipo: TipoPrint, hoje: LocalDate): ResultadoPrint {
        val totais = ls.indices.filter { i ->
            val f = ls[i].f
            linhaTotal.containsMatchIn(f) && !naoTotal.containsMatchIn(f) && PrintTexto.valores(ls[i]).isNotEmpty()
        }
        val porTipo = totais.groupBy { tipoDeTotal(ls[it].f) }
        val repetido = porTipo.entries.firstOrNull { it.value.size >= 2 }
        val blocos = if (repetido != null) {
            // lista de pedidos: cada total daquele tipo fecha um bloco
            var ini = 0
            repetido.value.map { t -> Bloco(ini, t, t).also { ini = t + 1 } }
        } else {
            val melhor = totais.minByOrNull { tipoDeTotal(ls[it].f) * 1000 + it }
            listOf(Bloco(0, ls.lastIndex, melhor))
        }
        val unico = blocos.size == 1
        val candidatos = mutableListOf<Candidato>()
        var ignoradas = 0
        for (b in blocos) {
            // status de cancelado/reembolsado/devolvido até 2 linhas depois do total descarta o bloco
            val depois = if (b.total != null) (b.total + 1..minOf(ls.lastIndex, b.total + 2)) else IntRange.EMPTY
            val noBloco = if (unico) (b.inicio..b.fim) else IntRange.EMPTY
            if ((depois + noBloco).any { cancelado.containsMatchIn(ls[it].f.trim()) }) {
                ignoradas++
                continue
            }
            ler(ls, b, tipo, hoje)?.let { candidatos += it }
        }
        return ResultadoPrint(tipo, candidatos, ignoradas)
    }

    /** 0 = "total pago", 1 = "total do pedido", 2 = "total". */
    private fun tipoDeTotal(f: String): Int = when {
        f.contains("total pago") || f.contains("valor pago") -> 0
        f.contains("total do pedido") || f.contains("total da compra") -> 1
        else -> 2
    }

    private fun ler(ls: List<Linha>, b: Bloco, tipo: TipoPrint, hoje: LocalDate): Candidato? {
        val linhas = (b.inicio..b.fim).toList()
        val avisos = mutableListOf<String>()
        var confianca = Confianca.ALTA

        // parcelamento "3x R$ 83,00" (no bloco)
        val parcela = linhas.firstNotNullOfOrNull { i ->
            PrintTexto.parcela(ls[i], null)?.takeIf {
                it.valorParcelaCents != null || ls[i].f.contains("parcela") || emNx.containsMatchIn(ls[i].f)
            }
        }
        val valor = when {
            b.total != null -> PrintTexto.valores(ls[b.total]).last().cents
            parcela?.valorParcelaCents != null -> parcela.valorParcelaCents * parcela.total
            else -> {
                // sem total: o maior valor que não seja de frete, desconto, taxa ou cashback
                avisos += AVISO_SEM_TOTAL
                confianca = Confianca.BAIXA
                linhas.filter { i -> !semValorDeCompra.containsMatchIn(ls[i].f) }
                    .flatMap { PrintTexto.valores(ls[it]) }.maxOfOrNull { it.cents } ?: return null
            }
        }

        // descrição
        val delivery = tipo == TipoPrint.PEDIDO_DELIVERY
        val inicioDesc = if (delivery) {
            linhas.firstOrNull { cabecalhoDelivery.containsMatchIn(ls[it].f.trim()) }?.let { it + 1 } ?: b.inicio
        } else {
            b.inicio
        }
        var desc = (inicioDesc..b.fim).firstNotNullOfOrNull { i -> textoLivre(ls[i], hoje) }
        if (!delivery) {
            val vendedor = linhas.firstNotNullOfOrNull { i ->
                vendidoPor.find(ls[i].f)?.let { m -> PrintTexto.limpar(ls[i].n.substring(m.range.last + 1)).ifEmpty { null } }
            }
            if (vendedor != null) desc = if (desc == null) vendedor else "$desc - $vendedor"
        }
        if (desc == null) {
            desc = if (delivery) "Pedido de delivery" else "Compra online"
            if (confianca == Confianca.ALTA) confianca = Confianca.MEDIA
        }

        // data: "realizado/feito/concluído em ..." vale; data de entrega vale com aviso; sem data => null
        val datadas = linhas.mapNotNull { i ->
            if (ls[i].f.contains("vencimento") || ls[i].f.contains("validade")) return@mapNotNull null
            PrintTexto.datas(ls[i], hoje).firstOrNull()?.let { ls[i] to it }
        }
        val daCompra = datadas.firstOrNull { dataDaCompra.containsMatchIn(it.first.f) }
            ?: datadas.firstOrNull { !dataDeEntrega.containsMatchIn(it.first.f) }
        val escolhida = daCompra ?: datadas.firstOrNull()
        if (escolhida == null) {
            if (confianca == Confianca.ALTA) confianca = Confianca.MEDIA
        } else if (daCompra == null) {
            avisos += AVISO_DATA_ENTREGA
            if (confianca == Confianca.ALTA) confianca = Confianca.MEDIA
        }

        var categoria = PrintParser.categoria(desc, "", TransactionType.EXPENSE)
        if (PrintParser.eOutros(categoria)) categoria = if (delivery) "Alimentação" else "Compras"

        return Candidato(
            valorCents = valor,
            tipo = TransactionType.EXPENSE,
            descricao = desc,
            data = escolhida?.second?.data,
            hora = escolhida?.let { PrintTexto.hora(it.first)?.hora },
            parcelaAtual = null,
            parcelaTotal = parcela?.total,
            categoria = categoria,
            banco = null,
            confianca = confianca,
            avisos = avisos,
        )
    }

    /** Linha de texto que pode ser o nome do pedido: sem valor, sem data, não é cabeçalho, status nem quantidade. */
    private fun textoLivre(l: Linha, hoje: LocalDate): String? {
        val f = l.f.trim()
        if (f.none { it.isLetter() }) return null
        if (PrintTexto.valores(l).isNotEmpty() || PrintTexto.datas(l, hoje).isNotEmpty()) return null
        if (cabecalho.containsMatchIn(f) || status.containsMatchIn(f) || quantidade.containsMatchIn(f)) return null
        if (vendidoPor.containsMatchIn(f) || PrintParser.ignoravel(l, hoje)) return null
        if (naoEhNome.containsMatchIn(f)) return null
        return PrintTexto.limpar(l.n).ifEmpty { null }
    }
}
