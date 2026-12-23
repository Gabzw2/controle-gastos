package br.casal.gastos.mascot

import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.key
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.runtime.withFrameNanos
import androidx.compose.foundation.layout.fillMaxSize
import androidx.lifecycle.Lifecycle
import br.casal.gastos.cenario.CENARIO_CICLO_S
import br.casal.gastos.cenario.LuzCena
import br.casal.gastos.cenario.TEMA_PADRAO
import br.casal.gastos.cenario.CenarioGeom
import br.casal.gastos.cenario.Locomocao
import br.casal.gastos.cenario.Mundo
import br.casal.gastos.cenario.MundoCena
import br.casal.gastos.cenario.ajusteLuz
import br.casal.gastos.cenario.luzCena
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import androidx.lifecycle.compose.LifecycleEventEffect
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * Mascote HD-2D: puppet nativo em Compose Canvas (sem 3D). Desenha os quadros do sprite
 * (legado; hoje o motor usa o puppet em assets/mascotes/sprites/<especie>/<skin>.png) em pixel art 100% nítido (FilterQuality.None, escala
 * inteira que cabe na área, pés ancorados em peY), sombra de contato, rim tingido pela aura e as 3 camadas da aura.
 *
 * - [file]: identidade da skin (a mesma de sempre, guardada nas preferências); a pasta de sprites vem do catálogo, de
 *   [sprites] (se passada) ou é deduzida do nome. Sem a pasta (ou sprite.json inválido) mostra o emoji.
 * - [MascotClipPlayer] escolhe o clipe (idle/triste por humor, acenar ao aparecer, feliz no toque, tímido, dormir...) e a
 *   troca é imediata. [controller] (opcional): eventos, "testar animação" e fala (balão digitando -> clipe "falar").
 * - Arrastar na horizontal só espelha o mascote para olhar para o lado (sem rotação). Toque: squash & stretch + pulso da aura.
 * - Troca de [file]: o atual some com pop de saída e o novo entra com pop.
 * - Respeita "remover animações" do sistema (quadro parado do idle) e pausa fora da tela / app em segundo plano.
 * - [aura] (opcional): chão, traseira e frente da aura em volta do sprite; [compactAura] usa a versão menor.
 */
@Composable
fun MascotView(
    file: String?,
    modifier: Modifier = Modifier,
    fallbackEmoji: String = "🐾",
    mood: MascotMood = MascotMood.NEUTRAL,
    interactive: Boolean = true,
    onTap: (() -> Unit)? = null,
    aura: MascotAura? = null,
    compactAura: Boolean = false,
    controller: MascotController? = null,
    /** Pasta de sprites explícita (a do catálogo é usada quando null). */
    sprites: String? = null,
    /** Posição do puppet dentro de um cenário (pés no chão dele); null = ocupa a área inteira. */
    placement: PuppetPlacement? = null,
    /** Cenário atrás do mascote (mesmos valores do MascotBackgroundView): liga a luz do ambiente (tinta, rim, sombra). null = sem luz. */
    ambiente: Ambiente? = null,
    periodo: PeriodoDia? = null,
    /** Tema do cenário da skin (as fontes de luz vêm dele); o mesmo passado ao MascotBackgroundView. */
    tema: String = TEMA_PADRAO,
    /** Mundo compartilhado com o MascotBackgroundView: o dragão anda/voa por ele e a câmera o segue (usa ambiente/periodo para a luz). */
    mundo: MundoCena? = null,
    /** Estação efetiva (já resolvida: nunca "Automático"): ajusta levemente a tinta e o rim do dragão. */
    estacao: Estacao = Estacao.PADRAO,
) {
    val context = LocalContext.current
    val reduced = rememberReducedMotion()

    // [shown] é o arquivo realmente em cena; ao trocar, o atual faz a animação de saída antes.
    var shown by remember { mutableStateOf(file) }
    var exiting by remember { mutableStateOf(false) }
    LaunchedEffect(file) {
        if (file != shown) {
            if (shown != null) {
                exiting = true
                delay(if (reduced) 120L else 300L)
            }
            shown = file
            exiting = false
        }
    }

    val current = shown
    val dir = remember(current, sprites) {
        if (current == null) null
        else if (sprites != null && file == current) sprites
        else MascotCatalog.spritesFor(MascotCatalog.load(context), current)
    }
    val files = remember(context) { AssetSpriteFiles(context.applicationContext.assets) }
    // 1) puppet 2.5D (assets/mascotes/sprites/<esp>/<skin>.json), se existir; 2) player antigo de quadros; 3) emoji
    val puppetState = produceState<PuppetLoad>(PuppetLoad.Loading, dir) {
        value = PuppetLoad.Loading
        val ps = PuppetPaths.speciesAndSkin(dir)
        value = if (ps == null) PuppetLoad.None else withContext(Dispatchers.IO) {
            runCatching { PuppetSprite.load(AssetPuppetFiles(context.applicationContext.assets), ps.first, ps.second) }
                .getOrNull()?.let { PuppetLoad.Ready(it) } ?: PuppetLoad.None
        }
    }
    val puppetNone = puppetState.value === PuppetLoad.None
    // sprite.json em segundo plano: null = ainda abrindo; Failed = pasta ausente/inválida (emoji)
    val sheetState = produceState<SheetState>(SheetState.Loading, dir, puppetNone) {
        value = SheetState.Loading
        value = if (!puppetNone) SheetState.Loading
        else if (dir == null) SheetState.Failed else withContext(Dispatchers.IO) {
            runCatching { SpriteSheet.open(dir, files) }.getOrNull()?.let { SheetState.Ready(it) } ?: SheetState.Failed
        }
    }

    val pst = puppetState.value
    if (pst is PuppetLoad.Ready) {
        key(pst.sprite) {
            MascotPuppetScene(
                sprite = pst.sprite,
                modifier = modifier,
                mood = mood,
                interactive = interactive,
                exiting = exiting,
                reducedMotion = reduced,
                onTap = onTap,
                aura = aura,
                compactAura = compactAura,
                controller = controller,
                placement = placement,
                ambiente = ambiente,
                periodo = periodo,
                tema = tema,
                mundo = mundo,
                estacao = estacao,
            )
        }
        return
    }
    if (!puppetNone) {
        Box(modifier)
        return
    }
    when (val st = sheetState.value) {
        SheetState.Failed -> MascotFallback(fallbackEmoji, reduced, modifier)
        SheetState.Loading -> Box(modifier)
        // key(sheet): outra skin = cena nova, com todo o estado (quadro, pose, caches, aura) do zero
        is SheetState.Ready -> key(st.sheet) {
            MascotScene(
                sheet = st.sheet,
                modifier = modifier,
                mood = mood,
                interactive = interactive,
                exiting = exiting,
                reducedMotion = reduced,
                onTap = onTap,
                aura = aura,
                compactAura = compactAura,
                controller = controller,
            )
        }
    }
}

private sealed interface PuppetLoad {
    data object Loading : PuppetLoad
    data object None : PuppetLoad
    class Ready(val sprite: PuppetSprite) : PuppetLoad
}

private sealed interface SheetState {
    data object Loading : SheetState
    data object Failed : SheetState
    class Ready(val sheet: SpriteSheet) : SheetState
}

@Composable
private fun MascotFallback(emoji: String, reduced: Boolean, modifier: Modifier) {
    val transition = rememberInfiniteTransition(label = "mascotFallback")
    val breath by transition.animateFloat(
        initialValue = 1f,
        targetValue = if (reduced) 1f else 1.07f,
        animationSpec = infiniteRepeatable(tween(1700, easing = FastOutSlowInEasing), RepeatMode.Reverse),
        label = "breath",
    )
    Box(modifier = modifier, contentAlignment = Alignment.Center) {
        Text(
            text = emoji,
            fontSize = 56.sp,
            color = MaterialTheme.colorScheme.onSurface,
            modifier = Modifier.graphicsLayer {
                scaleX = breath
                scaleY = breath
            },
        )
    }
}

/** Clipes carregados logo depois do idle, para a saudação, a fala e o toque não esperarem o disco. */
private val PREFETCH = listOf(MascotClipNames.WAVE, MascotClipNames.TALK, MascotClipNames.HAPPY)

/** Carrega um clipe fora da thread principal. Falha (inclusive falta de memória) = false; cancelamento é relançado. */
private suspend fun loadClip(sheet: SpriteSheet, clip: String): Boolean =
    runCatching { withContext(Dispatchers.IO) { sheet.load(clip) } }
        .onFailure { if (it is CancellationException) throw it }
        .getOrDefault(false)

@Composable
private fun MascotScene(
    sheet: SpriteSheet,
    modifier: Modifier,
    mood: MascotMood,
    interactive: Boolean,
    exiting: Boolean,
    reducedMotion: Boolean,
    onTap: (() -> Unit)?,
    aura: MascotAura?,
    compactAura: Boolean,
    controller: MascotController?,
) {
    val context = LocalContext.current
    val density = LocalDensity.current
    val meta = sheet.meta
    val scope = rememberCoroutineScope()

    val animator = remember(sheet) { MascotAnimator() }
    val player = remember(sheet) { MascotClipPlayer(meta.toPlayerClips()) }
    val cache = remember(sheet) { SpritePainterCache() }
    val fx = remember(aura != null, compactAura, reducedMotion) {
        aura?.let { AuraFx(it, compactAura, reducedMotion) }
    }
    val pose = remember { MascotPose() }
    val onTapState = rememberUpdatedState(onTap)

    // estado do desenho (escrito pelo laço de quadros, lido dentro do Canvas): só invalida o desenho, sem recomposição.
    // O tick só sobe quando algo que se vê mudou (quadro, clipe, pose, passo da aura), não a cada vsync.
    val tick = remember { mutableIntStateOf(0) }
    val loadedTick = remember(sheet) { mutableIntStateOf(0) }
    val draw = remember(sheet) { DrawState(meta.clips.keys.firstOrNull { it == MascotClipNames.IDLE } ?: meta.clips.keys.first()) }
    // clipes já pedidos (ou em carga): só a thread principal mexe; o pedido é marcado ANTES do launch
    val requested = remember(sheet) { HashSet<String>() }

    var visible by remember { mutableStateOf(true) }
    var resumed by remember { mutableStateOf(true) }
    val area = remember { floatArrayOf(0f, 0f) }
    val screenHeightPx = context.resources.displayMetrics.heightPixels
    // pausa quando o app sai da tela (STOP), não num simples PAUSE (diálogo, multi-janela, permissão)
    LifecycleEventEffect(Lifecycle.Event.ON_STOP) { resumed = false }
    LifecycleEventEffect(Lifecycle.Event.ON_START) { resumed = true }

    SideEffect {
        player.mood = mood
        player.reducedMotion = reducedMotion
        animator.reducedMotion = reducedMotion
        animator.flipThreshold = with(density) { 22.dp.toPx() }
        if (fx != null) {
            fx.mood = mood
            if (aura != null) fx.aura = aura
        }
    }

    // controller: clipes disponíveis e dono (a cena antiga não limpa o estado da nova na troca de skin)
    DisposableEffect(controller, sheet) {
        controller?.let {
            it.clipNames = meta.clips.keys
            it.loaded = true
            it.owner = sheet
        }
        onDispose {
            if (controller != null && controller.owner === sheet) {
                controller.owner = null
                controller.talk.cancel()
                controller.loaded = false
                controller.clipNames = emptySet()
            }
        }
    }

    fun requestLoad(clip: String) {
        if (meta.clip(clip) == null || sheet.isLoaded(clip) || sheet.wasRequested(clip)) return
        if (!requested.add(clip)) return
        scope.launch {
            try {
                if (loadClip(sheet, clip)) loadedTick.intValue++
            } finally {
                requested.remove(clip) // falhou: sheet.wasRequested impede insistir; solto pelo LRU: pode voltar
            }
        }
    }

    // o idle (quadro de repouso) primeiro; depois o que a saudação/fala/toque vão usar
    LaunchedEffect(sheet) {
        requested.add(MascotClipNames.IDLE)
        loadClip(sheet, MascotClipNames.IDLE)
        requested.remove(MascotClipNames.IDLE)
        loadedTick.intValue++
        tick.intValue++
        for (c in PREFETCH) {
            if (meta.clip(c) != null) {
                requested.add(c)
                loadClip(sheet, c)
                requested.remove(c)
                loadedTick.intValue++
            }
        }
    }

    LaunchedEffect(exiting) { if (exiting) animator.startExit() }

    // laço de quadros: pausado fora da tela / segundo plano. Com "remover animações" ele NÃO para: quando tudo assentou,
    // o tempo da animação/aura não avança e o laço só vigia (a cada IDLE_POLL_MS) toque, controller, humor e aura.
    LaunchedEffect(sheet, fx, visible, resumed, reducedMotion, exiting) {
        if (!visible || !resumed) return@LaunchedEffect
        var last = 0L
        var auraAcc = 0f
        while (true) {
            val dt: Float
            if (reducedMotion && !exiting && animator.isSettled) {
                delay(IDLE_POLL_MS)
                last = 0L
                dt = 0f
            } else {
                val frameNanos = withFrameNanos { it }
                if (!RitmoQuadros.palco.desenhar(frameNanos)) continue
                dt = if (last == 0L) 0f else (frameNanos - last) / 1_000_000_000f
                last = frameNanos
            }
            var dirty = false

            val p = animator.update(dt)
            if (pose.offsetY != p.offsetY || pose.scaleX != p.scaleX || pose.scaleY != p.scaleY ||
                pose.flipX != p.flipX || pose.alpha != p.alpha || pose.glow != p.glow
            ) {
                pose.offsetY = p.offsetY; pose.scaleX = p.scaleX; pose.scaleY = p.scaleY
                pose.flipX = p.flipX; pose.alpha = p.alpha; pose.glow = p.glow
                dirty = true
            }

            if (controller != null) {
                player.talking = !reducedMotion && controller.talk.isTalking
                controller.talk.update(dt)
                controller.drain(player)
            }
            val fr = player.update(dt)
            val clip = meta.clip(fr.curName)
            if (clip != null) {
                if (!sheet.isLoaded(clip.name)) requestLoad(clip.name)
                val frame = clip.frameAt(fr.curTime)
                // enquanto a tira do clipe novo carrega, segue o último quadro que já estava na tela
                if (sheet.isLoaded(clip.name) && (draw.clip != clip.name || draw.frame != frame)) {
                    draw.clip = clip.name
                    draw.frame = frame
                    draw.liftArt = clip.liftAt(frame)
                    sheet.use(clip.name)
                    dirty = true
                }
            }

            if (fx != null) {
                val g = SpriteLayout.fit(area[0], area[1], meta.cel, meta.peY, meta.alturaPx, sheet.box)
                val liftPx = draw.liftArt * g.scale + pose.offsetY * g.size
                if (reducedMotion) {
                    if (kotlin.math.abs(liftPx - fx.liftPx) >= 1f) fx.update(0f, liftPx)
                } else {
                    // a aura anda em passos fixos de 1/20 s (e a elevação acompanha o sprite a cada quadro)
                    fx.setLift(liftPx)
                    auraAcc += dt
                    if (auraAcc >= AURA_STEP_SEC) {
                        fx.update(auraAcc, liftPx)
                        auraAcc = 0f
                    }
                }
                if (fx.rev != draw.auraRev) {
                    draw.auraRev = fx.rev
                    dirty = true
                }
                // pouso: a elevação cruzou o limiar PARA BAIXO
                val landing = meta.alturaPx * JUMP_LIFT_BODY
                if (draw.lastLiftArt > landing && draw.liftArt <= landing) fx.pulse(0.6f)
            }
            draw.lastLiftArt = draw.liftArt
            if (dirty) tick.intValue++
        }
    }

    Box(
        modifier = modifier
            .onGloballyPositioned { c ->
                val b = c.boundsInWindow()
                area[0] = c.size.width.toFloat()
                area[1] = c.size.height.toFloat()
                visible = c.isAttached && b.bottom > 0f && b.top < screenHeightPx && b.width > 0f
            }
            .then(
                if (interactive) {
                    Modifier
                        .pointerInput(animator, fx, player) {
                            detectTapGestures(onTap = {
                                animator.tap()
                                fx?.pulse(1f)
                                player.tap()
                                onTapState.value?.invoke()
                            })
                        }
                        .pointerInput(animator) {
                            detectHorizontalDragGestures(
                                onDragStart = { animator.dragBegin() },
                                onDragEnd = { animator.dragEnd() },
                                onDragCancel = { animator.dragEnd() },
                                onHorizontalDrag = { change, dx ->
                                    change.consume()
                                    animator.dragMove(dx)
                                },
                            )
                        }
                } else Modifier,
            ),
    ) {
        Canvas(Modifier.fillMaxSize()) {
            tick.intValue // lê o estado: cada quadro do laço invalida só este desenho
            loadedTick.intValue
            drawMascot(
                sheet = sheet,
                cache = cache,
                clip = draw.clip,
                frame = draw.frame,
                pose = pose,
                liftArtPx = draw.liftArt,
                fx = fx,
            )
        }
    }
}

private class DrawState(initial: String) {
    var clip = initial
    var frame = 0
    var liftArt = 0f
    var lastLiftArt = 0f

    /** Versão da aura que já foi vista pelo laço (para saber se há desenho novo). */
    var auraRev = -1
}

/** Elevação (frações da altura do corpo) abaixo da qual o pulo "pousou" e dá o pulso da aura. */
private const val JUMP_LIFT_BODY = 0.10f

/** Passo da simulação/desenho da aura (20 por segundo). */
private const val AURA_STEP_SEC = 1f / 20f

/** Intervalo de vigia do laço com "remover animações" quando tudo assentou. */
private const val IDLE_POLL_MS = 100L

/**
 * Cena do puppet 2.5D: uma ilustração única deformada por malha ([drawPuppet]). Mantém tudo o que a cena de quadros faz:
 * toque (squash + pulso da aura + clipe feliz), arrastar para espelhar, controller (eventos, teste, fala), pausa fora da
 * tela / segundo plano, "remover animações" (pose parada, sem partículas). O [MascotClipPlayer] escolhe o estado.
 */
@Composable
private fun MascotPuppetScene(
    sprite: PuppetSprite,
    modifier: Modifier,
    mood: MascotMood,
    interactive: Boolean,
    exiting: Boolean,
    reducedMotion: Boolean,
    onTap: (() -> Unit)?,
    aura: MascotAura?,
    compactAura: Boolean,
    controller: MascotController?,
    placement: PuppetPlacement?,
    ambiente: Ambiente?,
    periodo: PeriodoDia?,
    tema: String,
    mundo: MundoCena?,
    estacao: Estacao,
) {
    val context = LocalContext.current
    val density = LocalDensity.current
    val meta = sprite.meta
    // perfil de movimento do rig (quadrupede, sentado, bipede, slime, serpente) e se voa; sem rig = o piloto
    val perfil = remember(sprite) { sprite.rig?.perfil ?: PuppetPerfil.QUADRUPEDE }
    val clips = remember(sprite) { PuppetStates.playerClips(perfil) }

    val animator = remember(sprite) { MascotAnimator() }
    val player = remember(sprite) { MascotClipPlayer(clips) }
    val puppet = remember(sprite) { PuppetAnimator(meta, perfil = perfil) }
    // malha desenhada direto no canvas nativo, sem alocar Vertices por quadro (ver PuppetMeshNativo)
    val painter = remember(sprite) { puppetMeshNativo = PuppetMeshNativo; PuppetPainter(sprite) }
    val fx = remember(aura != null, compactAura, reducedMotion) {
        aura?.let { AuraFx(it, compactAura, reducedMotion) }
    }
    val pose = remember { MascotPose() }
    val onTapState = rememberUpdatedState(onTap)
    val tick = remember { mutableIntStateOf(0) }
    val draw = remember(sprite) { PuppetDrawState() }

    var visible by remember { mutableStateOf(true) }
    var resumed by remember { mutableStateOf(true) }
    val area = remember { floatArrayOf(0f, 0f) }
    val screenHeightPx = context.resources.displayMetrics.heightPixels
    LifecycleEventEffect(Lifecycle.Event.ON_STOP) { resumed = false }
    LifecycleEventEffect(Lifecycle.Event.ON_START) { resumed = true }

    SideEffect {
        player.mood = mood
        player.reducedMotion = reducedMotion
        puppet.reducedMotion = reducedMotion
        animator.reducedMotion = reducedMotion
        animator.flipThreshold = with(density) { 22.dp.toPx() }
        draw.compact = compactAura
        draw.reduced = reducedMotion
        draw.ambiente = ambiente
        draw.periodo = periodo
        draw.tema = tema
        draw.estacao = estacao
        if (fx != null) {
            fx.mood = mood
            if (aura != null) fx.aura = aura
        }
    }

    DisposableEffect(controller, sprite) {
        controller?.let {
            // só os estados que a skin tem: Voar some para quem não voa (PuppetStates.estadosDisponiveis)
            it.clipNames = PuppetStates.estadosDisponiveis(perfil).toSet()
            it.alturaFrac = meta.altura.toFloat() / meta.tam
            it.loaded = true
            it.owner = sprite
        }
        onDispose {
            if (controller != null && controller.owner === sprite) {
                controller.owner = null
                controller.talk.cancel()
                controller.loaded = false
                controller.clipNames = emptySet()
            }
        }
    }

    LaunchedEffect(exiting) { if (exiting) animator.startExit() }

    LaunchedEffect(sprite, fx, painter, visible, resumed, reducedMotion, exiting) {
        if (!visible || !resumed) return@LaunchedEffect
        var last = 0L
        var auraAcc = 0f
        var lastLift = 0f
        var lastFlipX = pose.flipX
        var lastEstado = ""
        var lastTempo = 0f
        while (true) {
            val dt: Float
            if (reducedMotion && !exiting && animator.isSettled) {
                delay(IDLE_POLL_MS)
                last = 0L
                dt = 0f
            } else {
                val frameNanos = withFrameNanos { it }
                if (!RitmoQuadros.palco.desenhar(frameNanos)) continue
                dt = if (last == 0L) 0f else (frameNanos - last) / 1_000_000_000f
                last = frameNanos
                // mesmo relógio do MascotBackgroundView, para a luz do dragão acompanhar a do cenário
                draw.luzT = ((frameNanos / 1_000_000_000.0) % CENARIO_CICLO_S).toFloat()
            }
            var dirty = !reducedMotion
            val p = animator.update(dt)
            if (pose.offsetY != p.offsetY || pose.scaleX != p.scaleX || pose.scaleY != p.scaleY ||
                pose.flipX != p.flipX || pose.alpha != p.alpha || pose.glow != p.glow
            ) {
                pose.offsetY = p.offsetY; pose.scaleX = p.scaleX; pose.scaleY = p.scaleY
                pose.flipX = p.flipX; pose.alpha = p.alpha; pose.glow = p.glow
                dirty = true
            }
            var talk = -1f
            if (controller != null) {
                player.talking = !reducedMotion && controller.talk.isTalking
                controller.talk.update(dt)
                if (player.talking) talk = controller.talk.opening
                controller.drain(player)
            }
            val fr = player.update(dt)
            puppet.input.talk = talk
            if (mundo != null) {
                // locomoção: o corpo anda na velocidade do pé de apoio (tempo de ANIMAÇÃO decorrido), vira nas pontas e voa
                if (pose.flipX != lastFlipX) { mundo.loco.esquerda = pose.flipX; lastFlipX = pose.flipX }
                val dAnim = if (fr.curName == lastEstado) Locomocao.dtCiclo(lastTempo, fr.curTime, PuppetStates.duration(fr.curName, perfil)) else 0f
                lastEstado = fr.curName; lastTempo = fr.curTime
                mundo.loco.perfil = perfil
                mundo.loco.atualizar(dt, dAnim, PuppetStates.efetivo(fr.curName, perfil), reducedMotion, puppet.mezcla)
                puppet.setFlip(mundo.loco.esquerda)
            } else {
                puppet.setFlip(pose.flipX)
            }
            puppet.update(dt, fr.curName, fr.curTime)
            if (mundo != null) {
                puppet.pose.lift += mundo.loco.elevacaoSprite()
                val liftMundo = (puppet.pose.lift * CenarioGeom.ESCALA_SPRITE).coerceAtLeast(0f)
                mundo.camera.atualizar(dt, mundo.loco.x, Mundo.Y_CHAO - liftMundo - ALTURA_CORPO_MUNDO / 2f, reducedMotion)
                mundo.quadro()
                dirty = true
            }
            draw.talk = talk
            if (reducedMotion && !draw.drawnOnce) { draw.drawnOnce = true; dirty = true }
            val amb = draw.ambiente
            val per = draw.periodo
            draw.luz = if (amb != null && per != null) draw.estacao.ajusteLuz(luzCena(amb, per, draw.luzT, CENARIO_CICLO_S, reducedMotion, mundo?.posicaoLuz(), draw.tema)) else null

            if (fx != null) {
                val g = PuppetLayout.fit(area[0], area[1], meta, mundo?.placement() ?: placement)
                val liftPx = puppetLiftPx(puppet.pose, pose, g.scale, meta.tam)
                if (reducedMotion) {
                    if (kotlin.math.abs(liftPx - fx.liftPx) >= 1f) fx.update(0f, liftPx)
                } else {
                    fx.setLift(liftPx)
                    auraAcc += dt
                    if (auraAcc >= AURA_STEP_SEC) {
                        fx.update(auraAcc, liftPx)
                        auraAcc = 0f
                    }
                }
                if (fx.rev != draw.auraRev) { draw.auraRev = fx.rev; dirty = true }
                val landing = meta.altura * JUMP_LIFT_BODY * g.scale
                if (lastLift > landing && liftPx <= landing) fx.pulse(0.6f)
                lastLift = liftPx
            }
            if (dirty) tick.intValue++
        }
    }

    Box(
        modifier = modifier
            .onGloballyPositioned { c ->
                val b = c.boundsInWindow()
                area[0] = c.size.width.toFloat()
                area[1] = c.size.height.toFloat()
                visible = c.isAttached && b.bottom > 0f && b.top < screenHeightPx && b.width > 0f
                draw.drawnOnce = false
            }
            .then(
                if (interactive) {
                    Modifier
                        .pointerInput(animator, fx, player) {
                            detectTapGestures(onTap = {
                                animator.tap()
                                fx?.pulse(1f)
                                player.tap()
                                onTapState.value?.invoke()
                            })
                        }
                        .pointerInput(animator) {
                            detectHorizontalDragGestures(
                                onDragStart = { animator.dragBegin() },
                                onDragEnd = { animator.dragEnd() },
                                onDragCancel = { animator.dragEnd() },
                                onHorizontalDrag = { change, dx ->
                                    change.consume()
                                    animator.dragMove(dx)
                                },
                            )
                        }
                } else Modifier,
            ),
    ) {
        Canvas(Modifier.fillMaxSize()) {
            tick.intValue
            drawPuppet(
                painter = painter,
                pose = puppet.pose,
                state = puppet.state,
                stateTime = puppet.stateTime,
                clock = puppet.clock,
                talk = draw.talk,
                mascotPose = pose,
                aura = fx,
                reducedMotion = draw.reduced,
                compact = draw.compact,
                placement = mundo?.placement() ?: placement,
                luz = draw.luz,
            )
        }
    }
}

/** Altura aproximada do corpo do dragão em px de mundo (a câmera mira no centro dele). */
private const val ALTURA_CORPO_MUNDO = 140f

private class PuppetDrawState {
    var ambiente: Ambiente? = null
    var periodo: PeriodoDia? = null
    var tema: String = TEMA_PADRAO
    var estacao: Estacao = Estacao.PADRAO
    var luzT = 0f
    var luz: LuzCena? = null
    var talk = -1f
    var compact = false
    var reduced = false
    var auraRev = -1
    var drawnOnce = false
}
