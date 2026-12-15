package br.casal.gastos.ui.screens

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.spring
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.unit.dp
import br.casal.gastos.mascot.MascotTalk
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/**
 * Balão de fala: aparece (fade + scale de baixo), digita o texto letra a letra e troca de dica ao tocar.
 * A altura é reservada com o texto completo invisível para o card não "pular" enquanto digita.
 */
@Composable
internal fun SpeechBubble(
    text: String,
    reducedMotion: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    /** Lip-sync: recebe cada letra digitada (a boca do mascote abre e fecha) e o fim da fala. */
    talk: MascotTalk? = null,
    /** Muda para o balão digitar de novo mesmo com o MESMO texto (botão "Falar"). */
    replayKey: Int = 0,
) {
    val appear = remember { Animatable(if (reducedMotion) 1f else 0f) }
    var typed by remember { mutableIntStateOf(if (reducedMotion) text.length else 0) }

    DisposableEffect(talk) { onDispose { talk?.cancel() } }
    LaunchedEffect(text, reducedMotion, replayKey) {
        if (reducedMotion) {
            appear.snapTo(1f)
            typed = text.length
            return@LaunchedEffect
        }
        // 1ª vez parte de 0; nas trocas de dica faz só um "pop" menor
        if (appear.value >= 1f) appear.snapTo(0.55f)
        typed = 0
        launch {
            appear.animateTo(1f, spring(dampingRatio = 0.55f, stiffness = Spring.StiffnessMediumLow))
        }
        delay(120)
        talk?.begin()
        try {
            while (typed < text.length) {
                typed++
                val ch = text[typed - 1]
                talk?.onChar(ch)
                delay(if (ch == ',' || ch == '.' || ch == '!' || ch == '?') 90L else 18L)
            }
        } finally {
            talk?.finish() // também ao cancelar (dica trocada no meio): a boca fecha
        }
    }

    Card(
        modifier = modifier
            .graphicsLayer {
                val v = appear.value
                val sc = 0.6f + 0.4f * v
                scaleX = sc
                scaleY = sc
                alpha = v.coerceIn(0f, 1f)
                transformOrigin = TransformOrigin(0f, 1f) // cresce de baixo, junto ao mascote
                translationY = (1f - v) * 12.dp.toPx()
            }
            .clip(BubbleShape)
            .clickable(onClick = onClick),
        shape = BubbleShape,
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
    ) {
        Box(Modifier.padding(12.dp)) {
            Text(text, style = MaterialTheme.typography.bodyMedium, modifier = Modifier.alpha(0f))
            Text(text.take(typed), style = MaterialTheme.typography.bodyMedium)
        }
    }
}

private val BubbleShape = RoundedCornerShape(topStart = 16.dp, topEnd = 16.dp, bottomEnd = 16.dp, bottomStart = 4.dp)
