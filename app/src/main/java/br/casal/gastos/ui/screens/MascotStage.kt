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
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.layout
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.Constraints
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.cenario.MascotBackgroundView
import br.casal.gastos.cenario.CenarioGeom
import br.casal.gastos.cenario.Mundo
import br.casal.gastos.cenario.MundoCena
import br.casal.gastos.cenario.rememberAmbienteAtual
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.RotinaCenario
import br.casal.gastos.mascot.Fala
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
import br.casal.gastos.mascot.rememberReducedMotion
import br.casal.gastos.ui.rememberContainer
import kotlinx.coroutines.delay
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
    /** 1 = palco inteiro; menor = recolhido pela rolagem (o mascote continua visível). */
    fracaoAltura: () -> Float = { 1f },
    overlay: @Composable BoxScope.() -> Unit = {},
) {
    val context = LocalContext.current
    val prefs = rememberContainer().prefs
    val catalog = remember { MascotCatalog.load(context) }
    val reduzido = rememberReducedMotion()

    var file by remember { mutableStateOf(prefs.mascotFile) }
    var auraSalva by remember { mutableStateOf(prefs.mascotAura) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        file = prefs.mascotFile
        auraSalva = prefs.mascotAura
    }
    val skin = MascotCatalog.resolve(catalog, file)
    val aura = MascotCatalog.auraFor(catalog, skin?.arquivo, auraSalva)
    val tema = MascotCatalog.temaFor(catalog, skin?.arquivo)

    val ambiente by rememberAmbienteAtual()
    val agora by produceState(LocalDateTime.now()) {
        while (true) { delay(60_000); value = LocalDateTime.now() }
    }
    val periodo = RotinaCenario.periodo(agora)
    val estacao = Estacao.efetiva(Estacao.decodificar(prefs.mascotEstacao), agora.toLocalDate())

    val mundo = remember { MundoCena() }
    val controller = remember { MascotController() }
    val visual = remember { PalcoVisual() }

    // humor e eventos (gasto alto, ganho, meta...) postados por outras telas: o mascote reage ao voltar
    val mood = MascotMood.of(mes)
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { controller.post(MascotEventBus.consume()) }
    val baseline = remember(monthKey) { arrayOfNulls<MascotMonth>(1) }
    LaunchedEffect(monthKey, mes) {
        delay(400) // espera os números assentarem (o Room emite em etapas ao trocar de mês)
        controller.post(MascotEvents.forMonth(baseline[0], mes))
        baseline[0] = mes
    }

    // falas: recalculadas quando os dados mudam; a semente varia a ordem a cada abertura do app
    val semente = remember { Random.nextInt(1000) }
    val falas = remember(mes, recentes, pendentes, skin?.personalidade) {
        MascotFalas.gerar(
            FalasEntrada(mes, recentes, pendentes, System.currentTimeMillis(), personalidade = skin?.personalidade),
            semente,
        )
    }
    val falasAtuais = rememberUpdatedState(falas)
    visual.alerta = pendentes.isNotEmpty()

    val diretor = remember(controller, mundo, visual) { PalcoDiretor(controller, mundo, visual) }
    // fila de revisão mudou: recomeça pela pergunta (o alerta tem prioridade)
    LaunchedEffect(pendentes.map { it.id }) { diretor.recomecarFalas() }
    LaunchedEffect(reduzido) {
        var ultimo = 0L
        while (true) {
            val ns = withFrameNanos { it }
            val dt = if (ultimo == 0L) 0f else ((ns - ultimo) / 1_000_000_000f).coerceIn(0f, 0.1f)
            ultimo = ns
            diretor.quadro(dt, reduzido, falasAtuais.value)
        }
    }

    val abrir: (Fala) -> Unit = { f ->
        when {
            f.alerta -> onAlerta()
            f.txId != null -> onAbrirTx(f.txId)
            else -> diretor.proximaFala()
        }
    }

    Box(
        modifier
            .fillMaxWidth()
            .layout { m, c ->
                val w = c.maxWidth
                val h = (w * fracaoAltura()).toInt()
                val p = m.measure(Constraints.fixed(w, h))
                layout(w, h) { p.place(0, 0) }
            }
            .clip(RoundedCornerShape(bottomStart = 30.dp, bottomEnd = 30.dp))
            .background(Color(0xFF10201F))
            .onSizeChanged { visual.largura = it.width.toFloat(); visual.altura = it.height.toFloat() },
    ) {
        MascotBackgroundView(ambiente, periodo, tema, Modifier.fillMaxSize(), mundo = mundo, estacao = estacao)
        MascotView(
            file = skin?.arquivo,
            fallbackEmoji = MascotCatalog.emojiFor(
                MascotCatalog.findSpecies(catalog, skin?.arquivo)?.id ?: MascotCatalog.speciesIdFromFile(skin?.arquivo),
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

        PalcoSobreposicoes(visual, onAbrir = abrir, onAlerta = onAlerta, onTrocarMascote = onTrocarMascote)
        overlay()
    }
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

    /** Toque no mascote/balão sem ação: passa para a próxima fala já. */
    fun proximaFala() { pular = true }

    /** A fila de revisão mudou (ou 1ª vez): recomeça pela primeira fala (o alerta vem primeiro). */
    fun recomecarFalas() { recomecar = true }

    fun quadro(dt: Float, reduzido: Boolean, falas: List<Fala>) {
        relogio += dt
        falasQuadro(dt, reduzido, falas)
        passeioQuadro(dt, reduzido)
        cabecaQuadro(dt)
        if (v.alerta && !reduzido) v.pulso = sin(relogio * (2f * PI.toFloat()) * 1.5f) else if (v.pulso != 0f) v.pulso = 0f
    }

    // ---- falas ----

    private fun falasQuadro(dt: Float, reduzido: Boolean, falas: List<Fala>) {
        if (falas.isEmpty()) return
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
                if (t >= duracao || pular) { fase = Fase.SAINDO; t = 0f; pular = false; if (!falou) { falou = true; controller.talk.finish() } }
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
    }
}
