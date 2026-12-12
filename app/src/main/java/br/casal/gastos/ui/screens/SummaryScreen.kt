package br.casal.gastos.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material3.Card
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.ui.PtBR
import br.casal.gastos.ui.capitalizePt
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.theme.expenseColor
import br.casal.gastos.ui.theme.incomeColor
import java.time.YearMonth
import java.time.format.TextStyle

fun YearMonth.titlePt(): String =
    "${month.getDisplayName(TextStyle.FULL, PtBR).capitalizePt()} $year"

@Composable
fun MonthSelector(month: YearMonth, onShift: (Long) -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        IconButton(onClick = { onShift(-1) }) {
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowLeft, contentDescription = "Mês anterior")
        }
        Text(month.titlePt(), style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.SemiBold)
        IconButton(onClick = { onShift(1) }) {
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = "Próximo mês")
        }
    }
}

@Composable
fun SummaryScreen(onOpenMascot: () -> Unit = {}) {
    val vm = containerViewModel { MonthViewModel(it.repository) }
    val month by vm.month.collectAsStateWithLifecycle()
    val items by vm.transactions.collectAsStateWithLifecycle()

    val income = items.filter { it.type == TransactionType.INCOME }.sumOf { it.amountCents }
    val expenses = items.filter { it.type == TransactionType.EXPENSE }
    val expenseTotal = expenses.sumOf { it.amountCents }
    val balance = income - expenseTotal
    val byCategory = expenses.groupBy { it.category }
        .map { (k, v) -> k to v.sumOf(TransactionEntity::amountCents) }
        .sortedByDescending { it.second }
    val byPerson = expenses.groupBy { it.person }
        .map { (k, v) -> k to v.sumOf(TransactionEntity::amountCents) }
        .sortedByDescending { it.second }

    LazyColumn(
        modifier = Modifier.fillMaxWidth(),
        contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            MascotAgentCard(
                incomeCents = income,
                expenseCents = expenseTotal,
                topCategory = byCategory.firstOrNull()?.first,
                topCategoryCents = byCategory.firstOrNull()?.second ?: 0L,
                onOpen = onOpenMascot,
                monthKey = month,
            )
        }
        item { MonthSelector(month, vm::shift) }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                TotalCard("Ganhos", MoneyParser.formatBRL(income), incomeColor(), Modifier.weight(1f))
                TotalCard("Gastos", MoneyParser.formatBRL(expenseTotal), expenseColor(), Modifier.weight(1f))
            }
        }
        item {
            TotalCard(
                "Saldo",
                MoneyParser.formatBRL(balance),
                if (balance >= 0) incomeColor() else expenseColor(),
                Modifier.fillMaxWidth(),
            )
        }
        item { SectionTitle("Gastos por categoria") }
        if (byCategory.isEmpty()) {
            item { EmptyHint("Nenhum gasto neste mês.") }
        } else {
            items(byCategory.size) { i ->
                val (name, cents) = byCategory[i]
                ProportionRow(name, cents, expenseTotal)
            }
        }
        item { SectionTitle("Divisão por pessoa") }
        if (byPerson.isEmpty()) {
            item { EmptyHint("Ninguém gastou neste mês.") }
        } else {
            items(byPerson.size) { i ->
                val (name, cents) = byPerson[i]
                ProportionRow(name, cents, expenseTotal)
            }
        }
    }
}

@Composable
private fun TotalCard(
    title: String,
    value: String,
    color: androidx.compose.ui.graphics.Color,
    modifier: Modifier = Modifier,
) {
    Card(modifier = modifier) {
        Column(Modifier.padding(16.dp)) {
            Text(title, style = MaterialTheme.typography.labelLarge)
            Text(
                value,
                style = MaterialTheme.typography.titleLarge,
                fontWeight = FontWeight.Bold,
                color = color,
            )
        }
    }
}

@Composable
private fun SectionTitle(text: String) {
    Text(
        text,
        style = MaterialTheme.typography.titleMedium,
        fontWeight = FontWeight.SemiBold,
        modifier = Modifier.padding(top = 8.dp),
    )
}

@Composable
private fun EmptyHint(text: String) {
    Text(text, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
}

@Composable
private fun ProportionRow(name: String, cents: Long, total: Long) {
    val fraction = if (total > 0) (cents.toFloat() / total.toFloat()).coerceIn(0f, 1f) else 0f
    Column {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text(name, style = MaterialTheme.typography.bodyLarge)
            Text(MoneyParser.formatBRL(cents), style = MaterialTheme.typography.bodyLarge)
        }
        LinearProgressIndicator(
            progress = { fraction },
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 4.dp),
        )
    }
}
