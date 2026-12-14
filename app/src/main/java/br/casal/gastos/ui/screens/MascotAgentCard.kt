package br.casal.gastos.ui.screens

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.spring
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.mascot.MascotCatalog
import br.casal.gastos.mascot.MascotController
import br.casal.gastos.mascot.MascotEventBus
import br.casal.gastos.mascot.MascotEvents
import br.casal.gastos.mascot.MascotMonth
import br.casal.gastos.mascot.MascotMood
import br.casal.gastos.mascot.MascotTalk
import br.casal.gastos.mascot.MascotTips
import br.casal.gastos.mascot.MascotView
import br.casal.gastos.mascot.rememberReducedMotion
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.rememberContainer
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlin.random.Random

class MascotAgentViewModel(repository: TransactionRepository) : ViewModel() {
    val pendingCount: StateFlow<Int> = repository.observePendingCount()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0)
}

/** Mascote pequeno + balão de fala no topo do Resumo. "Trocar mascote" abre a tela Mascote. */
@Composable
fun MascotAgentCard(
    incomeCents: Long,
    expenseCents: Long,
    topCategory: String?,
    topCategoryCents: Long,
    onOpen: () -> Unit,
    modifier: Modifier = Modifier,
    /** Identifica o mês exibido: ao trocar, a detecção de meta/estouro recomeça (evita falso alarme ao navegar). */
    monthKey: Any? = null,
) {
    val context = LocalContext.current
    val prefs = rememberContainer().prefs
    val vm = containerViewModel { MascotAgentViewModel(it.repository) }
    val pending by vm.pendingCount.collectAsStateWithLifecycle()
    val catalog = remember { MascotCatalog.load(context) }

    var file by remember { mutableStateOf(prefs.mascotFile) }
    var auraSaved by remember { mutableStateOf(prefs.mascotAura) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        file = prefs.mascotFile
        auraSaved = prefs.mascotAura
    }

    val skin = MascotCatalog.resolve(catalog, file)
    // sem escolha do usuário, cada skin usa a aura padrão dela (Dragão Negro = dracônica ciano)
    val aura = MascotCatalog.auraFor(catalog, skin?.arquivo, auraSaved)
    var tipSeed by remember { mutableIntStateOf(Random.nextInt(1000)) }
    val month = MascotMonth(incomeCents, expenseCents, topCategory, topCategoryCents, pending)
    val mood = MascotMood.of(month)
    val tip = MascotTips.tip(skin?.personalidade, month, tipSeed)
    val reduced = rememberReducedMotion()
    val controller = remember { MascotController() }

    // eventos postados por outras telas (gasto alto, ganho, revisão): o mascote reage ao voltar para o Resumo
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { controller.post(MascotEventBus.consume()) }
    // meta atingida / orçamento estourado: compara o mês de agora com o anterior (já assentado) do MESMO mês
    val baseline = remember(monthKey) { arrayOfNulls<MascotMonth>(1) }
    LaunchedEffect(monthKey, month) {
        delay(400) // espera os números assentarem (o Room emite em etapas ao trocar de mês)
        controller.post(MascotEvents.forMonth(baseline[0], month))
        baseline[0] = month
    }

    Card(
        modifier = modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.secondaryContainer),
    ) {
        Row(
            Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            MascotView(
                file = skin?.arquivo,
                fallbackEmoji = MascotCatalog.emojiFor(
                    MascotCatalog.findSpecies(catalog, skin?.arquivo)?.id
                        ?: MascotCatalog.speciesIdFromFile(skin?.arquivo),
                ),
                modifier = Modifier.size(120.dp),
                mood = mood,
                onTap = { tipSeed++ },
                aura = aura,
                compactAura = true,
                controller = controller,
            )
            Column(Modifier.weight(1f), horizontalAlignment = Alignment.End) {
                SpeechBubble(
                    text = tip,
                    reducedMotion = reduced,
                    onClick = { tipSeed++ },
                    modifier = Modifier.fillMaxWidth(),
                    talk = controller.talk,
                )
                Text(
                    "Trocar mascote ›",
                    modifier = Modifier
                        .clickable(onClick = onOpen)
                        .padding(horizontal = 4.dp, vertical = 6.dp),
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.primary,
                )
            }
        }
    }
}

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
