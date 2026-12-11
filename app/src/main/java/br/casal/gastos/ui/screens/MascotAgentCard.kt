package br.casal.gastos.ui.screens

import androidx.compose.foundation.clickable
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
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.mascot.MascotCatalog
import br.casal.gastos.mascot.MascotMonth
import br.casal.gastos.mascot.MascotTips
import br.casal.gastos.mascot.MascotView
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.rememberContainer
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlin.random.Random

class MascotAgentViewModel(repository: TransactionRepository) : ViewModel() {
    val pendingCount: StateFlow<Int> = repository.observePendingCount()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), 0)
}

/** Mascote pequeno + balão de fala no topo do Resumo. Tocar abre a tela Mascote. */
@Composable
fun MascotAgentCard(
    incomeCents: Long,
    expenseCents: Long,
    topCategory: String?,
    topCategoryCents: Long,
    onOpen: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    val prefs = rememberContainer().prefs
    val vm = containerViewModel { MascotAgentViewModel(it.repository) }
    val pending by vm.pendingCount.collectAsStateWithLifecycle()
    val catalog = remember { MascotCatalog.load(context) }

    var file by remember { mutableStateOf(prefs.mascotFile) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { file = prefs.mascotFile }

    val skin = MascotCatalog.resolve(catalog, file)
    val seed = remember { Random.nextInt(1000) }
    val tip = MascotTips.tip(
        skin?.personalidade,
        MascotMonth(incomeCents, expenseCents, topCategory, topCategoryCents, pending),
        seed,
    )

    Card(
        modifier = modifier.fillMaxWidth().clickable(onClick = onOpen),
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
                spin = false,
            )
            Card(
                modifier = Modifier.weight(1f),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
            ) {
                Text(
                    tip,
                    modifier = Modifier.padding(12.dp),
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
    }
}
