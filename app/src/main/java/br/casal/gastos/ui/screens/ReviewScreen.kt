package br.casal.gastos.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.mascot.MascotEvent
import br.casal.gastos.mascot.MascotEventBus
import br.casal.gastos.ui.CategoryDropdown
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.theme.expenseColor
import br.casal.gastos.ui.theme.incomeColor
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

class ReviewViewModel(private val repository: TransactionRepository) : ViewModel() {
    val pending: StateFlow<List<TransactionEntity>> = repository.observePending()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun confirm(id: String) {
        viewModelScope.launch { repository.confirm(id) }
    }

    fun discard(id: String) {
        viewModelScope.launch { repository.delete(id) }
    }

    fun changeCategory(tx: TransactionEntity, category: String) {
        viewModelScope.launch { repository.update(tx.copy(category = category)) }
        MascotEventBus.post(MascotEvent.NAME_REVIEW) // o mascote "pensa" ao voltar para o Resumo
    }
}

@Composable
fun ReviewScreen(onEdit: (String) -> Unit) {
    val vm = containerViewModel { ReviewViewModel(it.repository) }
    val pending by vm.pending.collectAsStateWithLifecycle()

    if (pending.isEmpty()) {
        Box(Modifier.fillMaxSize().padding(32.dp), contentAlignment = Alignment.Center) {
            Text(
                "Nada para revisar.\nOs gastos detectados nas notificações dos bancos aparecem aqui para você confirmar.",
                style = MaterialTheme.typography.bodyLarge,
                textAlign = TextAlign.Center,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        return
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        items(pending, key = { it.id }) { tx ->
            PendingCard(
                tx = tx,
                onCategory = { vm.changeCategory(tx, it) },
                onConfirm = { vm.confirm(tx.id) },
                onEdit = { onEdit(tx.id) },
                onDiscard = { vm.discard(tx.id) },
            )
        }
    }
}

@Composable
private fun PendingCard(
    tx: TransactionEntity,
    onCategory: (String) -> Unit,
    onConfirm: () -> Unit,
    onEdit: () -> Unit,
    onDiscard: () -> Unit,
) {
    val isIncome = tx.type == TransactionType.INCOME
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text(
                    tx.bankName ?: "Banco",
                    style = MaterialTheme.typography.labelLarge,
                    color = MaterialTheme.colorScheme.primary,
                )
                Text(
                    (if (isIncome) "+ " else "- ") + MoneyParser.formatBRL(tx.amountCents),
                    fontWeight = FontWeight.Bold,
                    color = if (isIncome) incomeColor() else expenseColor(),
                )
            }
            Text(tx.description, style = MaterialTheme.typography.titleMedium)
            CategoryDropdown(
                selected = tx.category,
                onSelected = onCategory,
                modifier = Modifier.fillMaxWidth(),
                label = "Categoria sugerida",
            )
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = onConfirm) { Text("Confirmar") }
                OutlinedButton(onClick = onEdit) { Text("Editar") }
                TextButton(onClick = onDiscard) { Text("Descartar") }
            }
        }
    }
}
