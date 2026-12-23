package br.casal.gastos.data.treinador

import android.util.Log
import br.casal.gastos.core.treinador.ContaPaga
import br.casal.gastos.core.treinador.ContaRecorrente
import br.casal.gastos.core.treinador.Estrategia
import br.casal.gastos.core.treinador.GastoRecorrente
import br.casal.gastos.core.treinador.MetasCalc
import br.casal.gastos.core.treinador.Motivo
import br.casal.gastos.core.treinador.Plano
import br.casal.gastos.core.treinador.Recorrencia
import br.casal.gastos.core.treinador.TipoDia
import br.casal.gastos.data.AppDatabase
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.sync.Mescla
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.distinctUntilChanged
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import java.time.LocalDate
import java.time.YearMonth
import java.util.UUID

/** Renda, estratégia e extra das dívidas: sincronizados entre os dois celulares (tabela config_casa). */
data class ConfigCasa(
    val rendaMensalCents: Long = 0,
    val estrategia: Estrategia = Estrategia.BOLA_DE_NEVE,
    val extraDividasCents: Long = 0,
)

/**
 * Dados do treinador. As tabelas sincronizadas seguem o padrão dos lançamentos: toda escrita local carimba
 * updatedAtMillis (Mescla.proximoCarimbo), marca syncPending e chama [onChanged]; apagar = lápide.
 * Check-ins, motivos e conquistas ficam só no aparelho (não chamam [onChanged]).
 */
class TreinadorRepository(db: AppDatabase, private val prefs: UserPrefs) {

    /** Ligado pelo AppContainer em sync.requestFlush(). */
    var onChanged: (() -> Unit)? = null

    private val dividaDao = db.dividaDao()
    private val metaDao = db.metaDao()
    private val movimentoDao = db.movimentoDao()
    private val limiteDao = db.limiteDao()
    private val contaDao = db.contaFixaDao()
    private val desejoDao = db.desejoDao()
    private val configDao = db.configDao()
    private val checkinDao = db.checkinDao()
    private val motivoDao = db.txMotivoDao()
    private val conquistaDao = db.conquistaDao()

    /** Serializa ler-comparar-gravar (locais e remotas). */
    private val escrita = Mutex()

    // ---------------------------------------------------------------- leitura

    fun observeDividas(): Flow<List<DividaEntity>> = dividaDao.observeAtivos()
    fun observeMetas(): Flow<List<MetaEntity>> = metaDao.observeAtivos()
    fun observeMovimentos(): Flow<List<MovimentoEntity>> = movimentoDao.observeAtivos()
    fun observeLimites(): Flow<List<LimiteEntity>> = limiteDao.observeAtivos()
    fun observeContas(): Flow<List<ContaFixaEntity>> = contaDao.observeAtivos()
    fun observeDesejos(): Flow<List<DesejoEntity>> = desejoDao.observeAtivos()

    fun observeConfig(): Flow<ConfigCasa> = configDao.observeAtivos().map { paraConfig(it) }.distinctUntilChanged()

    fun observeCheckins(desdeEpochDay: Long): Flow<List<CheckinEntity>> = checkinDao.observeDesde(desdeEpochDay)
    fun observeMotivos(): Flow<List<TxMotivoEntity>> = motivoDao.observeTodos()
    fun observeConquistas(): Flow<List<ConquistaEntity>> = conquistaDao.observeTodas()

    // ---------------------------------------------------------------- dívidas

    suspend fun salvarDivida(d: DividaEntity) {
        escrita.withLock {
            val anterior = dividaDao.getById(d.id)
            dividaDao.upsert(d.copy(deleted = false, updatedAtMillis = carimbo(anterior), syncPending = true))
        }
        notificar()
    }

    suspend fun apagarDivida(id: String) {
        val alterou = escrita.withLock {
            val atual = dividaDao.getById(id)
            if (atual == null || atual.deleted) false
            else {
                dividaDao.upsert(atual.copy(deleted = true, updatedAtMillis = carimbo(atual), syncPending = true))
                true
            }
        }
        if (alterou) notificar()
    }

    /** "Atualizar saldo": saldoBase = saldo, saldoBaseEmMillis = agora (pagamentos anteriores deixam de contar). */
    suspend fun atualizarSaldoDivida(id: String, saldoCents: Long) {
        val alterou = escrita.withLock {
            val atual = dividaDao.getById(id)
            if (atual == null || atual.deleted) return@withLock false
            val agora = System.currentTimeMillis()
            val quitada = when {
                saldoCents <= 0 -> atual.quitadaEmMillis ?: agora
                else -> null
            }
            dividaDao.upsert(
                atual.copy(
                    saldoBaseCents = maxOf(0L, saldoCents),
                    saldoBaseEmMillis = agora,
                    quitadaEmMillis = quitada,
                    updatedAtMillis = carimbo(atual),
                    syncPending = true,
                )
            )
            true
        }
        if (alterou) notificar()
    }

    /** Cria o movimento; quitou (saldo atual <= 0) => grava quitadaEmMillis. Devolve true se quitou agora. */
    suspend fun registrarPagamento(
        dividaId: String,
        valorCents: Long,
        quandoMillis: Long,
        pessoa: String,
        txId: String? = null,
    ): Boolean {
        val quitou = escrita.withLock {
            val divida = dividaDao.getById(dividaId)
            if (divida == null || divida.deleted) return@withLock false
            movimentoDao.upsert(
                MovimentoEntity(
                    alvoTipo = AlvoTipo.DIVIDA,
                    alvoId = dividaId,
                    valorCents = valorCents,
                    quandoMillis = quandoMillis,
                    pessoa = pessoa,
                    txId = txId,
                    updatedAtMillis = System.currentTimeMillis(),
                    syncPending = true,
                )
            )
            val pagamentos = movimentoDao.getAtivosDoAlvo(dividaId).map { it.quandoMillis to it.valorCents }
            val saldo = Plano.saldoAtual(divida.saldoBaseCents, divida.saldoBaseEmMillis, pagamentos)
            if (saldo <= 0 && divida.quitadaEmMillis == null) {
                dividaDao.upsert(
                    divida.copy(quitadaEmMillis = System.currentTimeMillis(), updatedAtMillis = carimbo(divida), syncPending = true)
                )
                true
            } else {
                false
            }
        }
        notificar()
        return quitou
    }

    // ---------------------------------------------------------------- metas

    suspend fun salvarMeta(m: MetaEntity) {
        escrita.withLock {
            val anterior = metaDao.getById(m.id)
            metaDao.upsert(m.copy(deleted = false, updatedAtMillis = carimbo(anterior), syncPending = true))
        }
        notificar()
    }

    suspend fun apagarMeta(id: String) {
        val alterou = escrita.withLock {
            val atual = metaDao.getById(id)
            if (atual == null || atual.deleted) false
            else {
                metaDao.upsert(atual.copy(deleted = true, updatedAtMillis = carimbo(atual), syncPending = true))
                true
            }
        }
        if (alterou) notificar()
    }

    /** valorCents negativo = retirada. Devolve o marco cruzado (25, 50, 75, 100) ou null. */
    suspend fun depositar(metaId: String, valorCents: Long, quandoMillis: Long, pessoa: String): Int? {
        if (valorCents == 0L) return null
        val marco = escrita.withLock {
            val meta = metaDao.getById(metaId)
            if (meta == null || meta.deleted) return@withLock null
            val antes = movimentoDao.getAtivosDoAlvo(metaId).sumOf { it.valorCents }
            // retirada nunca passa do que está guardado
            val valor = if (valorCents < 0) -MetasCalc.retiradaPermitida(antes, -valorCents) else valorCents
            if (valor == 0L) return@withLock null
            movimentoDao.upsert(
                MovimentoEntity(
                    alvoTipo = AlvoTipo.META,
                    alvoId = metaId,
                    valorCents = valor,
                    quandoMillis = quandoMillis,
                    pessoa = pessoa,
                    updatedAtMillis = System.currentTimeMillis(),
                    syncPending = true,
                )
            )
            val depois = antes + valor
            if (meta.alvoCents > 0 && depois >= meta.alvoCents && meta.concluidaEmMillis == null) {
                metaDao.upsert(
                    meta.copy(concluidaEmMillis = System.currentTimeMillis(), updatedAtMillis = carimbo(meta), syncPending = true)
                )
            }
            MetasCalc.marcoCruzado(antes, depois, meta.alvoCents)
        }
        notificar()
        return marco
    }

    /**
     * Desfaz um depósito/pagamento (lápide do movimento) e recalcula a dívida (quitadaEmMillis) ou a meta
     * (concluidaEmMillis). Devolve o movimento desfeito (o chamador apaga o lançamento vinculado, se houver).
     */
    suspend fun apagarMovimento(id: String): MovimentoEntity? {
        val desfeito = escrita.withLock {
            val atual = movimentoDao.getById(id)
            if (atual == null || atual.deleted) return@withLock null
            movimentoDao.upsert(atual.copy(deleted = true, updatedAtMillis = carimbo(atual), syncPending = true))
            val agora = System.currentTimeMillis()
            when (atual.alvoTipo) {
                AlvoTipo.DIVIDA -> dividaDao.getById(atual.alvoId)?.takeUnless { it.deleted }?.let { d ->
                    val pagamentos = movimentoDao.getAtivosDoAlvo(d.id).map { it.quandoMillis to it.valorCents }
                    val saldo = Plano.saldoAtual(d.saldoBaseCents, d.saldoBaseEmMillis, pagamentos)
                    val quitada = Plano.quitadaEm(d.quitadaEmMillis, saldo, agora)
                    if (quitada != d.quitadaEmMillis) {
                        dividaDao.upsert(d.copy(quitadaEmMillis = quitada, updatedAtMillis = carimbo(d), syncPending = true))
                    }
                }
                AlvoTipo.META -> metaDao.getById(atual.alvoId)?.takeUnless { it.deleted }?.let { m ->
                    val guardado = movimentoDao.getAtivosDoAlvo(m.id).sumOf { it.valorCents }
                    val concluida = MetasCalc.concluidaEm(m.concluidaEmMillis, guardado, m.alvoCents, agora)
                    if (concluida != m.concluidaEmMillis) {
                        metaDao.upsert(m.copy(concluidaEmMillis = concluida, updatedAtMillis = carimbo(m), syncPending = true))
                    }
                }
            }
            atual
        }
        if (desfeito != null) notificar()
        return desfeito
    }

    // ---------------------------------------------------------------- limites, contas, desejos, config

    /** 0 (ou menos) = remove (lápide). */
    suspend fun definirLimite(categoria: String, limiteCents: Long) {
        val id = LimiteEntity.idDe(categoria)
        val alterou = escrita.withLock {
            val anterior = limiteDao.getById(id)
            if (limiteCents <= 0) {
                if (anterior == null || anterior.deleted) return@withLock false
                limiteDao.upsert(anterior.copy(deleted = true, updatedAtMillis = carimbo(anterior), syncPending = true))
            } else {
                if (anterior != null && !anterior.deleted && anterior.limiteCents == limiteCents) return@withLock false
                limiteDao.upsert(
                    LimiteEntity(id, categoria, limiteCents, updatedAtMillis = carimbo(anterior), deleted = false, syncPending = true)
                )
            }
            true
        }
        if (alterou) notificar()
    }

    suspend fun salvarConta(c: ContaFixaEntity) {
        escrita.withLock {
            val anterior = contaDao.getById(c.id)
            contaDao.upsert(c.copy(deleted = false, updatedAtMillis = carimbo(anterior), syncPending = true))
        }
        notificar()
    }

    suspend fun apagarConta(id: String) {
        val alterou = escrita.withLock {
            val atual = contaDao.getById(id)
            if (atual == null || atual.deleted) false
            else {
                contaDao.upsert(atual.copy(deleted = true, updatedAtMillis = carimbo(atual), syncPending = true))
                true
            }
        }
        if (alterou) notificar()
    }

    suspend fun conta(id: String): ContaFixaEntity? = contaDao.getById(id)?.takeUnless { it.deleted }

    /**
     * Marca/desmarca a conta como paga em [mes]. [txId]: lançamento criado junto; [jaLancado]: o usuário disse que o
     * pagamento já está nos lançamentos. Sem nenhum dos dois, o painel conta o valor como pago no mês (ver ContaPaga).
     */
    suspend fun marcarContaPaga(id: String, mes: YearMonth, paga: Boolean, txId: String? = null, jaLancado: Boolean = false) {
        val alterou = escrita.withLock {
            val atual = contaDao.getById(id)
            if (atual == null || atual.deleted) return@withLock false
            val novo = if (paga) ContaPaga.marca(mes, txId, jaLancado)
            else if (ContaPaga.pagaEm(atual.pagaMes, mes)) null else atual.pagaMes
            if (novo == atual.pagaMes) return@withLock false
            contaDao.upsert(atual.copy(pagaMes = novo, updatedAtMillis = carimbo(atual), syncPending = true))
            true
        }
        if (alterou) notificar()
    }

    /** Conta fixa de um gasto (vinculada a ele ou de mesmo nome), inclusive pausada. */
    suspend fun contaDoGasto(txId: String, descricao: String, valorCents: Long): ContaFixaEntity? =
        Recorrencia.contaDo(txId, descricao, valorCents, contaDao.getAtivos()) { it.recorrente() }

    /**
     * "Repete todo mês" marcado no lançamento: cria, reativa ou atualiza a conta fixa. [contaId] = conta que o
     * formulário já mostrava; [antes] = o gasto antes desta edição (null = gasto novo).
     */
    suspend fun marcarRecorrente(contaId: String?, antes: GastoRecorrente?, gasto: GastoRecorrente, dia: Int, mesAtual: YearMonth) {
        val alterou = escrita.withLock {
            val atual = contaId?.let { contaDao.getById(it) }?.takeUnless { it.deleted }
                ?: Recorrencia.contaDo(gasto.txId, gasto.descricao, gasto.valorCents, contaDao.getAtivos()) { it.recorrente() }
            val nova = Recorrencia.aoMarcar(atual?.recorrente(), UUID.randomUUID().toString(), antes, gasto, dia, mesAtual)
            if (nova == atual?.recorrente()) return@withLock false
            contaDao.upsert(
                ContaFixaEntity(
                    id = nova.id, nome = nova.nome, valorCents = nova.valorCents, diaVencimento = nova.diaVencimento,
                    categoria = nova.categoria, ativa = nova.ativa, pagaMes = nova.pagaMes,
                    updatedAtMillis = carimbo(atual), deleted = false, syncPending = true,
                )
            )
            true
        }
        if (alterou) notificar()
    }

    /** "Repete todo mês" desmarcado: a conta fica pausada; os lançamentos já feitos não mudam. */
    suspend fun pausarConta(id: String) {
        val alterou = escrita.withLock {
            val atual = contaDao.getById(id)
            if (atual == null || atual.deleted || !atual.ativa) return@withLock false
            contaDao.upsert(atual.copy(ativa = false, updatedAtMillis = carimbo(atual), syncPending = true))
            true
        }
        if (alterou) notificar()
    }

    private fun ContaFixaEntity.recorrente() = ContaRecorrente(id, nome, valorCents, diaVencimento, categoria, ativa, pagaMes)

    suspend fun salvarDesejo(d: DesejoEntity) {
        escrita.withLock {
            val anterior = desejoDao.getById(d.id)
            desejoDao.upsert(d.copy(deleted = false, updatedAtMillis = carimbo(anterior), syncPending = true))
        }
        notificar()
    }

    /** COMPROU/DESISTIU gravam a decisão; ESPERANDO ("esperar mais") empurra o lembrete 24 h para frente. */
    suspend fun decidirDesejo(id: String, estado: EstadoDesejo) {
        val alterou = escrita.withLock {
            val atual = desejoDao.getById(id)
            if (atual == null || atual.deleted) return@withLock false
            val agora = System.currentTimeMillis()
            val novo = if (estado == EstadoDesejo.ESPERANDO) {
                atual.copy(estado = estado, decididoEmMillis = null, lembrarEmMillis = agora + DIA_MS)
            } else {
                atual.copy(estado = estado, decididoEmMillis = agora)
            }
            desejoDao.upsert(novo.copy(updatedAtMillis = carimbo(atual), syncPending = true))
            true
        }
        if (alterou) notificar()
    }

    suspend fun salvarConfig(c: ConfigCasa) {
        val alterou = escrita.withLock {
            val valores = mapOf(
                ConfigEntity.RENDA to c.rendaMensalCents.toString(),
                ConfigEntity.ESTRATEGIA to c.estrategia.name,
                ConfigEntity.EXTRA to c.extraDividasCents.toString(),
            )
            var mudou = false
            for ((chave, valor) in valores) {
                val anterior = configDao.getById(chave)
                if (anterior != null && !anterior.deleted && anterior.valor == valor) continue
                configDao.upsert(ConfigEntity(chave, valor, updatedAtMillis = carimbo(anterior), deleted = false, syncPending = true))
                mudou = true
            }
            mudou
        }
        if (alterou) notificar()
    }

    // ---------------------------------------------------------------- só no aparelho

    /** CONGELADO nunca sobrescreve um dia já registrado. */
    suspend fun registrarCheckin(dia: LocalDate, tipo: TipoDia, semGasto: Boolean? = null) {
        escrita.withLock {
            val anterior = checkinDao.get(dia.toEpochDay())
            if (tipo == TipoDia.CONGELADO && anterior != null) return@withLock
            if (anterior != null && anterior.tipo == tipo && (semGasto == null || anterior.semGasto == semGasto)) return@withLock
            checkinDao.upsert(CheckinEntity(dia.toEpochDay(), tipo, semGasto ?: anterior?.semGasto, System.currentTimeMillis()))
        }
    }

    suspend fun marcarMotivo(txId: String, motivo: Motivo) {
        motivoDao.upsert(TxMotivoEntity(txId, motivo, System.currentTimeMillis()))
    }

    /** Grava as conquistas que ainda não existem; devolve só as novas. */
    suspend fun desbloquear(codigos: Set<String>): List<String> {
        if (codigos.isEmpty()) return emptyList()
        return escrita.withLock {
            val existentes = conquistaDao.codigos().toSet()
            val novas = codigos.filter { it !in existentes }.sorted()
            val agora = System.currentTimeMillis()
            novas.forEach { conquistaDao.upsert(ConquistaEntity(it, agora, vista = false)) }
            novas
        }
    }

    suspend fun marcarConquistasVistas() = conquistaDao.marcarTodasVistas()

    // ---------------------------------------------------------------- usados pelo TreinadorSync (sem onChanged)

    /** Linhas com mudança local ainda não confirmada pela nuvem (inclui lápides). */
    suspend fun getPendingSync(): List<Sincronizavel> =
        dividaDao.getPendingSync() + metaDao.getPendingSync() + movimentoDao.getPendingSync() +
            limiteDao.getPendingSync() + contaDao.getPendingSync() + desejoDao.getPendingSync() + configDao.getPendingSync()

    suspend fun markSynced(e: Sincronizavel) {
        when (e) {
            is DividaEntity -> dividaDao.markSynced(e.id, e.updatedAtMillis)
            is MetaEntity -> metaDao.markSynced(e.id, e.updatedAtMillis)
            is MovimentoEntity -> movimentoDao.markSynced(e.id, e.updatedAtMillis)
            is LimiteEntity -> limiteDao.markSynced(e.id, e.updatedAtMillis)
            is ContaFixaEntity -> contaDao.markSynced(e.id, e.updatedAtMillis)
            is DesejoEntity -> desejoDao.markSynced(e.id, e.updatedAtMillis)
            is ConfigEntity -> configDao.markSynced(e.id, e.updatedAtMillis)
        }
    }

    /** Ao criar/entrar numa casa: sobe tudo uma vez. */
    suspend fun markAllPending() {
        escrita.withLock {
            dividaDao.markAllPending()
            metaDao.markAllPending()
            movimentoDao.markAllPending()
            limiteDao.markAllPending()
            contaDao.markAllPending()
            desejoDao.markAllPending()
            configDao.markAllPending()
        }
        notificar()
    }

    /**
     * "Começar do zero na casa": nada do que já existe sobe, e nada é apagado. Config e limites têm o mesmo id nos dois
     * celulares, então perdem o carimbo para os valores da casa valerem.
     */
    suspend fun marcarTudoEnviado() {
        escrita.withLock {
            getPendingSync().forEach { markSynced(it) }
            configDao.getAtivos().forEach { configDao.upsert(it.copy(updatedAtMillis = 0L, syncPending = false)) }
            limiteDao.observeAtivos().first().forEach {
                limiteDao.upsert(it.copy(updatedAtMillis = 0L, syncPending = false))
            }
        }
    }

    /** Há algo cadastrado que poderia ir para a casa? */
    suspend fun temDados(): Boolean =
        dividaDao.observeAtivos().first().isNotEmpty() || metaDao.observeAtivos().first().isNotEmpty() ||
            limiteDao.observeAtivos().first().isNotEmpty() || contaDao.getAtivos().isNotEmpty() ||
            desejoDao.observeAtivos().first().isNotEmpty() || configDao.getAtivos().isNotEmpty()

    /** Aplica um documento remoto se for mais novo que a cópia local (vence o updatedAtMillis, não a ordem de chegada). */
    suspend fun aplicarRemoto(remoto: Sincronizavel) {
        escrita.withLock {
            val local: Sincronizavel? = when (remoto) {
                is DividaEntity -> dividaDao.getById(remoto.id)
                is MetaEntity -> metaDao.getById(remoto.id)
                is MovimentoEntity -> movimentoDao.getById(remoto.id)
                is LimiteEntity -> limiteDao.getById(remoto.id)
                is ContaFixaEntity -> contaDao.getById(remoto.id)
                is DesejoEntity -> desejoDao.getById(remoto.id)
                is ConfigEntity -> configDao.getById(remoto.id)
                else -> return@withLock
            }
            val foto = local?.let { Mescla.Local(it.updatedAtMillis, aguardandoRevisao = false) }
            if (!Mescla.aplicarRemoto(foto, remoto.updatedAtMillis)) return@withLock
            when (remoto) {
                is DividaEntity -> dividaDao.upsert(remoto.copy(syncPending = false))
                is MetaEntity -> metaDao.upsert(remoto.copy(syncPending = false))
                is MovimentoEntity -> movimentoDao.upsert(remoto.copy(syncPending = false))
                is LimiteEntity -> limiteDao.upsert(remoto.copy(syncPending = false))
                is ContaFixaEntity -> contaDao.upsert(remoto.copy(syncPending = false))
                is DesejoEntity -> desejoDao.upsert(remoto.copy(syncPending = false))
                is ConfigEntity -> configDao.upsert(remoto.copy(syncPending = false))
            }
        }
    }

    // ---------------------------------------------------------------- utilidades

    private fun carimbo(anterior: Sincronizavel?): Long =
        Mescla.proximoCarimbo(System.currentTimeMillis(), anterior?.updatedAtMillis ?: 0L)

    private fun paraConfig(linhas: List<ConfigEntity>): ConfigCasa {
        val m = linhas.associate { it.id to it.valor }
        return ConfigCasa(
            rendaMensalCents = m[ConfigEntity.RENDA]?.toLongOrNull() ?: 0L,
            estrategia = Estrategia.entries.firstOrNull { it.name == m[ConfigEntity.ESTRATEGIA] } ?: Estrategia.BOLA_DE_NEVE,
            extraDividasCents = m[ConfigEntity.EXTRA]?.toLongOrNull() ?: 0L,
        )
    }

    private fun notificar() {
        try {
            onChanged?.invoke()
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "falha ao acionar o envio: ${e.javaClass.simpleName}")
        }
    }

    private companion object {
        const val TAG = "GastosTreinador"
        const val DIA_MS = 24L * 60 * 60 * 1000
    }
}
