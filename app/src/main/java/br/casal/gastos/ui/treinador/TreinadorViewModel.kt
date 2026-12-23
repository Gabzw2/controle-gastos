package br.casal.gastos.ui.treinador

import android.content.Context
import android.util.Log
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import br.casal.gastos.AppContainer
import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.treinador.*
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import br.casal.gastos.data.treinador.*
import br.casal.gastos.mascot.MascotEvent
import br.casal.gastos.mascot.MascotEventBus
import br.casal.gastos.treinador.TreinadorAgenda
import br.casal.gastos.ui.screens.limitesDoMes
import java.time.Instant
import java.time.LocalDate
import java.time.YearMonth
import java.time.ZoneId
import java.util.UUID
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/** Como a conta fixa paga entra nas contas do mês. */
enum class ModoContaPaga { LANCAR_GASTO, JA_LANCADO, SO_MARCAR }

/** Mês corrente em números brutos (para a "conta aberta" do pode gastar). */
data class MesBruto(val ganhosCents: Long, val gastosCents: Long)

/** Médias dos 3 meses fechados anteriores (só os com dados): total por mês e por categoria (sugestões de reserva e de limites). */
data class Medias(val gastoMensalCents: Long, val porCategoria: Map<String, Long>)

/** O que aconteceu nesta sessão e vira fala/comemoração (não persiste). */
data class SessaoTreinador(
    val quitouAgora: String? = null,
    val metaMarco: Pair<String, Int>? = null,
    /** Avisos de envelope já mostrados nesta sessão (continuam na roda de falas mesmo depois de gravados em prefs). */
    val avisos: List<AvisoEnvelope> = emptyList(),
    /** Fala de acompanhamento depois de uma resposta no balão ("Da próxima vez, quer deixar na lista por 24 h?"). */
    val respostaMotivo: Motivo? = null,
    val ofertaEspera: Boolean = false,
)

/**
 * Estado do treinador para o Resumo, o hub e as telas do treinador. Criado uma vez no AppNav (escopo da Activity) e
 * repassado: o Resumo e o hub leem o mesmo [painel]. Toda regra vem do núcleo via [PainelTreinador]; aqui só cola.
 */
class TreinadorViewModel(private val container: AppContainer) : ViewModel() {
    private val treinador: TreinadorRepository = container.treinador
    private val prefs = container.prefs
    private val zona: ZoneId = ZoneId.systemDefault()

    /** null até a 1ª emissão (ou se o painel falhar: o app segue sem o treinador). */
    val painel: StateFlow<Painel?> = container.painel.observe(zona)
        .map<Painel, Painel?> { it }
        .catch { e ->
            if (e is CancellationException) throw e
            Log.w(TAG, "painel indisponível: ${e.javaClass.simpleName}")
            emit(null)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    val config: StateFlow<ConfigCasa> = treinador.observeConfig()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), ConfigCasa())

    val dividas: StateFlow<List<DividaEntity>> = treinador.observeDividas()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    val metas: StateFlow<List<MetaEntity>> = treinador.observeMetas()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    val movimentos: StateFlow<List<MovimentoEntity>> = treinador.observeMovimentos()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    val limites: StateFlow<List<LimiteEntity>> = treinador.observeLimites()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    val contas: StateFlow<List<ContaFixaEntity>> = treinador.observeContas()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    val desejos: StateFlow<List<DesejoEntity>> = treinador.observeDesejos()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    val conquistasDb: StateFlow<List<ConquistaEntity>> = treinador.observeConquistas()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    /** Check-ins das últimas ~6 semanas (a semana do hub e o "congelou ontem"). */
    val checkins: StateFlow<Map<LocalDate, TipoDia>> = treinador.observeCheckins(LocalDate.now(zona).minusDays(42).toEpochDay())
        .map { lista -> lista.associate { LocalDate.ofEpochDay(it.dia) to it.tipo } }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyMap())

    /** Mês do painel (vira junto com ele na virada do mês, mesmo com o app aberto). */
    private val mesAtual: Flow<YearMonth> = painel
        .map { p -> YearMonth.from(p?.hoje ?: LocalDate.now(zona)) }
        .distinctUntilChanged()

    @OptIn(ExperimentalCoroutinesApi::class)
    val mesBruto: StateFlow<MesBruto> = mesAtual.flatMapLatest { mes ->
        val (de, ate) = limitesDoMes(mes, zona)
        container.repository.observeConfirmed(de, ate).map { itens ->
            MesBruto(
                itens.filter { it.type == TransactionType.INCOME }.sumOf { it.amountCents },
                itens.filter { it.type == TransactionType.EXPENSE }.sumOf { it.amountCents },
            )
        }
    }.flowOn(Dispatchers.Default).stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), MesBruto(0, 0))

    /** Médias dos 3 meses fechados, divididas só pelos meses com dados (como o painel). */
    @OptIn(ExperimentalCoroutinesApi::class)
    val medias: StateFlow<Medias> = mesAtual.flatMapLatest { atual ->
        val de = limitesDoMes(atual.minusMonths(3), zona).first
        val ate = limitesDoMes(atual, zona).first
        container.repository.observeConfirmed(de, ate).map { itens ->
            val mesDe = { t: TransactionEntity -> YearMonth.from(Instant.ofEpochMilli(t.occurredAtMillis).atZone(zona)) }
            val m = MediaGastos.calcular(
                itens.filter { it.type == TransactionType.EXPENSE }.map { Triple(mesDe(it), it.category, it.amountCents) },
                itens.map(mesDe).distinct().size,
            )
            Medias(m.mensalCents, m.porCategoria)
        }
    }.flowOn(Dispatchers.Default).stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), Medias(0, emptyMap()))

    /** Dívidas, contas e metas com o mesmo nome e valor (depois de entrar numa casa). Nada é apagado sozinho. */
    val repetidos: StateFlow<List<List<ItemCasa>>> = combine(dividas, contas, metas) { ds, cs, ms ->
        Repetidos.grupos(
            ds.map { ItemCasa("divida", it.id, it.nome, it.saldoInicialCents) } +
                cs.map { ItemCasa("conta", it.id, it.nome, it.valorCents) } +
                ms.map { ItemCasa("meta", it.id, it.nome, it.alvoCents) },
        )
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    private val _conferirRepetidos = MutableStateFlow(prefs.conferirRepetidos)
    val conferirRepetidos: StateFlow<Boolean> = _conferirRepetidos.asStateFlow()

    /** Relê a marca (pode ter mudado ao entrar numa casa com o app aberto). */
    fun atualizarConferirRepetidos() { _conferirRepetidos.value = prefs.conferirRepetidos }

    fun dispensarRepetidos() {
        prefs.conferirRepetidos = false
        _conferirRepetidos.value = false
    }

    private val _sessao = MutableStateFlow(SessaoTreinador())
    val sessao: StateFlow<SessaoTreinador> = _sessao.asStateFlow()

    /** Soma dos desejos de que se desistiu neste mês ("você se poupou de R$ X"). */
    val poupadoNoMes: StateFlow<Long> = desejos.map { lista ->
        val mes = YearMonth.now(zona)
        lista.filter { d ->
            d.estado == EstadoDesejo.DESISTIU && d.decididoEmMillis?.let { YearMonth.from(Instant.ofEpochMilli(it).atZone(zona)) } == mes
        }.sumOf { it.valorCents }
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0L)

    /** Painel + estado da sessão, para as falas do palco. */
    val paraFalas: StateFlow<Pair<Painel, SessaoTreinador>?> = combine(painel, sessao) { p, s -> p?.let { it to s } }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    val pessoa: String get() = prefs.personName

    // ---------------------------------------------------------------- falas

    /** Os avisos de envelope novos saem uma vez: guarda a chave em prefs e mantém a fala nesta sessão. */
    fun registrarAvisos(avisos: List<AvisoEnvelope>, mes: YearMonth) {
        if (avisos.isEmpty()) return
        val prefixo = "$mes|"
        val guardadas = prefs.avisosEnvelope.filter { it.startsWith(prefixo) }.toSet()
        val novas = avisos.map { it.chave }.filter { it !in guardadas }
        if (novas.isNotEmpty()) prefs.avisosEnvelope = guardadas + novas
        _sessao.update { s -> s.copy(avisos = (s.avisos + avisos).distinctBy { it.chave }) }
    }

    /** true se a 1ª abertura do dia ainda não mostrou a fala da manhã; marca como mostrada. */
    fun primeiraVezHoje(hoje: LocalDate): Boolean {
        val dia = hoje.toEpochDay()
        val primeira = prefs.ultimoPodeGastarDia != dia
        if (primeira) prefs.ultimoPodeGastarDia = dia
        return primeira
    }

    // ---------------------------------------------------------------- ações do balão e das telas

    fun marcarMotivo(txId: String, motivo: Motivo, centavos: Long) = lancar {
        treinador.marcarMotivo(txId, motivo)
        val grande = centavos >= prefs.gastoGrandeCents
        _sessao.update { it.copy(respostaMotivo = motivo, ofertaEspera = motivo == Motivo.IMPULSO && grande) }
    }

    fun limparResposta() = _sessao.update { it.copy(respostaMotivo = null, ofertaEspera = false) }

    fun registrarCheckin(semGasto: Boolean?) = lancar {
        treinador.registrarCheckin(LocalDate.now(zona), TipoDia.FEITO, semGasto)
        MascotEventBus.post(MascotEvent.STREAK)
    }

    fun salvarConfig(c: ConfigCasa) = lancar { treinador.salvarConfig(c) }

    fun salvarDivida(d: DividaEntity) = lancar {
        val nova = dividas.value.none { it.id == d.id }
        treinador.salvarDivida(d)
        if (nova) MascotEventBus.post(MascotEvent.ACHIEVEMENT)
    }

    fun apagarDivida(id: String) = lancar { treinador.apagarDivida(id) }

    fun atualizarSaldoDivida(id: String, saldoCents: Long) = lancar { treinador.atualizarSaldoDivida(id, saldoCents) }

    /**
     * Pagamento de dívida. Com [lancarComoGasto], cria também o lançamento na categoria "Dívidas" e guarda o txId no
     * movimento. Devolve (via [onQuitou]) o nome da dívida quando ela foi quitada agora.
     */
    fun registrarPagamento(divida: DividaEntity, valorCents: Long, dia: LocalDate, lancarComoGasto: Boolean, onQuitou: (String) -> Unit = {}) = lancar {
        // hoje = o instante atual (cadastrou às 15h e pagou às 15h05: desconta); dia anterior à base já está no saldo
        val quando = Plano.instantePagamento(dia, System.currentTimeMillis(), divida.saldoBaseEmMillis, zona)
        var txId: String? = null
        if (lancarComoGasto) {
            val tx = TransactionEntity(
                amountCents = valorCents,
                type = TransactionType.EXPENSE,
                description = "Pagamento: ${divida.nome}",
                category = CATEGORIA_DIVIDAS,
                person = prefs.personName,
                bankName = null,
                source = TxSource.MANUAL,
                status = TxStatus.CONFIRMED,
                occurredAtMillis = quando,
            )
            container.repository.addManual(tx)
            txId = tx.id
        }
        val quitou = treinador.registrarPagamento(divida.id, valorCents, quando, prefs.personName, txId)
        if (quitou) {
            _sessao.update { it.copy(quitouAgora = divida.nome) }
            MascotEventBus.post(MascotEvent.DEBT_CLEARED)
            onQuitou(divida.nome)
        } else {
            MascotEventBus.post(MascotEvent.DEBT_PAID)
        }
    }

    /** "Desfazer" de um pagamento/depósito: apaga o movimento (recalcula quitada/concluída) e o lançamento vinculado. */
    fun desfazerMovimento(id: String) = lancar {
        val m = treinador.apagarMovimento(id) ?: return@lancar
        m.txId?.let { container.repository.delete(it) }
    }

    fun salvarMeta(m: MetaEntity) = lancar { treinador.salvarMeta(m) }
    fun apagarMeta(id: String) = lancar { treinador.apagarMeta(id) }

    /** [valorCents] negativo = retirada. */
    fun depositar(meta: MetaEntity, valorCents: Long) = lancar {
        val marco = treinador.depositar(meta.id, valorCents, System.currentTimeMillis(), prefs.personName)
        if (marco != null) {
            _sessao.update { it.copy(metaMarco = meta.nome to marco) }
            MascotEventBus.post(MascotEvent.GOAL_STEP)
        } else if (valorCents > 0) {
            MascotEventBus.post(MascotEvent.GOAL_STEP)
        }
    }

    fun definirLimite(categoria: String, limiteCents: Long) = lancar { treinador.definirLimite(categoria, limiteCents) }

    fun salvarConta(c: ContaFixaEntity) = lancar { treinador.salvarConta(c) }
    fun apagarConta(id: String) = lancar { treinador.apagarConta(id) }
    /**
     * Marca/desmarca a conta fixa como paga. [modo] diz se o pagamento vira um lançamento (vinculado à conta), se já
     * estava lançado, ou se só marca (aí o painel conta o valor como pago, sem inflar o "pode gastar"). [mesEscolhido]
     * nulo = o do vencimento mais próximo ainda não pago.
     */
    fun marcarContaPaga(
        id: String,
        paga: Boolean = true,
        modo: ModoContaPaga = ModoContaPaga.SO_MARCAR,
        mesEscolhido: YearMonth? = null,
        apagarGasto: Boolean = false,
    ) = lancar {
        val c = treinador.conta(id) ?: return@lancar
        if (!paga) {
            val pago = ContaPaga.mesDe(c.pagaMes)?.let { YearMonth.parse(it) } ?: return@lancar
            treinador.marcarContaPaga(id, pago, false)
            if (apagarGasto) ContaPaga.txIdDe(c.pagaMes)?.let { container.repository.delete(it) }
            return@lancar
        }
        val mes = mesEscolhido ?: ContaPaga.mesParaPagar(LocalDate.now(zona), c.diaVencimento, c.pagaMes).mes
        when (modo) {
            ModoContaPaga.LANCAR_GASTO -> {
                val txId = ContaPaga.lancamentoId(c.id, mes)
                // ativo: fica como está (pode ter sido editado); apagado ou inexistente: grava de novo
                if (container.repository.getById(txId) == null) {
                    container.repository.addManual(
                        TransactionEntity(
                            id = txId,
                            dedupKey = ContaPaga.lancamentoChave(c.id, mes),
                            amountCents = c.valorCents,
                            type = TransactionType.EXPENSE,
                            description = c.nome,
                            category = c.categoria,
                            person = prefs.personName,
                            bankName = null,
                            source = TxSource.MANUAL,
                            status = TxStatus.CONFIRMED,
                            occurredAtMillis = System.currentTimeMillis(),
                        ),
                    )
                }
                treinador.marcarContaPaga(id, mes, true, txId = txId)
            }
            ModoContaPaga.JA_LANCADO -> treinador.marcarContaPaga(id, mes, true, jaLancado = true)
            ModoContaPaga.SO_MARCAR -> treinador.marcarContaPaga(id, mes, true)
        }
    }

    /** "Quero comprar": entra na lista e o lembrete vem em 24 h. */
    fun novoDesejo(context: Context, nome: String, valorCents: Long) {
        val agora = System.currentTimeMillis()
        val d = DesejoEntity(
            id = UUID.randomUUID().toString(),
            nome = nome.trim(),
            valorCents = valorCents,
            criadoEmMillis = agora,
            lembrarEmMillis = agora + ESPERA_MS,
            estado = EstadoDesejo.ESPERANDO,
            decididoEmMillis = null,
            pessoa = prefs.personName,
            updatedAtMillis = agora,
            deleted = false,
            syncPending = true,
        )
        val app = context.applicationContext
        lancar {
            treinador.salvarDesejo(d)
            try { TreinadorAgenda.lembrarDesejo(app, d.id, d.lembrarEmMillis) } catch (e: Exception) {
                Log.w(TAG, "lembrete do desejo não agendado: ${e.javaClass.simpleName}")
            }
        }
    }

    fun decidirDesejo(id: String, estado: EstadoDesejo) = lancar { treinador.decidirDesejo(id, estado) }

    /** "Esperar mais": adia o lembrete por mais 24 h. */
    fun esperarMais(context: Context, id: String) {
        val app = context.applicationContext
        lancar {
            val d = desejos.value.firstOrNull { it.id == id } ?: return@lancar
            val novo = System.currentTimeMillis() + ESPERA_MS
            treinador.salvarDesejo(d.copy(lembrarEmMillis = novo))
            try { TreinadorAgenda.lembrarDesejo(app, id, novo) } catch (e: Exception) {
                Log.w(TAG, "lembrete do desejo não agendado: ${e.javaClass.simpleName}")
            }
        }
    }

    fun marcarConquistasVistas() = lancar { treinador.marcarConquistasVistas() }

    /** Depois de ler um print: comemora e desbloqueia a medalha. */
    fun printLido(salvos: Int) {
        if (salvos <= 0) return
        MascotEventBus.post(MascotEvent.PRINT_READ)
        lancar { treinador.desbloquear(setOf("PRIMEIRO_PRINT")) }
    }

    private fun lancar(bloco: suspend () -> Unit) {
        viewModelScope.launch {
            try {
                bloco()
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w(TAG, "ação do treinador falhou: ${e.javaClass.simpleName}")
            }
        }
    }

    companion object {
        private const val TAG = "Treinador"
        const val CATEGORIA_DIVIDAS = "Dívidas"
        const val ESPERA_MS = 24L * 60 * 60 * 1000
    }
}
