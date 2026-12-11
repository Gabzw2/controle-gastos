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
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.CategoryGuesser
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.core.NameQuality
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.NameAliasEntity
import br.casal.gastos.data.NameAliasRepository
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.ui.CategoryDropdown
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.theme.expenseColor
import br.casal.gastos.ui.theme.incomeColor
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

class ReviewViewModel(
    private val repository: TransactionRepository,
    private val names: NameAliasRepository,
) : ViewModel() {
    val pending: StateFlow<List<TransactionEntity>> = repository.observePending()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    /** Aliases já memorizados, por chave (NameQuality.normalizeKey do nome bruto). */
    val aliases: StateFlow<Map<String, NameAliasEntity>> = names.observeAll()
        .map { list -> list.associateBy { it.key } }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyMap())

    /** Salva nome/categoria escolhidos, confirma e memoriza o alias para as próximas vezes. */
    fun confirm(tx: TransactionEntity, displayName: String, category: String) {
        viewModelScope.launch {
            val name = displayName.trim().ifBlank { tx.description }
            repository.update(tx.copy(description = name, category = category, needsName = false))
            repository.confirm(tx.id)
            tx.rawName?.takeIf { it.isNotBlank() }?.let { names.remember(it, name, category, tx.type) }
        }
    }

    fun discard(id: String) {
        viewModelScope.launch { repository.delete(id) }
    }
}

@Composable
fun ReviewScreen(onEdit: (String) -> Unit) {
    val vm = containerViewModel { ReviewViewModel(it.repository, it.names) }
    val pending by vm.pending.collectAsStateWithLifecycle()
    val aliases by vm.aliases.collectAsStateWithLifecycle()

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
                alias = tx.rawName?.let { aliases[NameQuality.normalizeKey(it)] },
                onConfirm = { name, category -> vm.confirm(tx, name, category) },
                onEdit = { onEdit(tx.id) },
                onDiscard = { vm.discard(tx.id) },
            )
        }
    }
}

@Composable
private fun PendingCard(
    tx: TransactionEntity,
    alias: NameAliasEntity?,
    onConfirm: (name: String, category: String) -> Unit,
    onEdit: () -> Unit,
    onDiscard: () -> Unit,
) {
    val isIncome = tx.type == TransactionType.INCOME
    val remembered = alias != null
    val askName = tx.needsName && !remembered
    var name by remember(tx.id, alias?.key) { mutableStateOf(alias?.displayName ?: tx.description) }
    var category by remember(tx.id, alias?.key) { mutableStateOf(alias?.category ?: tx.category) }
    val categories = if (isIncome) CategoryGuesser.incomeCategories else CategoryGuesser.expenseCategories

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
            if (askName) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    Icon(
                        Icons.Filled.Warning,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.error,
                    )
                    Text(
                        "Nome estranho: quem é?",
                        style = MaterialTheme.typography.labelLarge,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    label = { Text(if (isIncome) "Quem pagou / de onde veio" else "Nome do estabelecimento ou pessoa") },
                    supportingText = {
                        tx.rawName?.let { raw ->
                            Text("Original: $raw", maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
            } else {
                Text(name, style = MaterialTheme.typography.titleMedium)
                if (remembered) {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        Icon(
                            Icons.Filled.Check,
                            contentDescription = null,
                            tint = MaterialTheme.colorScheme.primary,
                        )
                        Text(
                            "Lembrado",
                            style = MaterialTheme.typography.labelMedium,
                            color = MaterialTheme.colorScheme.primary,
                        )
                    }
                }
            }
            CategoryDropdown(
                selected = category,
                onSelected = { category = it },
                modifier = Modifier.fillMaxWidth(),
                label = if (isIncome) "Categoria do ganho" else "Categoria do gasto",
                categories = categories,
            )
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { onConfirm(name, category) }) { Text("Confirmar") }
                OutlinedButton(onClick = onEdit) { Text("Editar") }
                TextButton(onClick = onDiscard) { Text("Descartar") }
            }
        }
    }
}
