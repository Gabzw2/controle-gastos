package br.casal.gastos.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import android.app.Activity
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.Saver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.notifications.NotificationAccess
import kotlin.math.min
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.nestedscroll.NestedScrollConnection
import androidx.compose.ui.input.nestedscroll.NestedScrollSource
import androidx.compose.ui.input.nestedscroll.nestedScroll
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.cenario.CarregarFundo
import br.casal.gastos.cenario.CenaDoFundo
import br.casal.gastos.cenario.FaixaEmenda
import br.casal.gastos.cenario.FundoDoMundo
import br.casal.gastos.mascot.FalaTx
import br.casal.gastos.core.treinador.ContaPaga
import br.casal.gastos.core.treinador.Motivo
import br.casal.gastos.core.treinador.falas.AcoesFala
import br.casal.gastos.data.treinador.EstadoDesejo
import br.casal.gastos.mascot.Fala
import br.casal.gastos.mascot.FalaAcao
import br.casal.gastos.ui.treinador.CartaoTreinador
import br.casal.gastos.ui.treinador.FalasDoPainel
import br.casal.gastos.ui.treinador.PilulaPodeGastar
import br.casal.gastos.ui.treinador.TreinadorViewModel
import androidx.compose.runtime.LaunchedEffect
import br.casal.gastos.mascot.MascotMonth
import br.casal.gastos.mascot.rememberReducedMotion
import br.casal.gastos.ui.PtBR
import br.casal.gastos.ui.capitalizePt
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.preparo.CartaoPreparo
import br.casal.gastos.ui.preparo.DialogoAcessoBanco
import br.casal.gastos.ui.preparo.rememberPedirAvisos
import br.casal.gastos.ui.rememberContainer
import br.casal.gastos.ui.treinador.DialogoForm
import br.casal.gastos.treinador.Notificacoes
import br.casal.gastos.core.PassoPreparo
import br.casal.gastos.core.Preparo
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.OutlinedTextField
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.text.input.KeyboardCapitalization
import kotlinx.coroutines.launch
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import java.time.Instant
import java.time.YearMonth
import java.time.ZoneId
import java.time.format.TextStyle

/** Fila "A revisar" (dúvida / maquininha desconhecida), lida do mesmo repositório da tela A revisar. */
class SummaryExtrasViewModel(repository: TransactionRepository) : ViewModel() {
    /** null até a 1ª leitura do banco (as falas do mascote só começam com dados reais). */
    val pending: StateFlow<List<TransactionEntity>?> = repository.observePending()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)
}

private fun resumoDe(items: List<TransactionEntity>): ResumoUi {
    val ganhos = items.filter { it.type == TransactionType.INCOME }.sumOf { it.amountCents }
    val despesas = items.filter { it.type == TransactionType.EXPENSE }
    val gastos = despesas.sumOf { it.amountCents }
    val cats = despesas.groupBy { it.category }
        .map { (k, v) -> k to v.sumOf(TransactionEntity::amountCents) }
        .sortedByDescending { it.second }
    val pessoas = despesas.groupBy { it.person }
        .map { (k, v) -> PessoaFatia(k, v.sumOf(TransactionEntity::amountCents)) }
        .sortedByDescending { it.centavos }
    return ResumoUi(ganhos, gastos, ganhos - gastos, cats, pessoas)
}

private val MESES_CURTOS = arrayOf("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")

private fun dataCurta(millis: Long, zona: ZoneId): String {
    val d = Instant.ofEpochMilli(millis).atZone(zona).toLocalDate()
    return "${d.dayOfMonth} ${MESES_CURTOS[d.monthValue - 1]}"
}

private fun TransactionEntity.paraFala() = FalaTx(
    id = id, centavos = amountCents, receita = type == TransactionType.INCOME,
    descricao = description, categoria = category, quando = occurredAtMillis, banco = bankName,
)

/** Recolhe o palco enquanto a lista rola (nunca some): consome a rolagem para cima primeiro, devolve ao descer até o topo. */
private class ColapsoPalco(private val maxPx: () -> Float, inicial: Float = 0f, private val fundo: CenaDoFundo? = null) : NestedScrollConnection {
    var offset by mutableFloatStateOf(inicial)

    companion object {
        /** Guarda o quanto o palco estava recolhido (rotação / volta de outra aba). */
        fun saver(fundo: CenaDoFundo, maxPx: () -> Float) =
            Saver<ColapsoPalco, Float>(save = { it.offset }, restore = { ColapsoPalco(maxPx, it, fundo) })
    }

    override fun onPreScroll(available: Offset, source: NestedScrollSource): Offset {
        val max = maxPx()
        if (available.y < 0f && offset < max) {
            val novo = (offset - available.y).coerceAtMost(max)
            val usado = novo - offset
            offset = novo
            return Offset(0f, -usado)
        }
        return Offset.Zero
    }

    override fun onPostScroll(consumed: Offset, available: Offset, source: NestedScrollSource): Offset {
        if (fundo != null && consumed.y != 0f) fundo.rolado = (fundo.rolado - consumed.y).coerceAtLeast(0f)
        if (available.y > 0f && offset > 0f) {
            val novo = (offset - available.y).coerceAtLeast(0f)
            val usado = offset - novo
            offset = novo
            return Offset(0f, usado)
        }
        return Offset.Zero
    }
}

@Composable
fun SummaryScreen(
    onOpenMascot: () -> Unit = {},
    onOpenReview: () -> Unit = {},
    onOpenTransaction: (String) -> Unit = {},
    onOpenTransactions: () -> Unit = {},
    onAdd: () -> Unit = {},
    onOpenRotina: () -> Unit = {},
    /** Estado da lista (vem de fora para o FAB recolher quando a lista rola). */
    estado: LazyListState = rememberLazyListState(),
    /** Treinador (escopo da Activity, o mesmo do hub); null = Resumo sem treinador. */
    treinador: TreinadorViewModel? = null,
    /** Abre uma rota do treinador ("treinador", "dividas", "metas"...). */
    onAbrirRota: (String) -> Unit = {},
    /** Abre o check-in diário. */
    onCheckin: () -> Unit = {},
    /** Abre os Ajustes (conectar os dois celulares). */
    onOpenSettings: () -> Unit = {},
) {
    val vm = containerViewModel { MonthViewModel(it.repository) }
    val extras = containerViewModel { SummaryExtrasViewModel(it.repository) }
    val month by vm.month.collectAsStateWithLifecycle()
    val carregadoMes by vm.carregado.collectAsStateWithLifecycle()
    val pendentesOuNull by extras.pending.collectAsStateWithLifecycle()

    // durante a troca de mês mantém a lista anterior na tela (sem piscar o estado vazio); as falas esperam o mês certo
    val items = carregadoMes?.itens ?: emptyList()
    val pendentes = pendentesOuNull ?: emptyList()
    val dadosProntos = carregadoMes?.mes == month && pendentesOuNull != null
    val pendingCount = pendentes.size

    val ui = remember(items) { resumoDe(items) }
    val zona = remember { ZoneId.systemDefault() }
    val recentes = remember(items) { items.take(30).map { it.paraFala() } }
    val fila = remember(pendentes) { pendentes.take(10).map { it.paraFala() } }
    val mes = MascotMonth(
        ui.ganhos, ui.gastos, ui.categorias.firstOrNull()?.first, ui.categorias.firstOrNull()?.second ?: 0L, pendingCount,
    )

    val context = LocalContext.current

    // ---- treinador (só no mês corrente) ----
    val paraFalas = treinador?.paraFalas?.collectAsStateWithLifecycle()?.value
    val checkins = treinador?.checkins?.collectAsStateWithLifecycle()?.value ?: emptyMap()
    val poupado = treinador?.poupadoNoMes?.collectAsStateWithLifecycle()?.value ?: 0L
    val painel = paraFalas?.first
    val mesCorrente = month == YearMonth.now(zona)
    val painelDoMes = if (mesCorrente) painel else null
    val semente = rememberSaveable { kotlin.random.Random.nextInt(1000) }
    // salvável: a consulta marca o dia como visto, então girar a tela não pode perguntar de novo (a fala sumiria)
    val primeiraVezHoje = rememberSaveable(painel?.hoje?.toEpochDay()) { painel != null && treinador != null && treinador.primeiraVezHoje(painel.hoje) }
    val falasTreinador = remember(paraFalas, checkins, poupado, mesCorrente, primeiraVezHoje) {
        if (paraFalas == null || !mesCorrente) emptyList()
        else {
            val (p, sessao) = paraFalas
            val ctx = FalasDoPainel.contexto(p, sessao, java.time.LocalDateTime.now(zona), primeiraVezHoje, checkins, poupado)
            FalasDoPainel.falas(ctx, sessao, semente)
        }
    }
    // avisos de envelope saem uma vez (a chave fica em prefs; a fala segue nesta sessão)
    LaunchedEffect(painel?.avisosEnvelope) {
        val p = painel ?: return@LaunchedEffect
        treinador?.registrarAvisos(p.avisosEnvelope, YearMonth.from(p.hoje))
    }
    // o agradecimento depois de responder "necessário"/"planejado" fica um pouco e sai
    val sessaoAtual = paraFalas?.second
    LaunchedEffect(sessaoAtual?.respostaMotivo, sessaoAtual?.ofertaEspera) {
        if (sessaoAtual?.respostaMotivo != null && !sessaoAtual.ofertaEspera) {
            kotlinx.coroutines.delay(20_000)
            treinador?.limparResposta()
        }
    }
    // "Já paguei" no balão: pergunta se lança o gasto (o pagamento entra nas contas do mês uma vez só)
    var contaPagando by remember { mutableStateOf<String?>(null) }
    contaPagando?.let { contaId ->
        val contas = treinador?.contas?.collectAsStateWithLifecycle()?.value.orEmpty()
        val c = contas.firstOrNull { it.id == contaId }
        val vmT = treinador
        if (vmT != null) {
            val hoje = java.time.LocalDate.now(zona)
            var mesTrocado by remember(contaId) { mutableStateOf(false) }
            val escolha = c?.let { ContaPaga.mesParaPagar(hoje, it.diaVencimento, it.pagaMes) }
            val referente = escolha?.let { e -> e.outro?.takeIf { mesTrocado } ?: e.mes }
            br.casal.gastos.ui.treinador.DialogoContaPaga(
                c?.nome ?: "Conta", c?.valorCents ?: 0L,
                onEscolher = { modo -> vmT.marcarContaPaga(contaId, true, modo, referente) },
                onFechar = { contaPagando = null },
                referente = referente.takeIf { it != YearMonth.from(hoje) || escolha?.outro != null },
                outroMes = escolha?.outro?.let { if (mesTrocado) escolha.mes else it },
                onTrocarMes = { mesTrocado = !mesTrocado },
            )
        }
    }
    val acaoFala: (Fala, FalaAcao) -> Unit = { fala, acao ->
        val vmT = treinador
        val alvo = fala.alvo
        val id = acao.id
        if (vmT != null) when {
            id.startsWith(AcoesFala.MOTIVO) && alvo != null -> {
                val motivo = Motivo.entries.firstOrNull { it.name == id.removePrefix(AcoesFala.MOTIVO) }
                val centavos = painel?.perguntas?.firstOrNull { it.txId == alvo }?.centavos ?: 0L
                if (motivo != null) vmT.marcarMotivo(alvo, motivo, centavos)
            }
            id == AcoesFala.CHECKIN -> onCheckin()
            id == AcoesFala.CONTA_PAGA && alvo != null -> contaPagando = alvo
            id.startsWith(AcoesFala.DESEJO) && alvo != null -> {
                val escolha = id.removePrefix(AcoesFala.DESEJO)
                if (escolha == AcoesFala.ESPERAR_MAIS) vmT.esperarMais(context, alvo)
                else EstadoDesejo.entries.firstOrNull { it.name == escolha }?.let { vmT.decidirDesejo(alvo, it) }
            }
            id == AcoesFala.ESPERA_OK -> vmT.limparResposta()
            id.startsWith(AcoesFala.ABRIR) -> onAbrirRota(id.removePrefix(AcoesFala.ABRIR))
            else -> Unit
        }
    }

    val cores = MaterialTheme.gastos.chart
    val fatias = remember(ui, cores) { fatiasCategorias(ui.categorias, cores) }
    val linhas = remember(items) {
        items.take(6).map {
            LinhaTx(it.id, it.description, it.category, dataCurta(it.occurredAtMillis, zona), it.amountCents, it.type == TransactionType.INCOME)
        }
    }

    // "Falta ligar": permissões e conexão mudam fora daqui, então relê a cada volta para a tela
    val container = rememberContainer()
    val escopo = rememberCoroutineScope()
    fun lerPreparo(): List<PassoPreparo> = with(container.prefs) {
        Preparo.faltam(
            acessoAoBanco = NotificationAccess.isEnabled(context), capturaLigada = captureEnabled,
            podeAvisar = Notificacoes.podeNotificar(context),
            algumLembreteLigado = lembretesAtivos || resumoDomingoAtivo || bomDiaAtivo,
            sincronizacaoDisponivel = container.sync.isConfigured, temCasa = householdCode != null,
            nome = personName, dispensados = preparoDispensado,
        )
    }
    var preparo by remember { mutableStateOf(lerPreparo()) }
    var acessoNotificacoes by remember { mutableStateOf(NotificationAccess.isEnabled(context)) }
    var explicarAcesso by rememberSaveable { mutableStateOf(false) }
    var pedirNome by rememberSaveable { mutableStateOf(false) }
    val pedirAvisos = rememberPedirAvisos { preparo = lerPreparo() }
    if (explicarAcesso) DialogoAcessoBanco(onFechar = { explicarAcesso = false })
    if (pedirNome) {
        var nome by rememberSaveable { mutableStateOf("") }
        DialogoForm(
            "Como você se chama?", podeSalvar = !Preparo.semNome(nome),
            onSalvar = {
                val novo = nome.trim()
                container.prefs.personName = novo
                if (container.prefs.householdCode == null) {
                    escopo.launch { container.repository.trocarPessoa(Preparo.NOME_PADRAO, novo) }
                }
                pedirNome = false
                preparo = lerPreparo()
            },
            onFechar = { pedirNome = false },
        ) {
            Text("Seu nome aparece em cada lançamento feito neste celular.", style = MaterialTheme.typography.bodyMedium)
            OutlinedTextField(
                value = nome, onValueChange = { nome = it.take(30) }, label = { Text("Seu nome") }, singleLine = true,
                keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Words),
            )
        }
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        acessoNotificacoes = NotificationAccess.isEnabled(context)
        preparo = lerPreparo()
        vm.atualizarMesAtual() // o app ficou aberto na virada do mês
    }

    // o palco é escuro por baixo da barra de status: ícones claros enquanto o Resumo está na tela
    val view = LocalView.current
    DisposableEffect(view) {
        val janela = (view.context as? Activity)?.window
        val controle = janela?.let { WindowCompat.getInsetsController(it, view) }
        val antes = controle?.isAppearanceLightStatusBars
        controle?.isAppearanceLightStatusBars = false
        onDispose { if (antes != null) controle?.isAppearanceLightStatusBars = antes }
    }

    // a cena do mascote continua atrás dos cartões; cartões e títulos se ajustam ao claro/escuro dela
    val fundo = remember { CenaDoFundo() }
    CarregarFundo(fundo, temaEscuro = isSystemInDarkTheme())
    val escuro = fundo.textura?.escuro
    val sobre = remember(escuro) {
        when (escuro) {
            null -> null
            true -> SobreCenario(ALFA_CARTAO_ESCURO, Color.White)
            false -> SobreCenario(ALFA_CARTAO_CLARO, Color(0xFF101918))
        }
    }

    BoxWithConstraints(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        val densidade = LocalDensity.current
        // palco quadrado no celular em pé; em paisagem/tablet no máximo 55% da altura (o conteúdo não some)
        val alturaBasePx = with(densidade) { min(maxWidth.toPx(), maxHeight.toPx() * 0.55f) }
        val alturaBase by rememberUpdatedState(alturaBasePx)
        val colapso = rememberSaveable(saver = ColapsoPalco.saver(fundo) { alturaBase * COLAPSO_MAX }) {
            ColapsoPalco({ alturaBase * COLAPSO_MAX }, fundo = fundo)
        }

        Column(Modifier.fillMaxSize().nestedScroll(colapso)) {
            MascotStage(
                mes = mes,
                monthKey = month,
                recentes = recentes,
                pendentes = fila,
                pendentesTotal = pendingCount,
                carregado = dadosProntos,
                onAlerta = onOpenReview,
                onAbrirTx = onOpenTransaction,
                onTrocarMascote = onOpenMascot,
                onAdd = onAdd,
                onAbrirRotina = onOpenRotina,
                alturaBase = { alturaBase },
                fracaoAltura = { if (alturaBase > 0f) 1f - colapso.offset / alturaBase else 1f },
                overlay = {
                    Column(
                        Modifier.align(Alignment.BottomCenter).padding(bottom = 14.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.spacedBy(Espaco.s),
                    ) {
                        painelDoMes?.let { p -> PilulaPodeGastar(p, onClick = { onAbrirRota("treinador") }) }
                        SeletorMesFlutuante(month, vm::shift)
                    }
                },
                falasTreinador = falasTreinador,
                onAcaoFala = acaoFala,
                faixaSaude = painelDoMes?.saude?.faixa?.name,
                fundo = fundo,
            )
            Box(Modifier.weight(1f).fillMaxWidth()) {
                FundoDoMundo(fundo, Modifier.fillMaxSize())
                CompositionLocalProvider(LocalSobreCenario provides sobre) {
                    ResumoConteudo(
                        ui = ui, fatias = fatias, linhas = linhas, mes = month, pendentes = pendingCount,
                        estado = estado, reduzirMovimento = rememberReducedMotion(),
                        onOpenReview = onOpenReview, onOpenTransaction = onOpenTransaction,
                        onOpenTransactions = onOpenTransactions, onAdd = onAdd,
                        modifier = Modifier.fillMaxSize(),
                        mesVazio = dadosProntos && items.isEmpty(),
                        onAtivarNotificacoes = if (acessoNotificacoes || PassoPreparo.LER_BANCO in preparo) null else ({ explicarAcesso = true }),
                        cartaoPreparo = if (preparo.isEmpty()) null else ({
                            CartaoPreparo(
                                preparo,
                                onAbrir = { passo ->
                                    when (passo) {
                                        PassoPreparo.LER_BANCO -> explicarAcesso = true
                                        PassoPreparo.AVISOS -> pedirAvisos()
                                        PassoPreparo.CASAL -> onOpenSettings()
                                        PassoPreparo.NOME -> pedirNome = true
                                    }
                                },
                                onDispensar = { passo ->
                                    container.prefs.preparoDispensado = container.prefs.preparoDispensado + passo.name
                                    preparo = lerPreparo()
                                },
                            )
                        }),
                        cartaoTreinador = painelDoMes?.let { p -> { CartaoTreinador(p, onAbrir = onAbrirRota, onCheckin = onCheckin) } },
                    )
                }
                FaixaEmenda(fundo, noPalco = false, Modifier.align(Alignment.TopCenter).fillMaxWidth().height(12.dp))
            }
        }
    }
}

/** Quanto do palco recolhe ao rolar (fração da altura do palco inteiro): de 1,0 até 0,70. */
private const val COLAPSO_MAX = 0.30f

/** Opacidade dos cartões sobre a cena: deixa o cenário aparecer sem atrapalhar a leitura. */
private const val ALFA_CARTAO_ESCURO = 0.90f
private const val ALFA_CARTAO_CLARO = 0.86f
