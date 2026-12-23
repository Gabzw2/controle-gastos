package br.casal.gastos.core.treinador

import br.casal.gastos.core.TransactionType
import java.time.Instant
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.YearMonth
import java.time.ZoneId

/** Lançamento confirmado e não apagado, já convertido para a zona do aparelho. */
data class TxTreinador(
    val id: String,
    val valorCents: Long,
    val tipo: TransactionType,
    val descricao: String,
    val categoria: String,
    val pessoa: String,
    val quando: LocalDateTime,
    val ocorreuEmMillis: Long,
    val criadoEmMillis: Long,
    val deNotificacao: Boolean,
    val dePrint: Boolean,
)

data class DividaTreinador(
    val id: String,
    val nome: String,
    val saldoInicialCents: Long,
    val saldoBaseCents: Long,
    val saldoBaseEmMillis: Long,
    val jurosCentesimosPctMes: Int,
    val parcelaMinCents: Long,
    val diaVencimento: Int,
    val quitadaEmMillis: Long?,
)

data class MetaTreinador(
    val id: String,
    val nome: String,
    val reserva: Boolean,
    val alvoCents: Long,
    val aporteMensalCents: Long,
    val concluidaEmMillis: Long?,
)

data class MovTreinador(
    val id: String,
    val deDivida: Boolean,
    val alvoId: String,
    val valorCents: Long,
    val quandoMillis: Long,
    val txId: String?,
)

data class ContaTreinador(
    val id: String,
    val nome: String,
    val valorCents: Long,
    val diaVencimento: Int,
    val categoria: String,
    val ativa: Boolean,
    /** "2026-12" quando paga naquele mês. */
    val pagaMes: String?,
)

data class DesejoTreinador(
    val id: String,
    val nome: String,
    val valorCents: Long,
    val lembrarEmMillis: Long,
    val esperando: Boolean,
    val desistiu: Boolean,
    val decididoEmMillis: Long?,
)

/**
 * Tudo que o painel precisa, já filtrado (sem apagados). [txs] deve cobrir pelo menos de 3 meses antes do início do
 * mês corrente até agora (meses fechados, semana anterior e gatilhos).
 */
data class EntradaPainel(
    val hoje: LocalDate,
    val agoraMillis: Long,
    val zona: ZoneId,
    val pessoa: String,
    val gastoGrandeCents: Long,
    val rendaMensalCents: Long,
    val estrategia: Estrategia,
    val extraDividasCents: Long,
    val txs: List<TxTreinador>,
    val dividas: List<DividaTreinador>,
    val metas: List<MetaTreinador>,
    val movimentos: List<MovTreinador>,
    val limites: Map<String, Long>,
    val contas: List<ContaTreinador>,
    val desejos: List<DesejoTreinador>,
    val checkins: Map<LocalDate, TipoDia>,
    val motivos: Map<String, Motivo>,
    /** código -> já vista. */
    val conquistas: Map<String, Boolean>,
    val avisosJaDados: Set<String>,
    val pendentesRevisao: Int,
)

/** [desbloquear]: códigos avaliados que ainda não estão gravados. */
data class ResultadoPainel(val painel: Painel, val desbloquear: Set<String>)

object MontarPainel {
    private const val DIA_MS = 24L * 60 * 60 * 1000
    const val JANELA_PERGUNTA_MS = 48L * 60 * 60 * 1000
    const val MESES_FECHADOS = 3

    fun montar(e: EntradaPainel): ResultadoPainel {
        val hoje = e.hoje
        val mes = YearMonth.from(hoje)
        fun dataDe(millis: Long): LocalDate = Instant.ofEpochMilli(millis).atZone(e.zona).toLocalDate()
        fun mesDe(millis: Long): YearMonth = YearMonth.from(dataDe(millis))

        val txMes = e.txs.filter { YearMonth.from(it.quando) == mes }
        val gastosMesLista = txMes.filter { it.tipo == TransactionType.EXPENSE }
        val gastosMes = gastosMesLista.sumOf { it.valorCents }
        val ganhosMes = txMes.filter { it.tipo == TransactionType.INCOME }.sumOf { it.valorCents }
        val gastosHoje = gastosMesLista.filter { it.quando.toLocalDate() == hoje }.sumOf { it.valorCents }
        val renda = maxOf(e.rendaMensalCents, ganhosMes)

        // ---- dívidas
        val movsDivida = e.movimentos.filter { it.deDivida }.groupBy { it.alvoId }
        val movsMeta = e.movimentos.filter { !it.deDivida }.groupBy { it.alvoId }
        fun pagoNoMes(id: String) = movsDivida[id].orEmpty().filter { mesDe(it.quandoMillis) == mes }.sumOf { it.valorCents }
        val saldos = e.dividas.associate { d ->
            d.id to Plano.saldoAtual(d.saldoBaseCents, d.saldoBaseEmMillis, movsDivida[d.id].orEmpty().map { it.quandoMillis to it.valorCents })
        }
        val ativas = e.dividas.filter { it.quitadaEmMillis == null && saldos.getValue(it.id) > 0 }
        val todasPagasNoMes = ativas.isNotEmpty() && ativas.all { pagoNoMes(it.id) >= it.parcelaMinCents }
        val inicioPlano = if (todasPagasNoMes) mes.plusMonths(1) else mes
        val plano = if (ativas.isEmpty()) null else Plano.simular(
            ativas.map { DividaPlano(it.id, it.nome, saldos.getValue(it.id), it.jurosCentesimosPctMes, it.parcelaMinCents) },
            e.extraDividasCents, e.estrategia, inicioPlano,
        )
        val alvo = plano?.ordem?.firstOrNull()
        val dividasResumo = e.dividas.map { d ->
            DividaResumo(d.id, d.nome, saldos.getValue(d.id), pagoNoMes(d.id), d.id == alvo, plano?.quitacaoPorDivida?.get(d.id),
                semJuros = d.jurosCentesimosPctMes <= 0)
        }

        // ---- metas
        val guardadoPorMeta = e.metas.associate { m -> m.id to movsMeta[m.id].orEmpty().sumOf { it.valorCents } }
        fun depositadoNoMes(id: String) = movsMeta[id].orEmpty().filter { mesDe(it.quandoMillis) == mes }.sumOf { it.valorCents }
        val metas = e.metas.map { m ->
            MetasCalc.progresso(m.id, m.nome, m.reserva, m.alvoCents, guardadoPorMeta.getValue(m.id), m.aporteMensalCents)
        }
        // ---- contas e reservado
        val contasAtivas = e.contas.filter { it.ativa }
        val contasReserva = contasAtivas.map {
            ContaReserva(it.id, it.nome, it.valorCents, it.diaVencimento, ContaPaga.quitada(it.pagaMes, mes),
                ContaPaga.quitada(it.pagaMes, mes.plusMonths(1)))
        }
        // conta marcada como paga sem lançamento: o dinheiro saiu, mas não está nos gastos
        val idsTx = e.txs.mapTo(HashSet()) { it.id }
        // vínculo com id que este celular não tem (cópia da mesma notificação): um gasto do mês com o mesmo nome e
        // valor representa a conta. Cada gasto vale por uma conta só.
        val vinculados = contasAtivas.mapNotNullTo(HashSet()) { ContaPaga.txIdDe(it.pagaMes) }
        val livres = gastosMesLista.filterTo(ArrayList()) { it.id !in vinculados }
        fun temCopia(c: ContaTreinador): Boolean {
            if (ContaPaga.txIdDe(c.pagaMes) == null) return false
            val i = livres.indexOfFirst {
                it.valorCents == c.valorCents && Recorrencia.nomeDe(it.descricao).equals(c.nome.trim(), ignoreCase = true)
            }
            if (i < 0) return false
            livres.removeAt(i)
            return true
        }
        val contasPagasSemGasto = contasAtivas.filter { ContaPaga.semLancamento(it.pagaMes, mes, idsTx) && !temCopia(it) }
            .sumOf { maxOf(0L, it.valorCents) }

        val guardadoMes = maxOf(0L, e.movimentos.filter { !it.deDivida && mesDe(it.quandoMillis) == mes }.sumOf { it.valorCents }) +
            e.movimentos.filter { it.deDivida && it.txId == null && mesDe(it.quandoMillis) == mes }.sumOf { it.valorCents } +
            contasPagasSemGasto
        val reservado = PodeGastarHoje.reservado(
            contasReserva,
            ativas.map { DividaReserva(it.parcelaMinCents, if (it.id == alvo) maxOf(0L, e.extraDividasCents) else 0L, pagoNoMes(it.id)) },
            e.metas.filter { m -> m.concluidaEmMillis == null && guardadoPorMeta.getValue(m.id) < m.alvoCents }
                .map { MetaReserva(it.aporteMensalCents, depositadoNoMes(it.id)) },
        )
        val podeGastar = PodeGastarHoje.calcular(
            EntradaPodeGastar(hoje, e.rendaMensalCents, ganhosMes, gastosMes, gastosHoje, guardadoMes, reservado)
        )

        // ---- envelopes
        fun gastosPorCategoria(m: YearMonth) = e.txs.filter { it.tipo == TransactionType.EXPENSE && YearMonth.from(it.quando) == m }
            .groupBy { it.categoria }.mapValues { (_, l) -> l.sumOf { it.valorCents } }
        val envelopes = Envelopes.avaliar(e.limites, gastosPorCategoria(mes), hoje)
        val avisos = Envelopes.avisosNovos(envelopes, mes, Envelopes.chavesDoMes(e.avisosJaDados, mes))
        val mesAnterior = mes.minusMonths(1)
        val sobras = Envelopes.sobras(Envelopes.avaliar(e.limites, gastosPorCategoria(mesAnterior), mesAnterior.atEndOfMonth()))

        // ---- sequência, dias sem gasto
        val sequencia = Sequencia.calcular(e.checkins, hoje)
        val primeiroUso = listOfNotNull(e.checkins.keys.minOrNull(), e.txs.minOfOrNull { it.quando.toLocalDate() }).minOrNull() ?: hoje
        val variavelPorDia = e.txs.filter { it.tipo == TransactionType.EXPENSE && it.categoria !in SemGasto.CATEGORIAS_FIXAS }
            .groupBy { it.quando.toLocalDate() }.mapValues { (_, l) -> l.sumOf { it.valorCents } }
        val semGasto = SemGasto.contar(variavelPorDia, primeiroUso, hoje)
        val ontem = hoje.minusDays(1)
        val atividadeOntem = e.checkins[ontem] == TipoDia.FEITO ||
            e.txs.any { it.quando.toLocalDate() == ontem || dataDe(it.criadoEmMillis) == ontem } ||
            e.movimentos.any { dataDe(it.quandoMillis) == ontem }

        // ---- perguntas e gatilhos (pessoais)
        val perguntas = e.txs.asSequence()
            .filter {
                it.tipo == TransactionType.EXPENSE && it.pessoa == e.pessoa && it.valorCents >= e.gastoGrandeCents &&
                    it.ocorreuEmMillis >= e.agoraMillis - JANELA_PERGUNTA_MS && it.id !in e.motivos
            }
            .sortedByDescending { it.ocorreuEmMillis }
            .take(1)
            .map { PerguntaMotivo(it.id, it.valorCents, it.descricao) }
            .toList()
        val marcados = e.txs.filter { it.tipo == TransactionType.EXPENSE && it.id in e.motivos }.map {
            GastoMarcado(it.valorCents, it.quando, it.categoria, e.motivos.getValue(it.id),
                GatilhosCalc.horaConfiavel(it.deNotificacao, it.criadoEmMillis, it.ocorreuEmMillis))
        }
        val gatilhos = GatilhosCalc.calcular(marcados)

        // ---- desejos
        val prontos = e.desejos.filter { it.esperando && it.lembrarEmMillis <= e.agoraMillis }
            .sortedBy { it.lembrarEmMillis }.map { DesejoPronto(it.id, it.nome, it.valorCents) }
        val poupado = e.desejos.filter { it.desistiu && it.decididoEmMillis != null && mesDe(it.decididoEmMillis) == mes }
            .sumOf { it.valorCents }

        // ---- previsão, contas próximas
        val fixosPagos = contasReserva.filter { it.pagaNoMes }.sumOf { it.valorCents }
        // as contas pagas sem lançamento entram como gasto fixo já feito (não viram ritmo diário)
        val previsao = PrevisaoMes.calcular(hoje, renda, gastosMes + contasPagasSemGasto, fixosPagos, reservado)
        val contasProximas = ContasCalc.proximas(contasReserva, hoje)

        // ---- saúde
        val reservas = metas.filter { it.reserva }
        val saude = Saude.calcular(
            EntradaSaude(
                rendaCents = renda,
                gastosCents = gastosMes,
                dividaInicialCents = e.dividas.sumOf { maxOf(0L, it.saldoInicialCents) },
                dividaAtualCents = ativas.sumOf { saldos.getValue(it.id) },
                reservaGuardadaCents = reservas.sumOf { it.guardadoCents },
                reservaAlvoCents = reservas.sumOf { it.alvoCents },
                envelopesTotal = envelopes.size,
                envelopesDentro = envelopes.count { it.pct < 100 },
                sequencia = sequencia.atual,
            )
        )

        // ---- meses fechados (limites e média de gastos)
        val mesesFechados = (1..MESES_FECHADOS).map { mes.minusMonths(it.toLong()) }
            .filter { m -> !m.isBefore(YearMonth.from(primeiroUso)) && e.txs.any { YearMonth.from(it.quando) == m } }
        val mesesDentro = if (e.limites.none { it.value > 0 }) 0 else mesesFechados.count { m ->
            Envelopes.avaliar(e.limites, gastosPorCategoria(m), m.atEndOfMonth()).all { it.gastoCents <= it.limiteCents }
        }
        val media = if (mesesFechados.isEmpty()) gastosMes
        else mesesFechados.sumOf { m -> gastosPorCategoria(m).values.sum() } / mesesFechados.size

        // ---- semana (ISO, segunda até hoje) e a anterior inteira
        val segunda = Sequencia.inicioSemana(hoje)
        fun naSemana(d: LocalDate, ini: LocalDate) = !d.isBefore(ini) && d.isBefore(ini.plusDays(7))
        val gastosSemana = e.txs.filter { it.tipo == TransactionType.EXPENSE && naSemana(it.quando.toLocalDate(), segunda) && !it.quando.toLocalDate().isAfter(hoje) }
        val gastosSemanaAnt = e.txs.filter { it.tipo == TransactionType.EXPENSE && naSemana(it.quando.toLocalDate(), segunda.minusDays(7)) }
        val top = gastosSemana.groupBy { it.categoria }.map { (c, l) -> c to l.sumOf { it.valorCents } }
            .sortedWith(compareByDescending<Pair<String, Long>> { it.second }.thenBy { it.first }).firstOrNull()
        val semanaSemGasto = generateSequence(segunda) { it.plusDays(1) }.takeWhile { it.isBefore(hoje) }
            .count { !it.isBefore(primeiroUso) && (variavelPorDia[it] ?: 0L) <= 0L }
        val semana = SemanaNumeros(
            gastosCents = gastosSemana.sumOf { it.valorCents },
            gastosSemanaAnteriorCents = gastosSemanaAnt.sumOf { it.valorCents },
            topCategoria = top?.first,
            topCategoriaCents = top?.second ?: 0L,
            diasSemGasto = semanaSemGasto,
            pagoDividasCents = e.movimentos.filter { it.deDivida && naSemana(dataDe(it.quandoMillis), segunda) }.sumOf { it.valorCents },
            guardadoCents = e.movimentos.filter { !it.deDivida && naSemana(dataDe(it.quandoMillis), segunda) }.sumOf { it.valorCents },
        )

        // ---- recentes (24 h) para as falas
        val quitouRecente = e.dividas.filter { it.quitadaEmMillis != null && it.quitadaEmMillis >= e.agoraMillis - DIA_MS }
            .maxByOrNull { it.quitadaEmMillis ?: 0L }?.nome
        val marcoRecente = e.metas.mapNotNull { m ->
            val ultimo = movsMeta[m.id].orEmpty().filter { it.quandoMillis >= e.agoraMillis - DIA_MS && it.valorCents > 0 }
                .maxByOrNull { it.quandoMillis } ?: return@mapNotNull null
            val depois = guardadoPorMeta.getValue(m.id)
            MetasCalc.marcoCruzado(depois - ultimo.valorCents, depois, m.alvoCents)?.let { m.nome to it }
        }.maxByOrNull { it.second }

        // ---- conquistas
        val fatos = FatosConquista(
            checkins = e.checkins.count { it.value == TipoDia.FEITO },
            recordeSequencia = sequencia.recorde,
            dividasCadastradas = e.dividas.size,
            pagamentos = e.movimentos.count { it.deDivida && it.valorCents > 0 },
            dividasQuitadas = e.dividas.count { it.quitadaEmMillis != null || (it.saldoInicialCents > 0 && saldos.getValue(it.id) <= 0) },
            dividasAtivas = ativas.size,
            reservaPct = reservas.maxOfOrNull { it.pct } ?: 0,
            metasConcluidas = e.metas.count { m -> !m.reserva && (m.concluidaEmMillis != null || (m.alvoCents > 0 && guardadoPorMeta.getValue(m.id) >= m.alvoCents)) },
            mesesDentroDosLimites = mesesDentro,
            diasSemGasto = semGasto.noMes,
            desejosEsperados = e.desejos.count { !it.esperando && it.decididoEmMillis != null && it.decididoEmMillis >= it.lembrarEmMillis },
            printsLidos = e.txs.count { it.dePrint },
            motivosRespondidos = e.motivos.size,
        )
        val avaliadas = Conquistas.avaliar(fatos).map { it.name }.toSet()
        val desbloquear = avaliadas - e.conquistas.keys
        val todas = e.conquistas.keys + avaliadas
        val novas = e.conquistas.filterValues { vista -> !vista }.keys.toList() + desbloquear.sorted()

        val temDados = e.rendaMensalCents > 0 || txMes.isNotEmpty() || e.dividas.isNotEmpty() || e.metas.isNotEmpty() ||
            e.limites.isNotEmpty() || e.contas.isNotEmpty()

        val painel = Painel(
            hoje = hoje,
            temDados = temDados,
            podeGastar = podeGastar,
            saude = saude,
            sequencia = sequencia,
            envelopes = envelopes,
            avisosEnvelope = avisos,
            dividas = dividasResumo,
            plano = plano,
            metas = metas,
            contasProximas = contasProximas,
            desejosProntos = prontos,
            perguntas = perguntas,
            gatilhos = gatilhos,
            previsao = previsao,
            diasSemGasto = semGasto,
            conquistas = todas,
            conquistasNovas = novas.distinct(),
            semana = semana,
            rendaMesCents = renda,
            ganhosMesCents = ganhosMes,
            gastosMesCents = gastosMes,
            guardadoMesCents = guardadoMes,
            reservadoRestanteCents = reservado,
            pendentesRevisao = e.pendentesRevisao,
            congelouOntem = e.checkins[hoje.minusDays(1)] == TipoDia.CONGELADO || hoje.minusDays(1) in sequencia.congelarAgora,
            poupadoEmDesejosMesCents = poupado,
            quitouRecente = quitouRecente,
            marcoRecente = marcoRecente,
            sobrasMesAnterior = sobras,
            reservaSugeridaCents = MetasCalc.reservaSugerida(media),
            estrategia = e.estrategia,
            extraDividasCents = e.extraDividasCents,
            atividadeOntem = atividadeOntem,
        )
        return ResultadoPainel(painel, desbloquear)
    }
}
