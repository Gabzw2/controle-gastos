package br.casal.gastos.mascot

import android.content.Context
import android.provider.Settings
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import com.google.android.filament.ColorGrading
import com.google.android.filament.Engine
import com.google.android.filament.ToneMapper
import kotlin.math.sqrt
import io.github.sceneview.Scene
import io.github.sceneview.collision.HitResult
import io.github.sceneview.math.Direction
import io.github.sceneview.math.Position
import io.github.sceneview.math.Rotation
import io.github.sceneview.math.Scale
import io.github.sceneview.math.Transform
import io.github.sceneview.node.ModelNode
import io.github.sceneview.node.Node
import io.github.sceneview.rememberCameraNode
import io.github.sceneview.rememberEngine
import io.github.sceneview.rememberEnvironmentLoader
import io.github.sceneview.rememberMainLightNode
import io.github.sceneview.rememberModelLoader
import io.github.sceneview.rememberView
import kotlinx.coroutines.delay
import kotlin.math.abs
import kotlin.math.max
import io.github.sceneview.math.Color as FilamentColor

/** True quando o usuário desligou as animações do sistema (ANIMATOR_DURATION_SCALE == 0). */
fun isSystemAnimationOff(context: Context): Boolean = runCatching {
    Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f
}.getOrDefault(false)

@Composable
fun rememberReducedMotion(): Boolean {
    val context = LocalContext.current
    var reduced by remember { mutableStateOf(isSystemAnimationOff(context)) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { reduced = isSystemAnimationOff(context) }
    return reduced
}

/**
 * Mascote 3D (SceneView/Filament) com fundo transparente, halo suave e sombra de contato em Compose.
 *
 * - Modelos com esqueleto (glTF animations "idle", "feliz", "acenar", "triste", "atencao", "andar", gerados por
 *   tools/mascotes/animar_blender.py): toca "idle" em loop e troca com crossfade (Animator do Filament) para "feliz"
 *   no toque, "triste" quando [mood] é SAD e "atencao" de tempos em tempos quando há pendentes ([MascotClipPlayer]).
 * - Modelos sem animações: animação procedural de fallback (respiração com squash & stretch, balanço, pulinhos,
 *   toque com pulo e giro de 360°) em [MascotAnimator].
 * - [controller] (opcional): fala com lip-sync (o balão alimenta `controller.talk`; abre/fecha o nó "mandibula" em X ou
 *   a escala Y do nó "boca", e toca o clipe "falar" se existir), eventos (surpreso, comemorar, bravo, pensar...) e
 *   "testar animação". Sem toque por ~40 s o mascote dorme (clipe "dormir"); toques repetidos o deixam tímido.
 * - Em ambos: piscadas (nós "olho_e"/"olho_d"), arrastar na horizontal gira, com inércia e volta suave.
 * - [mood] muda o temperamento do idle. Troca de [file]: o atual encolhe com giro e o novo aparece com pop.
 * - Respeita "remover animações" do sistema e pausa quando está fora da tela / app em segundo plano.
 * - [aura] (opcional): aura em Compose desenhada atrás do mascote ([MascotAuraLayer]); dá um pulso ao toque/pulo.
 *   [auraPulse] permite disparar o pulso de fora; [compactAura] usa a versão menor (menos partículas).
 *
 * Se o arquivo não existir ou o modelo falhar ao carregar, mostra um emoji.
 * Cuidado: cada MascotView cria um Engine do Filament; use no máximo 1 ou 2 por tela.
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
    auraPulse: AuraPulse? = null,
    compactAura: Boolean = false,
    controller: MascotController? = null,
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
                delay(if (reduced) 0L else 300L)
            }
            shown = file
            exiting = false
        }
    }

    val current = shown
    val available = remember(current) {
        current != null && try {
            context.assets.open(current).close()
            true
        } catch (e: Exception) {
            false
        }
    }
    var failed by remember(current) { mutableStateOf(false) }

    if (current == null || !available || failed) {
        MascotFallback(fallbackEmoji, reduced, modifier, aura, mood, auraPulse, compactAura)
    } else {
        // key(current): destrói o Engine anterior por completo ao trocar de modelo.
        key(current) {
            MascotScene(
                file = current,
                modifier = modifier,
                mood = mood,
                interactive = interactive,
                exiting = exiting,
                reducedMotion = reduced,
                onTap = onTap,
                aura = aura,
                auraPulse = auraPulse,
                compactAura = compactAura,
                controller = controller,
                onError = { failed = true },
            )
        }
    }
}

@Composable
private fun MascotFallback(
    emoji: String,
    reduced: Boolean,
    modifier: Modifier,
    aura: MascotAura?,
    mood: MascotMood,
    auraPulse: AuraPulse?,
    compactAura: Boolean,
) {
    val transition = rememberInfiniteTransition(label = "mascotFallback")
    val breath by transition.animateFloat(
        initialValue = 1f,
        targetValue = if (reduced) 1f else 1.07f,
        animationSpec = infiniteRepeatable(tween(1700, easing = FastOutSlowInEasing), RepeatMode.Reverse),
        label = "breath",
    )
    Box(modifier = modifier, contentAlignment = Alignment.Center) {
        if (aura != null) {
            MascotAuraLayer(
                aura = aura,
                modifier = Modifier.fillMaxSize(),
                mood = mood,
                pulse = auraPulse,
                compact = compactAura,
                reducedMotion = reduced,
            )
        }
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

/** Escala o eixo Y local dos nós de olho para piscar (preserva a posição original). */
private class EyeRig(private val engine: Engine, entities: List<Int>) {
    private class Eye(val instance: Int, val base: FloatArray, val out: FloatArray)

    private val eyes: List<Eye> = entities.filter { it != 0 }.mapNotNull { entity ->
        val tm = engine.transformManager
        if (!tm.hasComponent(entity)) return@mapNotNull null
        val ti = tm.getInstance(entity)
        val base = FloatArray(16)
        tm.getTransform(ti, base)
        Eye(ti, base, FloatArray(16))
    }
    private var last = 1f

    val isEmpty get() = eyes.isEmpty()

    fun apply(scaleY: Float) {
        if (eyes.isEmpty() || abs(scaleY - last) < 0.004f) return
        last = scaleY
        val tm = engine.transformManager
        for (e in eyes) {
            System.arraycopy(e.base, 0, e.out, 0, 16)
            // coluna 1 (índices 4..7) = eixo Y local
            for (i in 4..7) e.out[i] = e.base[i] * scaleY
            tm.setTransform(e.instance, e.out)
        }
    }
}

/**
 * Boca do mascote: o nó "mandibula" (bico/focinho, pivô na dobradiça) gira em X; o nó "boca" (slime) escala em Y.
 * Aplica sobre a transformação de repouso do nó, então a origem (pivô) e a posição do modelo ficam como no glb.
 * Os contornos (`contorno_mandibula`/`contorno_boca`) são filhos do nó e acompanham sozinhos.
 */
private class MouthRig(private val engine: Engine, jaw: Int, mouth: Int) {
    private class Part(val instance: Int, val rest: FloatArray, val out: FloatArray)

    private fun part(entity: Int): Part? {
        val tm = engine.transformManager
        if (entity == 0 || !tm.hasComponent(entity)) return null
        val ti = tm.getInstance(entity)
        val rest = FloatArray(16)
        tm.getTransform(ti, rest)
        return Part(ti, rest, FloatArray(16))
    }

    private val jaw = part(jaw)
    private val mouth = part(mouth)
    private var last = -1f

    val isEmpty get() = jaw == null && mouth == null

    fun apply(open: Float) {
        if (isEmpty || abs(open - last) < 0.003f) return
        last = open
        val tm = engine.transformManager
        jaw?.let {
            MouthMath.rotateX(it.rest, MouthMath.jawAngle(open), it.out)
            tm.setTransform(it.instance, it.out)
        }
        mouth?.let {
            MouthMath.setScaleY(it.rest, MouthMath.bocaScaleY(open), it.out)
            tm.setTransform(it.instance, it.out)
        }
    }
}

/** Lê o nó "raiz" do esqueleto: quanto ele sobe (pulo) e achata (squash) para a sombra de contato acompanhar o clipe. */
private class RootProbe(private val engine: Engine, entity: Int, private val modelScale: Float) {
    private val inst: Int
    private val baseY: Float
    private val baseW: Float
    private val buf = FloatArray(16)
    val isEmpty: Boolean

    init {
        val tm = engine.transformManager
        if (entity != 0 && tm.hasComponent(entity)) {
            inst = tm.getInstance(entity)
            tm.getTransform(inst, buf)
            baseY = buf[13]
            baseW = width()
            isEmpty = false
        } else {
            inst = 0; baseY = 0f; baseW = 1f; isEmpty = true
        }
    }

    private fun width() = sqrt(buf[0] * buf[0] + buf[1] * buf[1] + buf[2] * buf[2])

    /** Elevação do mascote em unidades do mundo. */
    fun lift(): Float {
        if (isEmpty) return 0f
        engine.transformManager.getTransform(inst, buf)
        return (buf[13] - baseY) * modelScale
    }

    /** Largura relativa (squash & stretch) do corpo. */
    fun widthScale(): Float = if (isEmpty || baseW <= 0f) 1f else (width() / baseW)
}

private class SceneRig(
    val pivot: Node,
    val model: ModelNode,
    val eyes: EyeRig,
    val mouth: MouthRig,
    /** Não nulo quando o modelo tem animações glTF (esqueleto); nulo = animação procedural. */
    val clips: MascotClipPlayer?,
    val root: RootProbe,
    /** Modelo toon (unlit + contorno `contorno_*`): a cor sai exatamente da rampa, sem luz e sem tone mapping. */
    val toon: Boolean,
)

private class TouchState {
    var downX = 0f
    var downY = 0f
    var lastX = 0f
    var dragging = false
    var cancelled = false
}

@Composable
private fun MascotScene(
    file: String,
    modifier: Modifier,
    mood: MascotMood,
    interactive: Boolean,
    exiting: Boolean,
    reducedMotion: Boolean,
    onTap: (() -> Unit)?,
    aura: MascotAura?,
    auraPulse: AuraPulse?,
    compactAura: Boolean,
    controller: MascotController?,
    onError: () -> Unit,
) {
    val context = LocalContext.current
    // A ordem importa: o que é declarado depois é destruído antes (nós antes do Engine).
    val engine = rememberEngine()
    // Materiais toon são unlit: a luz não os afeta, mas o SceneView liga o tone mapper FILMIC por padrão, que mudaria as
    // cores da rampa. Para toon usamos tone mapping linear. Declarado ANTES da View para ser destruído DEPOIS dela.
    val toonGrading = remember(engine) { ColorGrading.Builder().toneMapper(ToneMapper.Linear()).build(engine) }
    DisposableEffect(toonGrading) { onDispose { runCatching { engine.destroyColorGrading(toonGrading) } } }
    val modelLoader = rememberModelLoader(engine)
    val environmentLoader = rememberEnvironmentLoader(engine)
    val view = rememberView(engine)
    // Ambiente (IBL "neutral") é o padrão do SceneView: é criado pelo próprio Scene (isOpaque = false).
    val cameraNode = rememberCameraNode(engine) {
        focalLength = MascotStage.FOCAL_MM
        position = Position(0f, MascotStage.cameraY, MascotStage.cameraZ)
        lookAt(Position(0f, MascotStage.TARGET_Y, 0f), smooth = false)
    }
    val mainLight = rememberMainLightNode(engine) {
        // luz quente suave vinda da frente, de cima e um pouco da direita (a frente do modelo olha para +Z)
        color = FilamentColor(1f, 0.93f, 0.82f, 1f)
        intensity = 105_000f
        lightDirection = Direction(-0.35f, -0.55f, -1f)
    }

    // pivô (nos pés: pula, gira, inclina, faz squash & stretch) -> ModelNode (centrado em X/Z, base no pivô)
    val rig = remember(modelLoader, file) {
        try {
            val instance = modelLoader.createModelInstance(file)
            val model = ModelNode(instance, autoAnimate = false)
            val ext = model.extents
            val maxExtent = max(ext.x, max(ext.y, ext.z))
            val s = if (maxExtent > 0f) MascotStage.MODEL_SIZE / maxExtent else 1f
            model.scale = Scale(s)
            val c = model.center
            model.position = Position(-c.x * s, -(c.y - ext.y / 2f) * s, -c.z * s)
            val pivot = Node(engine)
            pivot.position = Position(0f, MascotStage.GROUND_Y, 0f)
            pivot.addChildNode(model)
            val asset = model.model
            val eyes = EyeRig(
                engine,
                listOf(asset.getFirstEntityByName("olho_e"), asset.getFirstEntityByName("olho_d")),
            )
            val mouth = MouthRig(
                engine,
                asset.getFirstEntityByName("mandibula"),
                asset.getFirstEntityByName("boca"),
            )
            // clipes glTF (esqueleto): nome -> (índice, duração). Sem "idle" usamos a animação procedural.
            val filAnimator = model.animator
            val clipMap = buildMap {
                for (i in 0 until filAnimator.animationCount) {
                    put(filAnimator.getAnimationName(i).orEmpty(), MascotClip(i, filAnimator.getAnimationDuration(i)))
                }
            }
            val player = if (clipMap.containsKey(MascotClipNames.IDLE)) MascotClipPlayer(clipMap) else null
            val sceneRig = SceneRig(pivot, model, eyes, mouth, player, RootProbe(engine, asset.getFirstEntityByName("raiz"), s),
                toon = asset.getFirstEntityByName("contorno_corpo") != 0)
            controller?.let {
                it.clipNames = clipMap.keys
                it.hasMouth = !mouth.isEmpty
                it.loaded = true
                it.owner = sceneRig
            }
            sceneRig
        } catch (e: Throwable) {
            null
        }
    }

    LaunchedEffect(rig) { if (rig == null) onError() }
    // modelo fora de cena (troca de skin): o controller volta a "não carregado" e a fala para
    DisposableEffect(controller, rig) {
        onDispose {
            // só limpa se o controller ainda é desta cena (a cena nova da troca de skin já pode ter assumido)
            if (controller != null && controller.owner === rig) {
                controller.owner = null
                controller.talk.cancel()
                controller.loaded = false; controller.clipNames = emptySet(); controller.hasMouth = false
            }
        }
    }

    DisposableEffect(rig) {
        onDispose {
            runCatching { rig?.model?.destroy() }
            runCatching { rig?.pivot?.destroy() }
        }
    }

    val isToon = rig?.toon == true
    SideEffect { if (isToon && view.colorGrading !== toonGrading) view.colorGrading = toonGrading }

    val childNodes = remember(rig) { rig?.let { listOf(it.pivot) } ?: emptyList() }
    val animator = remember(rig) { MascotAnimator() }
    SideEffect {
        animator.mood = mood
        animator.reducedMotion = reducedMotion
        animator.skeletal = rig?.clips != null
        rig?.clips?.let { it.mood = mood; it.reducedMotion = reducedMotion }
    }
    LaunchedEffect(exiting) { if (exiting) animator.startExit() }

    // visibilidade (rolou para fora da tela?) -> congela a animação
    var visible by remember { mutableStateOf(true) }
    val screenHeightPx = context.resources.displayMetrics.heightPixels
    val frameClock = remember { longArrayOf(0L) }
    val sceneViewHolder = remember { arrayOfNulls<View>(1) }

    // sombra de contato: encolhe/clareia quando o mascote pula
    val shadowLift = remember { mutableFloatStateOf(0f) }
    val shadowWidth = remember { mutableFloatStateOf(1f) }
    // pulso da aura (toque e início de pulo) e última elevação vista (para detectar o início do pulo)
    val pulse = auraPulse ?: remember { AuraPulse() }
    val lastLift = remember { floatArrayOf(0f) }
    val haloColor = MaterialTheme.colorScheme.primary
    val auraOn = aura != null && !aura.isNone
    val slop = remember { ViewConfiguration.get(context).scaledTouchSlop.toFloat() }
    val touch = remember { TouchState() }

    val touchHandler: (MotionEvent, HitResult?) -> Boolean = { e, _ ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> {
                    touch.downX = e.x; touch.downY = e.y; touch.lastX = e.x
                    touch.dragging = false; touch.cancelled = false
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = e.x - touch.downX
                    val dy = e.y - touch.downY
                    if (!touch.dragging && abs(dx) > slop && abs(dx) > abs(dy)) {
                        touch.dragging = true
                        animator.dragBegin()
                        sceneViewHolder[0]?.parent?.requestDisallowInterceptTouchEvent(true)
                    } else if (!touch.dragging && abs(dy) > slop * 1.5f) {
                        touch.cancelled = true // rolagem vertical: não conta como toque
                    }
                    if (touch.dragging) {
                        animator.dragMove((e.x - touch.lastX) * DEG_PER_PX)
                        touch.lastX = e.x
                    }
                }
                MotionEvent.ACTION_UP -> {
                    if (touch.dragging) {
                        animator.dragEnd()
                    } else if (!touch.cancelled && abs(e.x - touch.downX) <= slop && abs(e.y - touch.downY) <= slop &&
                        e.eventTime - e.downTime < TAP_TIMEOUT_MS
                    ) {
                        animator.tap()
                        pulse.trigger(1f)
                        rig?.clips?.tap()
                        onTap?.invoke()
                    }
                    touch.dragging = false
                }
                MotionEvent.ACTION_CANCEL -> {
                    if (touch.dragging) animator.dragEnd()
                    touch.dragging = false
                }
            }
            true
    }

    Box(
        modifier = modifier
            .onGloballyPositioned { c ->
                val b = c.boundsInWindow()
                visible = c.isAttached && b.bottom > 0f && b.top < screenHeightPx && b.width > 0f
            }
            .drawBehind {
                // halo suave atrás do mascote (some quando há aura, que traz o próprio halo colorido)
                if (!auraOn) {
                    val center = Offset(size.width / 2f, size.height * 0.52f)
                    val r = minOf(size.width, size.height) * 0.62f
                    drawCircle(
                        brush = Brush.radialGradient(
                            colors = listOf(haloColor.copy(alpha = 0.20f), haloColor.copy(alpha = 0.07f), Color.Transparent),
                            center = center,
                            radius = r,
                        ),
                        radius = r,
                        center = center,
                    )
                }
                // sombra de contato (elipse) no chão
                val lift = shadowLift.floatValue
                val k = 1f / (1f + lift * 2.4f)
                val gx = size.width / 2f
                val gy = size.height * MascotStage.groundScreenFraction()
                val unit = minOf(size.width, size.height) / MascotStage.visibleHeight
                val rad = 0.30f * unit * k * shadowWidth.floatValue
                if (rad > 1f) {
                    scale(scaleX = 1f, scaleY = 0.24f, pivot = Offset(gx, gy)) {
                        drawCircle(
                            brush = Brush.radialGradient(
                                colors = listOf(Color.Black.copy(alpha = 0.34f * k * k), Color.Transparent),
                                center = Offset(gx, gy),
                                radius = rad,
                            ),
                            radius = rad,
                            center = Offset(gx, gy),
                        )
                    }
                }
            },
    ) {
        if (aura != null && rig != null) {
            // atrás do Scene: o SurfaceView transparente do SceneView fica por cima de tudo que é Compose
            MascotAuraLayer(
                aura = aura,
                modifier = Modifier.fillMaxSize(),
                mood = mood,
                pulse = pulse,
                lift = { shadowLift.floatValue },
                compact = compactAura,
                active = visible && !exiting,
                reducedMotion = reducedMotion,
            )
        }
        if (rig != null) {
            Scene(
                modifier = Modifier.fillMaxSize(),
                engine = engine,
                modelLoader = modelLoader,
                environmentLoader = environmentLoader,
                view = view,
                isOpaque = false,
                mainLightNode = mainLight,
                cameraNode = cameraNode,
                childNodes = childNodes,
                cameraManipulator = null,
                onGestureListener = null,
                onTouchEvent = if (interactive) touchHandler else null,
                onViewCreated = { sceneViewHolder[0] = this },
                onFrame = onFrame@{ frameTimeNanos ->
                    if (!visible) {
                        frameClock[0] = 0L
                        return@onFrame
                    }
                    val last = frameClock[0]
                    frameClock[0] = frameTimeNanos
                    val dt = if (last == 0L) 0f else (frameTimeNanos - last) / 1_000_000_000f
                    val pose = animator.update(dt)
                    rig.pivot.transform = Transform(
                        position = Position(0f, MascotStage.GROUND_Y + pose.offsetY, 0f),
                        rotation = Rotation(pose.pitchDeg, pose.yawDeg, pose.rollDeg),
                        scale = Scale(pose.scaleX, pose.scaleY, pose.scaleZ),
                    )
                    var lift = pose.offsetY
                    var width = pose.scaleX
                    rig.clips?.let { player ->
                        // esqueleto: aplica o clipe atual (com crossfade) e atualiza as matrizes dos ossos.
                        // O onFrame do ModelNode roda antes deste callback, por isso atualizamos aqui também.
                        val fr = player.update(dt)
                        val an = rig.model.animator
                        an.applyAnimation(fr.curIndex, fr.curTime)
                        if (fr.isCrossFading) an.applyCrossFade(fr.prevIndex, fr.prevTime, fr.alpha)
                        an.updateBoneMatrices()
                        lift += rig.root.lift()
                        width *= rig.root.widthScale()
                    }
                    rig.eyes.apply(pose.eyeScaleY)
                    if (controller != null) {
                        val open = if (reducedMotion) 0f else controller.talk.update(dt)
                        rig.mouth.apply(open)
                        rig.clips?.let { player ->
                            player.talking = !reducedMotion && controller.talk.isTalking
                            controller.drain(player)
                        }
                    }
                    if (lift > AURA_JUMP_LIFT && lastLift[0] <= AURA_JUMP_LIFT) pulse.trigger(0.6f)
                    lastLift[0] = lift
                    if (abs(shadowLift.floatValue - lift) > 0.002f) shadowLift.floatValue = lift
                    if (abs(shadowWidth.floatValue - width) > 0.004f) shadowWidth.floatValue = width
                },
            )
        }
    }
}

private const val DEG_PER_PX = 0.45f
private const val TAP_TIMEOUT_MS = 350L

/** Elevação (unidades do mundo) a partir da qual contamos um pulo para dar o pulso da aura. */
private const val AURA_JUMP_LIFT = 0.10f
