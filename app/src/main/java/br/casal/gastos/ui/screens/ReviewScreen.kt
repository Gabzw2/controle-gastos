package br.casal.gastos.ui.screens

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
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.SnackbarDuration
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.SnackbarResult
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.core.NameQuality
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.NomesLembrados
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.TxStatus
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

class ReviewViewModel(
    private val repository: TransactionRepository,
    private val nomes: NomesLembrados,
) : ViewModel() {
    /** null = ainda lendo o banco (não mostra "Nada para revisar" antes da hora). */
    val pending: StateFlow<List<TransactionEntity>?> = repository.observePending()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    /** Confirma com o nome escolhido e lembra nome e categoria para a próxima notificação igual. */
    fun confirm(id: String, nome: String) {
        viewModelScope.launch {
            val tx = repository.getById(id) ?: return@launch
            val escolhido = nome.trim().ifBlank { tx.description }
            repository.update(tx.copy(description = escolhido, status = TxStatus.CONFIRMED))
            nomes.lembrar(tx.nomeOriginal, tx.type, escolhido, tx.category)
        }
    }

    fun discard(tx: TransactionEntity) {
        viewModelScope.launch { repository.delete(tx.id) }
    }

    /** Desfaz o descarte: tira a marca de apagado da linha (a lápide continua com o mesmo id e dedupKey). */
    fun restore(tx: TransactionEntity) {
        viewModelScope.launch { repository.restore(tx.id) }
    }

    fun changeCategory(tx: TransactionEntity, category: String) {
        viewModelScope.launch { repository.update(tx.copy(category = category)) }
        MascotEventBus.post(MascotEvent.NAME_REVIEW) // o mascote "pensa" ao voltar para o Resumo
    }
}

@Composable
fun ReviewScreen(onEdit: (String) -> Unit) {
    val vm = containerViewModel { ReviewViewModel(it.repository, it.nomes) }
    val pendentes by vm.pending.collectAsStateWithLifecycle()
    val pending = pendentes.orEmpty()
    val snackbar = remember { SnackbarHostState() }
    val escopo = rememberCoroutineScope()

    /** Descarta e oferece "Desfazer" (reinsere o pendente). */
    fun descartar(tx: TransactionEntity) {
        vm.discard(tx)
        escopo.launch {
            snackbar.currentSnackbarData?.dismiss()
            val r = snackbar.showSnackbar("Descartado", actionLabel = "Desfazer", duration = SnackbarDuration.Long)
            if (r == SnackbarResult.ActionPerformed) vm.restore(tx)
        }
    }

    Box(Modifier.fillMaxSize()) {
        if (pendentes == null) {
            // ainda lendo o banco
        } else if (pending.isEmpty()) {
            Box(Modifier.fillMaxSize().padding(32.dp), contentAlignment = Alignment.Center) {
                Text(
                    "Nada para revisar.\nOs gastos detectados nas notificações dos bancos aparecem aqui para você confirmar.",
                    style = MaterialTheme.typography.bodyLarge,
                    textAlign = TextAlign.Center,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        } else {
            LazyColumn(
                modifier = Modifier.fillMaxSize(),
                contentPadding = PaddingValues(16.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                items(pending, key = { it.id }) { tx ->
                    PendingCard(
                        tx = tx,
                        onCategory = { vm.changeCategory(tx, it) },
                        onConfirm = { nome -> vm.confirm(tx.id, nome) },
                        onEdit = { onEdit(tx.id) },
                        onDiscard = { descartar(tx) },
                    )
                }
            }
        }
        SnackbarHost(snackbar, Modifier.align(Alignment.BottomCenter))
    }
}

@Composable
private fun PendingCard(
    tx: TransactionEntity,
    onCategory: (String) -> Unit,
    onConfirm: (nome: String) -> Unit,
    onEdit: () -> Unit,
    onDiscard: () -> Unit,
) {
    val isIncome = tx.type == TransactionType.INCOME
    // nome estranho de maquininha que ainda não foi trocado (com nome lembrado, a descrição já veio diferente)
    val original = tx.nomeOriginal
    val perguntar = original != null && NameQuality.isStrange(original) && tx.description == NameQuality.prettify(original)
    var nome by rememberSaveable(tx.id, tx.description) { mutableStateOf(tx.description) }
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
            if (perguntar) {
                OutlinedTextField(
                    value = nome,
                    onValueChange = { nome = it.take(60) },
                    label = { Text(if (isIncome) "Quem pagou?" else "Que lugar ou pessoa é essa?") },
                    supportingText = {
                        Text("No banco: $original. Eu lembro na próxima vez.", maxLines = 2, overflow = TextOverflow.Ellipsis)
                    },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
            } else {
                Text(tx.description, style = MaterialTheme.typography.titleMedium)
            }
            CategoryDropdown(
                selected = tx.category,
                onSelected = onCategory,
                modifier = Modifier.fillMaxWidth(),
                label = "Categoria sugerida",
            )
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { onConfirm(nome) }) { Text("Confirmar") }
                OutlinedButton(onClick = onEdit) { Text("Editar") }
                TextButton(onClick = onDiscard) { Text("Descartar") }
            }
        }
    }
}
