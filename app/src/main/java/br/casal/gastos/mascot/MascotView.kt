package br.casal.gastos.mascot

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.sp
import io.github.sceneview.Scene
import io.github.sceneview.math.Direction
import io.github.sceneview.math.Position
import io.github.sceneview.math.Rotation
import io.github.sceneview.math.Scale
import io.github.sceneview.node.ModelNode
import io.github.sceneview.node.Node
import io.github.sceneview.rememberCameraNode
import io.github.sceneview.rememberEngine
import io.github.sceneview.rememberEnvironmentLoader
import io.github.sceneview.rememberMainLightNode
import io.github.sceneview.rememberModelLoader
import kotlin.math.max
import kotlin.math.sin

/**
 * Mascote 3D (SceneView/Filament) com fundo transparente, centralizado e escalado,
 * girando devagar (ou balançando, se [spin] = false) com leve "respiração" e pulinho.
 *
 * Se o arquivo não existir ou o modelo falhar ao carregar, mostra um emoji.
 * Cuidado: cada MascotView cria um Engine do Filament; use no máximo 1 ou 2 por tela.
 */
@Composable
fun MascotView(
    file: String?,
    modifier: Modifier = Modifier,
    fallbackEmoji: String = "🐾",
    spin: Boolean = true,
) {
    val context = LocalContext.current
    val available = remember(file) {
        file != null && try {
            context.assets.open(file).close()
            true
        } catch (e: Exception) {
            false
        }
    }
    var failed by remember(file) { mutableStateOf(false) }

    if (file == null || !available || failed) {
        MascotFallback(fallbackEmoji, modifier)
    } else {
        // key(file): destrói o Engine anterior por completo ao trocar de modelo.
        key(file) {
            MascotScene(
                file = file,
                modifier = modifier,
                spin = spin,
                onError = { failed = true },
            )
        }
    }
}

@Composable
private fun MascotFallback(emoji: String, modifier: Modifier) {
    Box(modifier = modifier, contentAlignment = Alignment.Center) {
        Text(
            text = emoji,
            fontSize = 56.sp,
            color = MaterialTheme.colorScheme.onSurface,
        )
    }
}

@Composable
private fun MascotScene(
    file: String,
    modifier: Modifier,
    spin: Boolean,
    onError: () -> Unit,
) {
    // A ordem importa: o que é declarado depois é destruído antes (nós antes do Engine).
    val engine = rememberEngine()
    val modelLoader = rememberModelLoader(engine)
    val environmentLoader = rememberEnvironmentLoader(engine)
    val cameraNode = rememberCameraNode(engine) {
        position = Position(0f, 0.1f, 2.2f)
        lookAt(Position(0f, 0f, 0f), smooth = false)
    }
    val mainLight = rememberMainLightNode(engine) {
        // luz vinda da frente e um pouco de cima (a frente do modelo olha para +Z)
        lightDirection = Direction(0.25f, -0.6f, -1f)
    }

    // pivô (gira/pula) -> ModelNode filho (centralizado e escalado para caber em ~1 unidade)
    val nodes = remember(modelLoader, file) {
        try {
            val instance = modelLoader.createModelInstance(file)
            val model = ModelNode(instance, autoAnimate = false)
            val ext = model.extents
            val maxExtent = max(ext.x, max(ext.y, ext.z))
            val s = if (maxExtent > 0f) 1f / maxExtent else 1f
            model.scale = Scale(s)
            val c = model.center
            model.position = Position(-c.x * s, -c.y * s, -c.z * s)
            val pivot = Node(engine)
            pivot.addChildNode(model)
            Pair(pivot, model)
        } catch (e: Throwable) {
            null
        }
    }

    LaunchedEffect(nodes) { if (nodes == null) onError() }

    DisposableEffect(nodes) {
        onDispose {
            runCatching { nodes?.second?.destroy() }
            runCatching { nodes?.first?.destroy() }
        }
    }

    val childNodes = remember(nodes) { nodes?.let { listOf(it.first) } ?: emptyList() }

    if (nodes != null) {
        val pivot = nodes.first
        Scene(
            modifier = modifier,
            engine = engine,
            modelLoader = modelLoader,
            environmentLoader = environmentLoader,
            isOpaque = false,
            mainLightNode = mainLight,
            cameraNode = cameraNode,
            childNodes = childNodes,
            cameraManipulator = null,
            onGestureListener = null,
            onFrame = { frameTimeNanos ->
                val t = frameTimeNanos / 1_000_000_000f
                val yaw = if (spin) (t * 35f) % 360f else 28f * sin(t * 0.9f)
                pivot.rotation = Rotation(0f, yaw, 0f)
                // pulinho suave + respiração (escala)
                val hop = 0.025f * (0.5f + 0.5f * sin(t * 2.4f))
                pivot.position = Position(0f, hop, 0f)
                val breath = 1f + 0.015f * sin(t * 1.6f)
                pivot.scale = Scale(breath)
            },
        )
    } else {
        Box(modifier = modifier.fillMaxSize())
    }
}
