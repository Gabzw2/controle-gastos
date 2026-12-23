package br.casal.gastos.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Face
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.repeatOnLifecycle
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.RectangleShape
import androidx.compose.ui.layout.layout
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.cenario.CenaDoFundo
import br.casal.gastos.cenario.FaixaEmenda
import br.casal.gastos.cenario.MascotBackgroundView
import br.casal.gastos.cenario.CenarioGeom
import br.casal.gastos.cenario.Mundo
import br.casal.gastos.cenario.MundoCena
import br.casal.gastos.cenario.rememberAmbienteAtual
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.RotinaCenario
import android.content.Context
import android.view.accessibility.AccessibilityManager
import br.casal.gastos.cenario.rotinaUsuario
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.core.cenario.RotinaUsuario
import br.casal.gastos.mascot.Fala
import br.casal.gastos.mascot.FalaAcao
import br.casal.gastos.mascot.FalaTipo
import br.casal.gastos.mascot.FalaTx
import br.casal.gastos.mascot.FalasEntrada
import br.casal.gastos.mascot.MascotCatalog
import br.casal.gastos.mascot.MascotClipNames
import br.casal.gastos.mascot.MascotController
import br.casal.gastos.mascot.MascotEventBus
import br.casal.gastos.mascot.MascotEvents
import br.casal.gastos.mascot.MascotFalas
import br.casal.gastos.mascot.MascotMonth
import br.casal.gastos.mascot.MascotMood
import br.casal.gastos.mascot.MascotPasseio
import br.casal.gastos.mascot.MascotView
import br.casal.gastos.mascot.RitmoQuadros
import br.casal.gastos.mascot.rememberReducedMotion
import br.casal.gastos.ui.rememberContainer
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import java.time.temporal.ChronoUnit
import java.time.LocalDate
import java.time.LocalDateTime
import kotlin.math.PI
import kotlin.math.exp
import kotlin.math.max
import kotlin.math.sin
import kotlin.random.Random

/**
 * Palco do Resumo: o mascote grande, no cenário do tema da skin (ambiente da rotina do usuário, estação efetiva),
 * SEMPRE passeando (andar, pausas com humor, voar para quem voa) dentro da tela, com balões de fala sobre o mês e o "!"
 * de alerta quando há itens em "A revisar".
 *
 * Desempenho: UM laço de quadros ([PalcoDiretor]) cuida de falas, passeio e posição da cabeça; os valores por quadro vão
 * para [PalcoVisual] e só são lidos dentro de graphicsLayer/drawBehind (zero recomposição e zero alocação por quadro).
 * Animações reduzidas: sem passeio e sem digitação (as falas só trocam com fade).
 */
@Composable
fun MascotStage(
    mes: MascotMonth,
    monthKey: Any?,
    recentes: List<FalaTx>,
    pendentes: List<FalaTx>,
    onAlerta: () -> Unit,
    onAbrirTx: (String) -> Unit,
    onTrocarMascote: () -> Unit,
    modifier: Modifier = Modifier,
    /** Total real da fila "A revisar" ([pendentes] pode vir cortada). */
    pendentesTotal: Int = pendentes.size,
    /** false enquanto os dados do mês ainda não chegaram: nenhuma fala sai de listas vazias "de mentira". */
    carregado: Boolean = true,
    onAdd: () -> Unit = {},
    onAbrirRotina: () -> Unit = {},
    /** Altura do palco inteiro em px (0 = usar a largura). Limita o palco em paisagem/tablet. */
    alturaBase: () -> Float = { 0f },
    /** 1 = palco inteiro; menor = recolhido pela rolagem (o mascote continua visível). */
    fracaoAltura: () -> Float = { 1f },
    overlay: @Composable BoxScope.() -> Unit = {},
    /** Falas do treinador (com prioridade e botões), já convertidas; vazia em meses passados. */
    falasTreinador: List<Fala> = emptyList(),
    /** Toque num botão do balão. */
    onAcaoFala: (Fala, FalaAcao) -> Unit = { _, _ -> },
    /** Faixa do índice de saúde (nome da FaixaSaude) quando há painel do mês corrente; null = humor pelo saldo. */
    faixaSaude: String? = null,
    /** Fundo do Resumo que continua a cena por baixo dos cartões; null = palco solto, com a borda arredondada. */
    fundo: CenaDoFundo? = null,
) {
    val context = LocalContext.current
    val prefs = rememberContainer().prefs
    // o catálogo (JSON dos assets) é lido fora da thread principal; até lá, o que já estiver em cache (ou vazio)
    val catalog by produceState(MascotCatalog.emCache() ?: emptyList()) {
        if (value.isEmpty()) {
            value = withContext(Dispatchers.IO) { runCatching { MascotCatalog.load(context) }.getOrDefault(emptyList()) }
        }
    }
    val reduzido = rememberReducedMotion()
    val talkBack = rememberTalkBackAtivo()

    var file by remember { mutableStateOf(prefs.mascotFile) }
    var auraSalva by remember { mutableStateOf(prefs.mascotAura) }
    var prefsVersao by remember { mutableIntStateOf(0) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        file = prefs.mascotFile
        auraSalva = prefs.mascotAura
        prefsVersao++
    }
    val skin = MascotCatalog.resolve(catalog, file)
    val aura = MascotCatalog.auraFor(catalog, skin?.arquivo, auraSalva)
    val tema = MascotCatalog.temaFor(catalog, skin?.arquivo)

    val ambiente by rememberAmbienteAtual()
    val agora by produceState(LocalDateTime.now()) {
        while (true) { delay(60_000); value = LocalDateTime.now() }
    }
    val hoje = agora.toLocalDate()
    val periodo = RotinaCenario.periodo(agora)
    val estacao = Estacao.efetiva(Estacao.decodificar(prefs.mascotEstacao), hoje)

    // atalho "Trabalho · até 12:00": ambiente atual e a próxima troca da rotina (ou "fixado")
    val atalho = remember(ambiente, agora, prefsVersao) {
        val manual = RotinaCenario.decodificar(prefs.mascotAmbiente)
        val texto = if (manual != null) "${ambiente.rotulo} · fixado" else {
            val troca = prefs.rotinaUsuario().proximaTroca(agora)
            val dias = troca?.let { ChronoUnit.DAYS.between(hoje, it.toLocalDate()) }
            val hm = troca?.let { RotinaUsuario.formatar(it.hour * 60 + it.minute) }
            when (dias) {
                0L -> "${ambiente.rotulo} · até $hm"
                1L -> "${ambiente.rotulo} · até amanhã $hm"
                else -> ambiente.rotulo
            }
        }
        ambiente.iconeRotina(noite = periodo == PeriodoDia.NOITE) to texto
    }

    val mundo = remember(fundo) { fundo?.mundo ?: MundoCena() }
    if (fundo != null && skin != null) {
        SideEffect { fundo.tema = tema; fundo.ambiente = ambiente; fundo.periodo = periodo }
    }
    val controller = remember { MascotController() }
    val visual = remember { PalcoVisual() }

    // humor e eventos (gasto alto, ganho, meta...) postados por outras telas: o mascote reage ao voltar
    // mês corrente com painel: humor pelo índice de saúde; meses passados: pelo saldo (nunca triste, no máximo calmo)
    val mood = if (faixaSaude != null) MascotMood.doTreinador(faixaSaude, pendentesTotal) else MascotMood.of(mes)
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { controller.post(MascotEventBus.consume()) }
    val baseline = remember(monthKey) { arrayOfNulls<MascotMonth>(1) }
    LaunchedEffect(monthKey, mes, carregado) {
        if (!carregado) return@LaunchedEffect
        delay(400) // espera os números assentarem (o Room emite em etapas ao trocar de mês)
        controller.post(MascotEvents.forMonth(baseline[0], mes))
        baseline[0] = mes
    }

    // falas: recalculadas quando os dados mudam (e na virada do dia: "hoje/ontem"); a semente varia a ordem a cada abertura
    val semente = remember { Random.nextInt(1000) }
    val falas = remember(carregado, mes, recentes, pendentes, pendentesTotal, skin?.personalidade, hoje, falasTreinador) {
        if (!carregado) emptyList()
        else MascotFalas.gerar(
            FalasEntrada(
                mes, recentes, pendentes, System.currentTimeMillis(),
                personalidade = skin?.personalidade, pendentesTotal = pendentesTotal,
            ),
            semente,
            falasTreinador,
        )
    }
    val falasAtuais = rememberUpdatedState(falas)
    val autoAvancar = rememberUpdatedState(!talkBack)
    val temAlerta = pendentesTotal > 0 || pendentes.isNotEmpty()
    SideEffect { visual.alerta = temAlerta }

    val diretor = remember(controller, mundo, visual) { PalcoDiretor(controller, mundo, visual) }
    // fila de revisão ou mês mudou: recomeça pela primeira fala (o alerta tem prioridade)
    val idsPendentes = remember(pendentes) { pendentes.map { it.id } }
    LaunchedEffect(idsPendentes) { diretor.recomecarFalas() }
    LaunchedEffect(monthKey) { diretor.recomecarFalas() }
    // uma fala do topo mudou (pergunta respondida, conta paga...): recomeça para mostrar a nova primeiro
    val topoTreinador = remember(falasTreinador) {
        falasTreinador.filter { it.prioridade >= MascotFalas.PRIORIDADE_TOPO }.map { it.texto }
    }
    LaunchedEffect(topoTreinador) { diretor.recomecarFalas() }
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    LaunchedEffect(reduzido, lifecycle) {
        // o diretor só roda com o app visível (STARTED); ao voltar, o primeiro quadro não soma o tempo parado
        lifecycle.repeatOnLifecycle(Lifecycle.State.STARTED) {
            var ultimo = 0L
            while (true) {
                val ns = withFrameNanos { it }
                // mesmo teto do mascote e do cenário: em tela de 120 Hz o balão não redesenha em dobro
                if (!RitmoQuadros.palco.desenhar(ns)) continue
                val dt = if (ultimo == 0L) 0f else ((ns - ultimo) / 1_000_000_000f).coerceIn(0f, 0.1f)
                ultimo = ns
                diretor.quadro(dt, reduzido, falasAtuais.value, autoAvancar.value)
            }
        }
    }

    val abrir: (Fala) -> Unit = { f ->
        when {
            f.alerta -> onAlerta()
            f.txId != null -> onAbrirTx(f.txId)
            f.tipo == FalaTipo.VAZIO -> onAdd()
            else -> diretor.proximaFala()
        }
    }

    Box(
        modifier
            .fillMaxWidth()
            .layout { m, c ->
                val w = c.maxWidth
                val base = alturaBase().takeIf { it > 0f } ?: w.toFloat()
                val h = (base * fracaoAltura()).toInt().coerceIn(0, if (c.hasBoundedHeight) c.maxHeight else Int.MAX_VALUE)
                val p = m.measure(Constraints.fixed(w, h))
                layout(w, h) { p.place(0, 0) }
            }
            .clip(if (fundo != null) RectangleShape else RoundedCornerShape(bottomStart = 30.dp, bottomEnd = 30.dp))
            .background(Color(0xFF10201F))
            .onSizeChanged { visual.largura = it.width.toFloat(); visual.altura = it.height.toFloat(); fundo?.alturaPalco = it.height.toFloat() },
    ) {
        MascotBackgroundView(ambiente, periodo, tema, Modifier.fillMaxSize(), mundo = mundo, estacao = estacao)
        MascotView(
            file = skin?.arquivo ?: file,
            fallbackEmoji = MascotCatalog.emojiFor(
                MascotCatalog.findSpecies(catalog, skin?.arquivo)?.id ?: MascotCatalog.speciesIdFromFile(skin?.arquivo ?: file),
            ),
            modifier = Modifier.fillMaxSize(),
            mood = mood,
            onTap = { diretor.proximaFala() },
            aura = aura,
            controller = controller,
            ambiente = ambiente,
            periodo = periodo,
            tema = tema,
            mundo = mundo,
            estacao = estacao,
        )
        MascotBackgroundView(ambiente, periodo, tema, Modifier.fillMaxSize(), frente = true, mundo = mundo, estacao = estacao)

        // a arte perde o foco no pé do palco e vira o fundo dos cartões: um cenário só, sem linha entre os dois
        if (fundo != null) FaixaEmenda(fundo, noPalco = true, Modifier.align(Alignment.BottomCenter).fillMaxWidth().height(84.dp))

        PalcoSobreposicoes(
            visual, onAbrir = abrir, onAlerta = onAlerta, onTrocarMascote = onTrocarMascote,
            pendentes = pendentesTotal, atalho = atalho, onAtalho = onAbrirRotina,
            onAcao = onAcaoFala,
        )
        overlay()
    }
}

/** TalkBack (exploração por toque) ligado? Com ele, a fala não troca sozinha: o usuário avança tocando no balão. */
@Composable
private fun rememberTalkBackAtivo(): Boolean {
    val context = LocalContext.current
    val am = remember(context) { context.getSystemService(Context.ACCESSIBILITY_SERVICE) as? AccessibilityManager }
    var ativo by remember(am) { mutableStateOf(am?.isTouchExplorationEnabled == true) }
    DisposableEffect(am) {
        val ouvinte = AccessibilityManager.TouchExplorationStateChangeListener { ativo = it }
        am?.addTouchExplorationStateChangeListener(ouvinte)
        onDispose { am?.removeTouchExplorationStateChangeListener(ouvinte) }
    }
    return ativo
}

/**
 * Laço único do palco (chamado uma vez por quadro): falas (entra, digita, mantém, sai), passeio (andar/pausa/voar) e
 * posição da cabeça. Só mexe em campos primitivos: não aloca nada por quadro.
 */
class PalcoDiretor(
    private val controller: MascotController,
    private val mundo: MundoCena,
    private val v: PalcoVisual,
) {
    private enum class Fase { MOSTRANDO, SAINDO, INTERVALO }

    private var fase = Fase.INTERVALO
    private var t = 0f
    private var idx = 0
    private var falou = false
    private var pular = false
    private var recomecar = true
    private var relogio = 0f

    private var passeio: MascotPasseio? = null
    private var dono: Any? = null
    private var timerPasseio = 0f

    private var hx = Float.NaN
    private var hy = Float.NaN

    /** Segundos desde que o "!" apareceu (o anel pulsa só nos primeiros ciclos). */
    private var tAlerta = -1f

    /** Toque no mascote/balão sem ação: passa para a próxima fala já. */
    fun proximaFala() { pular = true }

    /** A fila de revisão mudou (ou 1ª vez): recomeça pela primeira fala (o alerta vem primeiro). */
    fun recomecarFalas() { recomecar = true }

    /** [autoAvancar] = false (TalkBack ligado): a fala fica até o usuário tocar no balão. */
    fun quadro(dt: Float, reduzido: Boolean, falas: List<Fala>, autoAvancar: Boolean = true) {
        relogio += dt
        falasQuadro(dt, reduzido, falas, autoAvancar)
        passeioQuadro(dt, reduzido)
        cabecaQuadro(dt)
        alertaQuadro(dt, reduzido)
    }

    private fun alertaQuadro(dt: Float, reduzido: Boolean) {
        if (!v.alerta) {
            tAlerta = -1f
            if (v.pulso != 0f) v.pulso = 0f
            if (v.anel) v.anel = false
            return
        }
        if (tAlerta < 0f) tAlerta = 0f else tAlerta += dt
        val pulsando = !reduzido && tAlerta < CICLOS_ALERTA / PULSO_HZ
        if (pulsando) {
            // começa no vale do seno (-1) para o 1º ciclo ser inteiro
            v.pulso = sin((tAlerta * PULSO_HZ - 0.25f) * 2f * PI.toFloat())
            if (!v.anel) v.anel = true
        } else {
            if (v.pulso != 0f) v.pulso = 0f
            if (v.anel) v.anel = false
        }
    }

    // ---- falas ----

    private fun falasQuadro(dt: Float, reduzido: Boolean, falas: List<Fala>, autoAvancar: Boolean) {
        if (falas.isEmpty()) {
            // carregando (ou trocando de mês): some com o balão e recomeça do início quando os dados chegarem
            if (v.balaoEnv > 0f) v.balaoEnv = (v.balaoEnv - dt / SAIDA_S).coerceAtLeast(0f)
            if (v.balaoEnv == 0f && v.fala != null) { v.fala = null; controller.talk.cancel() }
            fase = Fase.INTERVALO
            recomecar = true
            pular = false
            return
        }
        if (recomecar) {
            recomecar = false
            idx = 0
            iniciarFala(falas)
        }
        t += dt
        when (fase) {
            Fase.INTERVALO -> if (t >= INTERVALO_S) { idx++; iniciarFala(falas) }
            Fase.MOSTRANDO -> {
                val fala = v.fala
                val len = fala?.texto?.length ?: 0
                val alvo = if (reduzido) len else ((t - ENTRADA_S * 0.7f).coerceAtLeast(0f) * CPS).toInt().coerceAtMost(len)
                if (alvo != v.digitados && fala != null) {
                    val ate = alvo
                    var i = v.digitados
                    while (i < ate) { controller.talk.onChar(fala.texto[i]); i++ }
                    v.digitados = alvo
                }
                if (!falou && alvo >= len) { falou = true; controller.talk.finish() }
                v.balaoEnv = suave((t / ENTRADA_S).coerceIn(0f, 1f))
                val duracao = duracaoDe(fala, len)
                if ((autoAvancar && t >= duracao) || pular) { fase = Fase.SAINDO; t = 0f; pular = false; if (!falou) { falou = true; controller.talk.finish() } }
            }
            Fase.SAINDO -> {
                v.balaoEnv = 1f - suave((t / SAIDA_S).coerceIn(0f, 1f))
                if (t >= SAIDA_S) { fase = Fase.INTERVALO; t = 0f; v.balaoEnv = 0f }
            }
        }
        if (pular && fase == Fase.INTERVALO) { pular = false; t = INTERVALO_S }
    }

    private fun iniciarFala(falas: List<Fala>) {
        val fala = falas[Math.floorMod(idx, falas.size)]
        v.fala = fala
        v.digitados = 0
        fase = Fase.MOSTRANDO
        t = 0f
        falou = false
        pular = false
        controller.talk.cancel()
        controller.talk.begin()
    }

    private fun duracaoDe(fala: Fala?, len: Int): Float {
        // com botões o balão espera a resposta (com TalkBack, até tocar: autoAvancar = false)
        if (fala != null && fala.acoes.isNotEmpty()) return DURACAO_COM_BOTOES_S
        val base = (len / CPS + 4.2f).coerceIn(6f, 8f)
        return if (fala?.alerta == true) base + 1f else base
    }

    // ---- passeio ----

    private fun passeioQuadro(dt: Float, reduzido: Boolean) {
        if (!controller.loaded) { passeio = null; dono = null; return }
        if (reduzido) {
            if (passeio != null) { passeio = null; controller.passear(null) }
            return
        }
        if (dono !== controller.owner || passeio == null) {
            // skin nova (ou 1ª carga): recomeça a rotina com os clipes que ela tem
            dono = controller.owner
            val clipes = controller.clipNames
            passeio = MascotPasseio(MascotClipNames.FLY in clipes, clipes)
            timerPasseio = 0f
        }
        timerPasseio -= dt
        if (timerPasseio <= 0f) {
            val p = passeio!!.proximo()
            controller.passear(p.clipe)
            if (p.humor != null) controller.playClip(p.humor)
            timerPasseio = p.duracao
        }
    }

    // ---- cabeça ----

    private fun cabecaQuadro(dt: Float) {
        val w = v.largura
        val h = v.altura
        if (w <= 0f || h <= 0f) return
        // janela quadrada da câmera (Mundo.JANELA) cobre o palco; mesma conta do PuppetLayout.fit(place)
        val s = max(w, h) / Mundo.JANELA
        val ox = (w - Mundo.JANELA * s) / 2f
        val oy = (h - Mundo.JANELA * s) / 2f
        // o rabinho aponta para a cabeça (um pouco à frente do centro do corpo, para onde ele olha)
        val frente = if (mundo.loco.esquerda) -1f else 1f
        val peX = ox + (mundo.loco.x - mundo.camera.x + frente * CABECA_FRENTE * CenarioGeom.LADO_SPRITE) * s
        val peY = oy + (Mundo.Y_CHAO - mundo.loco.altitude - mundo.camera.y) * s
        val topo = peY - controller.alturaFrac * CenarioGeom.LADO_SPRITE * s
        if (hx.isNaN()) { hx = peX; hy = topo } else {
            val k = 1f - exp(-9f * dt)
            hx += (peX - hx) * k
            hy += (topo - hy) * k
        }
        v.cabecaX = hx
        v.cabecaY = hy
    }

    private fun suave(x: Float) = x * x * (3f - 2f * x)

    private companion object {
        const val CABECA_FRENTE = 0.12f
        const val CPS = 34f
        const val ENTRADA_S = 0.35f
        const val SAIDA_S = 0.3f
        const val INTERVALO_S = 0.5f
        const val PULSO_HZ = 1.5f
        const val CICLOS_ALERTA = 3f
        const val DURACAO_COM_BOTOES_S = 20f
    }
}
