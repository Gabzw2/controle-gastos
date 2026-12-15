package br.casal.gastos.data.treinador

import android.content.SharedPreferences
import android.util.Log
import br.casal.gastos.core.treinador.AvisoEnvelope
import br.casal.gastos.core.treinador.ContaTreinador
import br.casal.gastos.core.treinador.DesejoTreinador
import br.casal.gastos.core.treinador.DividaTreinador
import br.casal.gastos.core.treinador.EntradaPainel
import br.casal.gastos.core.treinador.Envelopes
import br.casal.gastos.core.treinador.MetaTreinador
import br.casal.gastos.core.treinador.MontarPainel
import br.casal.gastos.core.treinador.MovTreinador
import br.casal.gastos.core.treinador.Painel
import br.casal.gastos.core.treinador.ResultadoPainel
import br.casal.gastos.core.treinador.TipoDia
import br.casal.gastos.core.treinador.TxTreinador
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.UserPrefs
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.channels.awaitClose
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.callbackFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.flow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onEach
import java.time.Instant
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.YearMonth
import java.time.ZoneId

/**
 * Junta Room + prefs e chama o :core ([MontarPainel]). É a ÚNICA fonte da UI, das falas e do worker.
 * Efeitos colaterais de [observe]/[agora]: grava os congelamentos da sequência e desbloqueia as conquistas avaliadas
 * (as duas escritas são idempotentes, então a reemissão que elas causam para sozinha).
 */
class PainelTreinador(
    private val tx: TransactionRepository,
    private val treinador: TreinadorRepository,
    private val prefs: UserPrefs,
) {

    /** Reemite quando qualquer tabela muda e na virada do dia (ticker de 1 min comparando LocalDate). Sempre do mês corrente. */
    @OptIn(ExperimentalCoroutinesApi::class)
    fun observe(zona: ZoneId = ZoneId.systemDefault()): Flow<Painel> =
        diaAtual(zona)
            .flatMapLatest { hoje -> montarFluxo(hoje, zona) }
            .onEach { aplicarEfeitos(it) }
            .map { it.painel }
            .conflate()
            .flowOn(Dispatchers.Default)

    /** Uma foto do painel agora (para o Worker). */
    suspend fun agora(zona: ZoneId = ZoneId.systemDefault()): Painel = observe(zona).first()

    /**
     * Guarda os avisos de envelope já mostrados (cada um sai uma vez) e limpa as chaves de outros meses.
     * Acréscimo de A: chame depois de exibir [Painel.avisosEnvelope].
     */
    fun marcarAvisosDados(avisos: List<AvisoEnvelope>, zona: ZoneId = ZoneId.systemDefault()) {
        if (avisos.isEmpty()) return
        val mes = YearMonth.now(zona)
        prefs.avisosEnvelope = Envelopes.chavesDoMes(prefs.avisosEnvelope, mes) + avisos.map { it.chave }
    }

    // ---------------------------------------------------------------- montagem

    private fun diaAtual(zona: ZoneId): Flow<LocalDate> = flow {
        while (true) {
            emit(LocalDate.now(zona))
            delay(TICK_MS)
        }
    }.distinctUntilChanged()

    /**
     * Muda quando uma preferência que o painel usa muda (nome, gasto grande, avisos). O cursor da sincronização e
     * as outras chaves mudam o tempo todo e não pedem recálculo. Chave null = prefs limpas (Android 11+).
     */
    private fun prefsMudou(): Flow<Unit> = callbackFlow {
        val usadas = prefs.chavesDoPainel
        val ouvinte = SharedPreferences.OnSharedPreferenceChangeListener { _, chave ->
            if (chave == null || chave in usadas) trySend(Unit)
        }
        prefs.registrarOuvinte(ouvinte)
        trySend(Unit)
        awaitClose { prefs.removerOuvinte(ouvinte) }
    }.conflate()

    private fun montarFluxo(hoje: LocalDate, zona: ZoneId): Flow<ResultadoPainel> {
        val inicioJanela = YearMonth.from(hoje).minusMonths(MESES_JANELA).atDay(1).atStartOfDay(zona).toInstant().toEpochMilli()
        val fimJanela = hoje.plusDays(1).atStartOfDay(zona).toInstant().toEpochMilli() + FOLGA_FUTURO_MS
        val desdeCheckin = hoje.minusDays(DIAS_CHECKIN).toEpochDay()

        val fontes: List<Flow<Any>> = listOf(
            tx.observeConfirmed(inicioJanela, fimJanela),
            tx.observePendingCount(),
            treinador.observeDividas(),
            treinador.observeMetas(),
            treinador.observeMovimentos(),
            treinador.observeLimites(),
            treinador.observeContas(),
            treinador.observeDesejos(),
            treinador.observeConfig(),
            treinador.observeCheckins(desdeCheckin),
            treinador.observeMotivos(),
            treinador.observeConquistas(),
            prefsMudou(),
        )
        return combine(fontes) { v ->
            @Suppress("UNCHECKED_CAST")
            val entrada = EntradaPainel(
                hoje = hoje,
                agoraMillis = System.currentTimeMillis(),
                zona = zona,
                pessoa = prefs.personName,
                gastoGrandeCents = prefs.gastoGrandeCents,
                rendaMensalCents = (v[8] as ConfigCasa).rendaMensalCents,
                estrategia = (v[8] as ConfigCasa).estrategia,
                extraDividasCents = (v[8] as ConfigCasa).extraDividasCents,
                txs = (v[0] as List<TransactionEntity>).map { paraTx(it, zona) },
                dividas = (v[2] as List<DividaEntity>).map {
                    DividaTreinador(it.id, it.nome, it.saldoInicialCents, it.saldoBaseCents, it.saldoBaseEmMillis,
                        it.jurosCentesimosPctMes, it.parcelaMinCents, it.diaVencimento, it.quitadaEmMillis)
                },
                metas = (v[3] as List<MetaEntity>).map {
                    MetaTreinador(it.id, it.nome, it.tipo == TipoMeta.RESERVA, it.alvoCents, it.aporteMensalCents, it.concluidaEmMillis)
                },
                movimentos = (v[4] as List<MovimentoEntity>).map {
                    MovTreinador(it.id, it.alvoTipo == AlvoTipo.DIVIDA, it.alvoId, it.valorCents, it.quandoMillis, it.txId)
                },
                limites = (v[5] as List<LimiteEntity>).filter { it.limiteCents > 0 }.associate { it.categoria to it.limiteCents },
                contas = (v[6] as List<ContaFixaEntity>).map {
                    ContaTreinador(it.id, it.nome, it.valorCents, it.diaVencimento, it.categoria, it.ativa, it.pagaMes)
                },
                desejos = (v[7] as List<DesejoEntity>).map {
                    DesejoTreinador(it.id, it.nome, it.valorCents, it.lembrarEmMillis,
                        esperando = it.estado == EstadoDesejo.ESPERANDO,
                        desistiu = it.estado == EstadoDesejo.DESISTIU,
                        decididoEmMillis = it.decididoEmMillis)
                },
                checkins = (v[9] as List<CheckinEntity>).associate { LocalDate.ofEpochDay(it.dia) to it.tipo },
                motivos = (v[10] as List<TxMotivoEntity>).associate { it.txId to it.motivo },
                conquistas = (v[11] as List<ConquistaEntity>).associate { it.codigo to it.vista },
                avisosJaDados = prefs.avisosEnvelope,
                pendentesRevisao = v[1] as Int,
            )
            MontarPainel.montar(entrada)
        }
    }

    private suspend fun aplicarEfeitos(r: ResultadoPainel) {
        try {
            for (dia in r.painel.sequencia.congelarAgora) treinador.registrarCheckin(dia, TipoDia.CONGELADO)
            if (r.desbloquear.isNotEmpty()) treinador.desbloquear(r.desbloquear)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "efeitos do painel falharam: ${e.javaClass.simpleName}")
        }
    }

    private fun paraTx(t: TransactionEntity, zona: ZoneId): TxTreinador = TxTreinador(
        id = t.id,
        valorCents = t.amountCents,
        tipo = t.type,
        descricao = t.description,
        categoria = t.category,
        pessoa = t.person,
        quando = LocalDateTime.ofInstant(Instant.ofEpochMilli(t.occurredAtMillis), zona),
        ocorreuEmMillis = t.occurredAtMillis,
        criadoEmMillis = t.createdAtMillis,
        deNotificacao = t.source == TxSource.NOTIFICATION,
        dePrint = t.source == TxSource.PRINT,
    )

    private companion object {
        const val TAG = "GastosPainel"
        const val TICK_MS = 60_000L
        /** Meses fechados olhados para trás (limites cumpridos, média de gastos, gatilhos). */
        const val MESES_JANELA = 3L
        /** Lançamento com hora um pouco no futuro (relógio do outro celular) ainda entra. */
        const val FOLGA_FUTURO_MS = 60L * 60 * 1000
        /** Histórico de check-ins carregado (sequência e recorde). */
        const val DIAS_CHECKIN = 400L
    }
}
