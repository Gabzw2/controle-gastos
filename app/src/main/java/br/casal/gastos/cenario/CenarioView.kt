package br.casal.gastos.cenario

import android.content.Context
import android.opengl.Matrix
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalContext
import br.casal.gastos.core.cenario.Periodo
import br.casal.gastos.mascot.rememberReducedMotion
import com.google.android.filament.ColorGrading
import com.google.android.filament.Engine
import com.google.android.filament.MaterialInstance
import com.google.android.filament.ToneMapper
import io.github.sceneview.Scene
import io.github.sceneview.math.Direction
import io.github.sceneview.math.Position
import io.github.sceneview.node.ModelNode
import io.github.sceneview.node.Node
import io.github.sceneview.rememberCameraNode
import io.github.sceneview.rememberEngine
import io.github.sceneview.rememberEnvironmentLoader
import io.github.sceneview.rememberMainLightNode
import io.github.sceneview.rememberModelLoader
import io.github.sceneview.rememberView
import io.github.sceneview.math.Color as FilamentColor

/** True se o arquivo existe em assets/. */
fun assetExiste(context: Context, caminho: String): Boolean = try {
    context.assets.open(caminho).close()
    true
} catch (e: Exception) {
    false
}

/**
 * Fundo 3D animado (glb de assets/cenarios/) em SceneView/Filament, opaco.
 *
 * - Toca o clipe "loop" (10 s) continuamente; com [rememberReducedMotion] ligado fica no quadro 0.
 * - Mostra só o nó `periodo_*` de [periodo] (os outros ficam com escala ~0) e multiplica `baseColorFactor` dos
 *   materiais "toon" pela tinta do período ([CenarioStage.tinta]); "toon_luz" nunca é tingido.
 * - [arquivoSazonal] (pacote do evento de hoje): cada `deco_X` é posto na transformação de mundo de `ancora_X`
 *   do cenário, e a animação do pacote toca junto.
 * - Pausa quando está fora da tela. Se o glb não existir ou falhar, desenha um gradiente simples.
 *
 * Cuidado: cada CenarioView cria um Engine do Filament (junto com o do MascotView são 2 por tela).
 */
@Composable
fun CenarioView(
    arquivo: String?,
    periodo: Periodo,
    modifier: Modifier = Modifier,
    arquivoSazonal: String? = null,
) {
    val context = LocalContext.current
    val reduced = rememberReducedMotion()
    val disponivel = remember(arquivo) { arquivo != null && assetExiste(context, arquivo) }
    var falhou by remember(arquivo) { mutableStateOf(false) }
    val sazonal = remember(arquivoSazonal) {
        arquivoSazonal?.takeIf { assetExiste(context, it) }
    }

    if (arquivo == null || !disponivel || falhou) {
        CenarioFallback(periodo, modifier)
    } else {
        // key: destrói o Engine anterior por completo ao trocar de cenário / pacote sazonal.
        key(arquivo, sazonal) {
            CenarioScene(
                arquivo = arquivo,
                sazonal = sazonal,
                periodo = periodo,
                reducedMotion = reduced,
                modifier = modifier,
                onError = { falhou = true },
            )
        }
    }
}

/** Gradiente simples (céu + chão) quando o glb não existe. */
@Composable
private fun CenarioFallback(periodo: Periodo, modifier: Modifier) {
    val (ceu, horizonte, chao) = when (periodo) {
        Periodo.DIA -> Triple(Color(0xFF7EC8F2), Color(0xFFDFF3FB), Color(0xFF9CCB7A))
        Periodo.TARDE -> Triple(Color(0xFFF08A5D), Color(0xFFFBD9A0), Color(0xFFB08A5A))
        Periodo.NOITE -> Triple(Color(0xFF0E1638), Color(0xFF39407A), Color(0xFF2A2F55))
    }
    val chaoFracao = CenarioStage.chaoFracaoTela()
    Box(
        modifier = modifier.background(
            Brush.verticalGradient(
                0f to ceu,
                (chaoFracao - 0.02f) to horizonte,
                (chaoFracao - 0.02f) to chao,
                1f to chao,
            ),
        ),
    )
}

/** Um glb carregado: animação "loop", nós de período, materiais "toon" e (no pacote sazonal) decos presas em âncoras. */
private class CenarioModelo(private val engine: Engine, val node: ModelNode) {
    private class NoPeriodo(val instance: Int, val base: FloatArray, val oculto: FloatArray)
    private class Fixo(val instance: Int, val local: FloatArray)

    private val asset = node.model
    private val animator = node.animator
    private val clip: Int
    private val duracao: Float
    private val nos = HashMap<Periodo, NoPeriodo>()
    private val toon = ArrayList<MaterialInstance>()
    private val fixos = ArrayList<Fixo>()
    private var periodoAtual: Periodo? = null

    init {
        // clipe "loop" (ou o primeiro, se o nome não bater)
        var achado = -1
        for (i in 0 until animator.animationCount) {
            if (animator.getAnimationName(i) == "loop") achado = i
        }
        if (achado < 0 && animator.animationCount > 0) achado = 0
        clip = achado
        duracao = if (achado >= 0) animator.getAnimationDuration(achado) else 0f

        // nós periodo_dia / periodo_tarde / periodo_noite: "ocultar" = escala ~0 mantendo a translação
        val tm = engine.transformManager
        for (p in Periodo.values()) {
            val e = asset.getFirstEntityByName("periodo_${p.name.lowercase()}")
            if (e == 0 || !tm.hasComponent(e)) continue
            val ti = tm.getInstance(e)
            val base = FloatArray(16)
            tm.getTransform(ti, base)
            val oculto = base.copyOf()
            for (i in 0..11) oculto[i] = base[i] * ESCALA_OCULTA
            nos[p] = NoPeriodo(ti, base, oculto)
        }

        // materiais "toon" (tingidos); "toon_luz" (céu, luzes, telas...) fica de fora
        val rm = engine.renderableManager
        for (e in asset.entities) {
            if (e == 0 || !rm.hasComponent(e)) continue
            val ri = rm.getInstance(e)
            for (prim in 0 until rm.getPrimitiveCount(ri)) {
                val mi = rm.getMaterialInstanceAt(ri, prim)
                val nome = runCatching { mi.name }.getOrNull().orEmpty()
                if (nome.startsWith("toon") && !nome.startsWith("toon_luz")) toon += mi
            }
        }
    }

    /** Mostra só o [periodo] e aplica a tinta. Idempotente. */
    fun aplicarPeriodo(periodo: Periodo) {
        if (periodo == periodoAtual) return
        periodoAtual = periodo
        val t = CenarioStage.tinta(periodo)
        for (mi in toon) mi.setParameter("baseColorFactor", t[0], t[1], t[2], 1f)
        reafirmar()
    }

    /** Põe `deco_[nome]` na transformação de mundo [mundo] (a da `ancora_[nome]` do cenário). */
    fun fixarEm(nome: String, mundo: FloatArray) {
        val tm = engine.transformManager
        val e = asset.getFirstEntityByName("deco_$nome")
        if (e == 0 || !tm.hasComponent(e)) return
        val ti = tm.getInstance(e)
        val local = FloatArray(16)
        val pai = tm.getParent(ti)
        var ok = false
        if (pai != 0 && tm.hasComponent(pai)) {
            val pm = FloatArray(16)
            val inv = FloatArray(16)
            tm.getWorldTransform(tm.getInstance(pai), pm)
            if (Matrix.invertM(inv, 0, pm, 0)) {
                Matrix.multiplyMM(local, 0, inv, 0, mundo, 0)
                ok = true
            }
        }
        if (!ok) System.arraycopy(mundo, 0, local, 0, 16)
        fixos += Fixo(ti, local)
        tm.setTransform(ti, local)
    }

    /** Transformação de mundo da entidade [nome] (ex.: "ancora_parede") ou null. */
    fun mundoDe(nome: String): FloatArray? {
        val tm = engine.transformManager
        val e = asset.getFirstEntityByName(nome)
        if (e == 0 || !tm.hasComponent(e)) return null
        val m = FloatArray(16)
        tm.getWorldTransform(tm.getInstance(e), m)
        return m
    }

    /** Aplica o quadro do clipe no instante [tempo] (s, em loop). */
    fun animar(tempo: Float) {
        if (clip >= 0) {
            val t = if (duracao > 0f) tempo % duracao else 0f
            animator.applyAnimation(clip, t)
            animator.updateBoneMatrices()
        }
        reafirmar()
    }

    /** Reaplica o que a animação poderia ter sobrescrito: nós de período e decos presas nas âncoras. */
    private fun reafirmar() {
        val tm = engine.transformManager
        for ((p, no) in nos) tm.setTransform(no.instance, if (p == periodoAtual) no.base else no.oculto)
        for (f in fixos) tm.setTransform(f.instance, f.local)
    }

    private companion object {
        const val ESCALA_OCULTA = 0.0001f
    }
}

private class CenarioRig(val base: CenarioModelo, val deco: CenarioModelo?) {
    fun aplicarPeriodo(periodo: Periodo) {
        base.aplicarPeriodo(periodo)
        deco?.aplicarPeriodo(periodo)
    }

    fun animar(tempo: Float) {
        base.animar(tempo)
        deco?.animar(tempo)
    }
}

private val ANCORAS = listOf("parede", "teto", "chao_e", "chao_d", "mesa", "porta")

@Composable
private fun CenarioScene(
    arquivo: String,
    sazonal: String?,
    periodo: Periodo,
    reducedMotion: Boolean,
    modifier: Modifier,
    onError: () -> Unit,
) {
    val context = LocalContext.current
    // A ordem importa: o que é declarado depois é destruído antes (nós antes do Engine).
    val engine = rememberEngine()
    // Materiais toon são unlit: tone mapping linear para a cor sair exatamente da rampa (igual ao MascotView).
    val grading = remember(engine) { ColorGrading.Builder().toneMapper(ToneMapper.Linear()).build(engine) }
    DisposableEffect(grading) { onDispose { runCatching { engine.destroyColorGrading(grading) } } }
    val modelLoader = rememberModelLoader(engine)
    val environmentLoader = rememberEnvironmentLoader(engine)
    val view = rememberView(engine)
    val cameraNode = rememberCameraNode(engine) {
        focalLength = CenarioStage.FOCAL_MM
        position = Position(0f, CenarioStage.CAMERA_Y, CenarioStage.CAMERA_Z)
        lookAt(Position(0f, CenarioStage.TARGET_Y, 0f), smooth = false)
    }
    val mainLight = rememberMainLightNode(engine) {
        color = FilamentColor(1f, 0.93f, 0.82f, 1f)
        intensity = 105_000f
        lightDirection = Direction(-0.35f, -0.55f, -1f)
    }

    val rig = remember(modelLoader, arquivo, sazonal) {
        try {
            val base = CenarioModelo(engine, ModelNode(modelLoader.createModelInstance(arquivo), autoAnimate = false))
            val deco = sazonal?.let { s ->
                runCatching {
                    val d = CenarioModelo(engine, ModelNode(modelLoader.createModelInstance(s), autoAnimate = false))
                    for (nome in ANCORAS) base.mundoDe("ancora_$nome")?.let { d.fixarEm(nome, it) }
                    d
                }.getOrNull()
            }
            val r = CenarioRig(base, deco)
            r.aplicarPeriodo(periodo)
            r.animar(0f)
            r
        } catch (e: Throwable) {
            null
        }
    }

    LaunchedEffect(rig) { if (rig == null) onError() }

    DisposableEffect(rig) {
        onDispose {
            runCatching { rig?.deco?.node?.destroy() }
            runCatching { rig?.base?.node?.destroy() }
        }
    }

    SideEffect { view.colorGrading = grading }
    // período mudou (dia -> tarde -> noite): troca o nó visível e a tinta; em movimento reduzido reaplica o quadro 0
    SideEffect {
        rig?.aplicarPeriodo(periodo)
        if (reducedMotion) rig?.animar(0f)
    }

    val childNodes = remember(rig) { listOfNotNull<Node>(rig?.base?.node, rig?.deco?.node) }

    // visibilidade (rolou para fora da tela?) -> congela a animação
    var visible by remember { mutableStateOf(true) }
    val screenHeightPx = context.resources.displayMetrics.heightPixels
    val frameClock = remember { longArrayOf(0L) }
    val tempo = remember { floatArrayOf(0f) }

    Box(
        modifier = modifier.onGloballyPositioned { c ->
            val b = c.boundsInWindow()
            visible = c.isAttached && b.bottom > 0f && b.top < screenHeightPx && b.width > 0f
        },
    ) {
        if (rig != null) {
            Scene(
                modifier = Modifier.fillMaxSize(),
                engine = engine,
                modelLoader = modelLoader,
                environmentLoader = environmentLoader,
                view = view,
                isOpaque = true,
                mainLightNode = mainLight,
                cameraNode = cameraNode,
                childNodes = childNodes,
                cameraManipulator = null,
                onGestureListener = null,
                onFrame = onFrame@{ frameTimeNanos ->
                    if (!visible) {
                        frameClock[0] = 0L
                        return@onFrame
                    }
                    if (reducedMotion) return@onFrame
                    val last = frameClock[0]
                    frameClock[0] = frameTimeNanos
                    val dt = if (last == 0L) 0f else (frameTimeNanos - last) / 1_000_000_000f
                    // limita saltos (volta do segundo plano) e mantém o acumulador pequeno
                    tempo[0] = (tempo[0] + dt.coerceAtMost(0.1f)) % LOOP_SEGUNDOS
                    rig.animar(tempo[0])
                },
            )
        }
    }
}

/** Duração do clipe "loop" dos cenários (tools/cenarios: 240 quadros a 24 fps). */
private const val LOOP_SEGUNDOS = 10f
