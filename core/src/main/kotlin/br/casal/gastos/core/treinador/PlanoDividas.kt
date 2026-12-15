package br.casal.gastos.core.treinador

import java.time.Instant
import java.time.LocalDate
import java.time.YearMonth
import java.time.ZoneId

data class DividaPlano(
    val id: String,
    val nome: String,
    val saldoCents: Long,
    /** 12,5% a.m. = 1250. */
    val jurosCentesimosPctMes: Int,
    val parcelaMinCents: Long,
)

data class MesPlano(
    val mes: YearMonth,
    val pagamentos: Map<String, Long>,
    val jurosCents: Long,
    val saldoTotalCents: Long,
    val quitadas: List<String>,
)

data class PlanoDividas(
    val ordem: List<String>,
    val meses: List<MesPlano>,
    val quitacaoPorDivida: Map<String, YearMonth>,
    val quitacaoTotal: YearMonth?,
    val totalJurosCents: Long,
    val totalPagoCents: Long,
    val viavel: Boolean,
    val travada: String?,
    /** Nenhuma parcela mínima nem extra: não há com o que montar o plano ("Defina uma parcela ou um valor extra"). */
    val semOrcamento: Boolean = false,
)

object Plano {
    const val MAX_MESES = 600
    const val FATOR_EXPLOSAO = 10L

    fun ordenar(dividas: List<DividaPlano>, estrategia: Estrategia): List<DividaPlano> = when (estrategia) {
        Estrategia.BOLA_DE_NEVE -> dividas.sortedWith(
            compareBy<DividaPlano> { it.saldoCents }.thenByDescending { it.jurosCentesimosPctMes }.thenBy { it.id }
        )
        Estrategia.AVALANCHE -> dividas.sortedWith(
            compareByDescending<DividaPlano> { it.jurosCentesimosPctMes }.thenBy { it.saldoCents }.thenBy { it.id }
        )
    }

    /**
     * Simula mês a mês a partir de [inicio]: (1) juros arredondados somados ao saldo; (2) cada dívida recebe a mínima
     * (limitada ao saldo); (3) o resto do orçamento (extra + soma das mínimas iniciais) vai para a primeira da ordem
     * com saldo e transborda para a seguinte no mesmo mês.
     */
    fun simular(dividas: List<DividaPlano>, extraMensalCents: Long, estrategia: Estrategia, inicio: YearMonth): PlanoDividas {
        val ativas = ordenar(dividas.filter { it.saldoCents > 0 }, estrategia)
        val ordem = ativas.map { it.id }
        if (ativas.isEmpty()) {
            return PlanoDividas(ordem, emptyList(), emptyMap(), null, 0L, 0L, viavel = true, travada = null)
        }
        val saldo = LinkedHashMap<String, Long>().apply { ativas.forEach { put(it.id, it.saldoCents) } }
        val inicialTotal = ativas.sumOf { it.saldoCents }
        val orcamento = maxOf(0L, extraMensalCents) + ativas.sumOf { maxOf(0L, it.parcelaMinCents) }
        if (orcamento <= 0L) {
            return PlanoDividas(ordem, emptyList(), emptyMap(), null, 0L, 0L, viavel = false, travada = ordem.first(), semOrcamento = true)
        }
        val meses = ArrayList<MesPlano>()
        val quitacao = LinkedHashMap<String, YearMonth>()
        var totalJuros = 0L
        var totalPago = 0L
        var mes = inicio
        var ultimoJuros: Map<String, Long> = emptyMap()
        var ultimoPago: Map<String, Long> = emptyMap()
        while (true) {
            // (1) juros
            val juros = LinkedHashMap<String, Long>()
            for (d in ativas) {
                val s = saldo.getValue(d.id)
                if (s <= 0) continue
                val j = (s * d.jurosCentesimosPctMes + 5000) / 10000
                juros[d.id] = j
                saldo[d.id] = s + j
            }
            val jurosMes = juros.values.sum()
            // (2) mínimas
            val pagos = LinkedHashMap<String, Long>()
            for (d in ativas) {
                val s = saldo.getValue(d.id)
                if (s <= 0) continue
                val p = minOf(maxOf(0L, d.parcelaMinCents), s)
                if (p > 0) {
                    pagos[d.id] = p
                    saldo[d.id] = s - p
                }
            }
            // (3) o que sobrou do orçamento, pela ordem, com transbordo
            var resto = orcamento - pagos.values.sum()
            for (d in ativas) {
                if (resto <= 0) break
                val s = saldo.getValue(d.id)
                if (s <= 0) continue
                val p = minOf(resto, s)
                pagos[d.id] = (pagos[d.id] ?: 0L) + p
                saldo[d.id] = s - p
                resto -= p
            }
            val quitadasMes = ativas.filter { it.id !in quitacao && saldo.getValue(it.id) <= 0 }.map { it.id }
            quitadasMes.forEach { quitacao[it] = mes }
            val total = saldo.values.sum()
            val pagoMes = pagos.values.sum()
            totalJuros += jurosMes
            totalPago += pagoMes
            meses += MesPlano(mes, pagos.toMap(), jurosMes, total, quitadasMes)
            ultimoJuros = juros
            ultimoPago = pagos
            if (total <= 0) {
                return PlanoDividas(ordem, meses, quitacao, mes, totalJuros, totalPago, viavel = true, travada = null)
            }
            if (meses.size >= MAX_MESES || total > FATOR_EXPLOSAO * inicialTotal) break
            mes = mes.plusMonths(1)
        }
        val travada = ativas.firstOrNull { d ->
            saldo.getValue(d.id) > 0 && (ultimoJuros[d.id] ?: 0L) >= (ultimoPago[d.id] ?: 0L)
        }?.id ?: ativas.firstOrNull { saldo.getValue(it.id) > 0 }?.id
        return PlanoDividas(ordem, meses, quitacao, null, totalJuros, totalPago, viavel = false, travada = travada)
    }

    /** (bola de neve, avalanche). */
    fun comparar(dividas: List<DividaPlano>, extra: Long, inicio: YearMonth): Pair<PlanoDividas, PlanoDividas> =
        simular(dividas, extra, Estrategia.BOLA_DE_NEVE, inicio) to simular(dividas, extra, Estrategia.AVALANCHE, inicio)

    /**
     * Saldo atual = saldo base menos os pagamentos feitos DEPOIS da base. [pagamentos] = (quandoMillis, valorCents).
     * Nunca negativo.
     */
    fun saldoAtual(saldoBaseCents: Long, saldoBaseEmMillis: Long, pagamentos: List<Pair<Long, Long>>): Long =
        maxOf(0L, saldoBaseCents - pagamentos.filter { it.first > saldoBaseEmMillis }.sumOf { it.second })

    /** Data (na [zona]) em que o saldo base foi informado. */
    fun dataDaBase(saldoBaseEmMillis: Long, zona: ZoneId): LocalDate =
        Instant.ofEpochMilli(saldoBaseEmMillis).atZone(zona).toLocalDate()

    /**
     * Pagamento com data ANTERIOR ao dia em que o saldo foi informado: ele já está dentro desse saldo e não é
     * descontado de novo (a tela avisa "este pagamento já está no saldo informado").
     */
    fun pagamentoJaNoSaldo(dia: LocalDate, saldoBaseEmMillis: Long, zona: ZoneId): Boolean =
        dia.isBefore(dataDaBase(saldoBaseEmMillis, zona))

    /**
     * Instante a gravar para um pagamento feito em [dia]:
     * - hoje: o instante atual (sempre depois da base, mesmo que a dívida tenha sido cadastrada há pouco);
     * - o próprio dia da base (antes de hoje): logo depois da base;
     * - outro dia depois da base: meio-dia;
     * - dia anterior à base: meio-dia (fica antes da base e não desconta, ver [pagamentoJaNoSaldo]).
     */
    fun instantePagamento(dia: LocalDate, agoraMillis: Long, saldoBaseEmMillis: Long, zona: ZoneId): Long {
        val hoje = Instant.ofEpochMilli(agoraMillis).atZone(zona).toLocalDate()
        val meioDia = dia.atTime(12, 0).atZone(zona).toInstant().toEpochMilli()
        return when {
            dia == hoje -> maxOf(agoraMillis, saldoBaseEmMillis + 1)
            pagamentoJaNoSaldo(dia, saldoBaseEmMillis, zona) -> meioDia
            dia == dataDaBase(saldoBaseEmMillis, zona) -> maxOf(meioDia, saldoBaseEmMillis + 1)
            else -> meioDia
        }
    }

    /**
     * quitadaEmMillis depois de um pagamento ser registrado ou desfeito: saldo acima de zero reabre (null); zerado
     * mantém a data já gravada ou usa [agoraMillis].
     */
    fun quitadaEm(atualMillis: Long?, saldoAtualCents: Long, agoraMillis: Long): Long? =
        if (saldoAtualCents > 0) null else atualMillis ?: agoraMillis
}
