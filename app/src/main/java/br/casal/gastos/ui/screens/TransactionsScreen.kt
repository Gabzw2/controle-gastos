package br.casal.gastos.ui.screens

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.ui.PtBR
import br.casal.gastos.ui.capitalizePt
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.theme.expenseColor
import br.casal.gastos.ui.theme.incomeColor
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.format.TextStyle

@Composable
fun TransactionsScreen(onEdit: (String) -> Unit) {
    val vm = containerViewModel { MonthViewModel(it.repository) }
    val month by vm.month.collectAsStateWithLifecycle()
    val carregado by vm.carregado.collectAsStateWithLifecycle()
    val items = carregado?.itens ?: emptyList()
    var toDeleteId by rememberSaveable { mutableStateOf<String?>(null) }
    val toDelete = items.firstOrNull { it.id == toDeleteId }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.atualizarMesAtual() }

    val grouped = remember(items) {
        val zone = ZoneId.systemDefault()
        items.sortedByDescending { it.occurredAtMillis }
            .groupBy { Instant.ofEpochMilli(it.occurredAtMillis).atZone(zone).toLocalDate() }
            .entries.toList()
    }

    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 8.dp)) {
        MonthSelector(month, vm::shift)
        if (carregado == null) {
            // ainda lendo o banco: não pisca "Nenhum lançamento"
        } else if (items.isEmpty()) {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text(
                    "Nenhum lançamento neste mês. Toque em \"Lançar\" para adicionar.",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        } else {
            LazyColumn(contentPadding = PaddingValues(bottom = 88.dp)) {
                grouped.forEach { (date, list) ->
                    item(key = "h$date", contentType = "dia") { DayHeader(date) }
                    items(list, key = { it.id }, contentType = { "lancamento" }) { tx ->
                        TransactionRow(
                            tx = tx,
                            onClick = { onEdit(tx.id) },
                            onEdit = { onEdit(tx.id) },
                            onDelete = { toDeleteId = tx.id },
                        )
                        HorizontalDivider()
                    }
                }
            }
        }
    }

    toDelete?.let { tx ->
        AlertDialog(
            onDismissRequest = { toDeleteId = null },
            title = { Text("Apagar lançamento?") },
            text = { Text("\"${tx.description}\" (${MoneyParser.formatBRL(tx.amountCents)}) será apagado.") },
            confirmButton = {
                TextButton(onClick = {
                    vm.delete(tx.id)
                    toDeleteId = null
                }) { Text("Apagar") }
            },
            dismissButton = { TextButton(onClick = { toDeleteId = null }) { Text("Cancelar") } },
        )
    }
}

@Composable
private fun DayHeader(date: LocalDate) {
    val weekday = remember(date) { date.dayOfWeek.getDisplayName(TextStyle.FULL, PtBR).capitalizePt() }
    Text(
        "%02d/%02d · %s".format(PtBR, date.dayOfMonth, date.monthValue, weekday),
        style = MaterialTheme.typography.labelLarge,
        color = MaterialTheme.colorScheme.primary,
        modifier = Modifier.padding(top = 16.dp, bottom = 4.dp),
    )
}

@Composable
private fun TransactionRow(
    tx: TransactionEntity,
    onClick: () -> Unit,
    onEdit: () -> Unit,
    onDelete: () -> Unit,
) {
    var menuOpen by remember { mutableStateOf(false) }
    val isIncome = tx.type == TransactionType.INCOME
    val subtitle = remember(tx) { listOfNotNull(tx.category, tx.person, tx.bankName).joinToString(" · ") }
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick)
            .padding(vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Column(Modifier.weight(1f)) {
            Text(tx.description, style = MaterialTheme.typography.bodyLarge, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(
                subtitle,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        Text(
            (if (isIncome) "+ " else "- ") + MoneyParser.formatBRL(tx.amountCents),
            color = if (isIncome) incomeColor() else expenseColor(),
            fontWeight = FontWeight.SemiBold,
            maxLines = 1,
            softWrap = false,
        )
        Box {
            IconButton(onClick = { menuOpen = true }) {
                Icon(Icons.Filled.MoreVert, contentDescription = "Mais opções")
            }
            DropdownMenu(expanded = menuOpen, onDismissRequest = { menuOpen = false }) {
                DropdownMenuItem(text = { Text("Editar") }, onClick = { menuOpen = false; onEdit() })
                DropdownMenuItem(text = { Text("Apagar") }, onClick = { menuOpen = false; onDelete() })
            }
        }
    }
}
