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
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.core.NameQuality
import br.casal.gastos.core.PossivelRepetido
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.NomesLembrados
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import br.casal.gastos.mascot.MascotEvent
import br.casal.gastos.mascot.MascotEventBus
import br.casal.gastos.ui.CategoryDropdown
import br.casal.gastos.ui.PtBR
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.theme.expenseColor
import br.casal.gastos.ui.theme.incomeColor
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

/** Pendentes, o parecido de cada um e os pares confirmados que talvez sejam um só (fica, sai). */
data class Revisao(
    val pendentes: List<TransactionEntity>,
    val parecidos: Map<String, PossivelRepetido.Item>,
    val duasVezes: List<Pair<TransactionEntity, TransactionEntity>>,
)

private const val DIA_MILLIS = 24L * 60 * 60 * 1000

private fun TransactionEntity.item() = PossivelRepetido.Item(
    id, amountCents, type, bankName, description, nomeOriginal, dedupKey, occurredAtMillis,
    source == TxSource.NOTIFICATION, person,
)

/** Quantos pares confirmados aparecem em "Entrou duas vezes?" (entra no contador da aba). */
fun contarDuasVezes(repository: TransactionRepository, resolvidos: RepetidosResolvidos): Flow<Int> {
    val semana = System.currentTimeMillis() - 7 * DIA_MILLIS
    return combine(repository.observeConfirmed(semana, Long.MAX_VALUE), RepetidosResolvidos.respostas) { itens, _ ->
        PossivelRepetido.entrouDuasVezes(
            itens.map { it.item() }, semana, resolvidos.pares(), resolvidos.usados(), ZoneId.systemDefault(),
        ).size
    }.flowOn(Dispatchers.Default)
}

class ReviewViewModel(
    private val repository: TransactionRepository,
    private val nomes: NomesLembrados,
    private val resolvidos: RepetidosResolvidos,
) : ViewModel() {
    /** null = ainda lendo o banco (não mostra "Nada para revisar" antes da hora). */
    @OptIn(ExperimentalCoroutinesApi::class)
    val tela: StateFlow<Revisao?> = repository.observePending()
        .flatMapLatest { pendentes ->
            val semana = System.currentTimeMillis() - 7 * DIA_MILLIS
            val de = minOf(semana, pendentes.minOfOrNull { it.occurredAtMillis } ?: semana) - DIA_MILLIS
            combine(repository.observeConfirmed(de, Long.MAX_VALUE), RepetidosResolvidos.respostas) { confirmados, _ ->
                comparar(pendentes, confirmados, semana)
            }
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    private fun comparar(pendentes: List<TransactionEntity>, confirmados: List<TransactionEntity>, semana: Long): Revisao {
        val zona = ZoneId.systemDefault()
        val pares = resolvidos.pares()
        val usados = resolvidos.usados()
        val itens = confirmados.map { it.item() }
        val porId = confirmados.associateBy { it.id }
        return Revisao(
            pendentes,
            PossivelRepetido.daRevisao(pendentes.map { it.item() }, itens, pares, usados, zona),
            PossivelRepetido.entrouDuasVezes(itens, semana, pares, usados, zona)
                .map { (fica, sai) -> porId.getValue(fica.id) to porId.getValue(sai.id) },
        )
    }

    /** Confirma com o nome escolhido e lembra nome e categoria para a próxima notificação igual. */
    fun confirm(id: String, nome: String) {
        viewModelScope.launch {
            val tx = repository.getById(id) ?: return@launch
            val escolhido = nome.trim().ifBlank { tx.description }
            if (!repository.update(tx.copy(description = escolhido, status = TxStatus.CONFIRMED))) return@launch
            nomes.lembrar(tx.nomeOriginal, tx.type, escolhido, tx.category)
        }
    }

    /** "São dois" num pendente: guarda a resposta antes de confirmar, para o par não voltar. */
    fun saoDois(tx: TransactionEntity, outro: PossivelRepetido.Item, nome: String) {
        resolvidos.saoDois(PossivelRepetido.chaveDoPar(tx.item(), outro))
        confirm(tx.id, nome)
    }

    fun discard(tx: TransactionEntity) {
        viewModelScope.launch { repository.delete(tx.id) }
    }

    /** "É o mesmo": [sai] é apagado e [fica] não acusa outro. */
    fun mesmo(sai: TransactionEntity, fica: PossivelRepetido.Item) {
        resolvidos.usar(PossivelRepetido.estavel(fica))
        discard(sai)
    }

    /** Desfaz o descarte: tira a marca de apagado da linha (a lápide continua com o mesmo id e dedupKey). */
    fun restore(tx: TransactionEntity, ficava: PossivelRepetido.Item? = null) {
        viewModelScope.launch {
            ficava?.let { resolvidos.liberar(PossivelRepetido.estavel(it)) }
            repository.restore(tx.id)
        }
    }

    fun mesmoConfirmados(fica: TransactionEntity, sai: TransactionEntity) = mesmo(sai, fica.item())

    fun desfazerMesmo(fica: TransactionEntity, sai: TransactionEntity) = restore(sai, fica.item())

    fun saoDoisConfirmados(a: TransactionEntity, b: TransactionEntity) {
        resolvidos.saoDois(PossivelRepetido.chaveDoPar(a.item(), b.item()))
    }

    fun changeCategory(tx: TransactionEntity, category: String) {
        viewModelScope.launch { repository.update(tx.copy(category = category)) }
        MascotEventBus.post(MascotEvent.NAME_REVIEW) // o mascote "pensa" ao voltar para o Resumo
    }
}

@Composable
fun ReviewScreen(onEdit: (String) -> Unit) {
    val contexto = LocalContext.current.applicationContext
    val vm = containerViewModel { ReviewViewModel(it.repository, it.nomes, RepetidosResolvidos(contexto)) }
    val tela by vm.tela.collectAsStateWithLifecycle()
    val revisao = tela
    val snackbar = remember { SnackbarHostState() }
    val escopo = rememberCoroutineScope()

    fun oferecerDesfazer(mensagem: String, desfazer: () -> Unit) {
        escopo.launch {
            snackbar.currentSnackbarData?.dismiss()
            val r = snackbar.showSnackbar(mensagem, actionLabel = "Desfazer", duration = SnackbarDuration.Long)
            if (r == SnackbarResult.ActionPerformed) desfazer()
        }
    }

    /** Descarta e oferece "Desfazer" (reinsere o pendente). */
    fun descartar(tx: TransactionEntity, ficava: PossivelRepetido.Item? = null) {
        if (ficava == null) vm.discard(tx) else vm.mesmo(tx, ficava)
        oferecerDesfazer("Descartado") { vm.restore(tx, ficava) }
    }

    Box(Modifier.fillMaxSize()) {
        if (revisao == null) {
            // ainda lendo o banco
        } else if (revisao.pendentes.isEmpty() && revisao.duasVezes.isEmpty()) {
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
                items(revisao.pendentes, key = { it.id }) { tx ->
                    val parecido = revisao.parecidos[tx.id]
                    PendingCard(
                        tx = tx,
                        parecido = parecido,
                        onCategory = { vm.changeCategory(tx, it) },
                        onConfirm = { nome ->
                            if (parecido == null) vm.confirm(tx.id, nome) else vm.saoDois(tx, parecido, nome)
                        },
                        onEdit = { onEdit(tx.id) },
                        onDiscard = { descartar(tx, parecido) },
                    )
                }
                if (revisao.duasVezes.isNotEmpty()) {
                    item(key = "duas-vezes") {
                        Column {
                            Text("Entrou duas vezes?", style = MaterialTheme.typography.titleMedium)
                            Text(
                                "Pode ser a mesma compra anotada nos dois celulares.",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                    }
                    items(revisao.duasVezes, key = { "par-${it.first.id}-${it.second.id}" }) { (fica, sai) ->
                        CartaoPar(
                            fica = fica,
                            sai = sai,
                            onMesmo = {
                                vm.mesmoConfirmados(fica, sai)
                                oferecerDesfazer("Ficou só um") { vm.desfazerMesmo(fica, sai) }
                            },
                            onDois = { vm.saoDoisConfirmados(fica, sai) },
                        )
                    }
                }
            }
        }
        SnackbarHost(snackbar, Modifier.align(Alignment.BottomCenter))
    }
}

@Composable
private fun PendingCard(
    tx: TransactionEntity,
    parecido: PossivelRepetido.Item?,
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
            if (parecido == null) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = { onConfirm(nome) }) { Text("Confirmar") }
                    OutlinedButton(onClick = onEdit) { Text("Editar") }
                    TextButton(onClick = onDiscard) { Text("Descartar") }
                }
            } else {
                Text(
                    "Parece o mesmo ${if (isIncome) "ganho" else "gasto"} de ${parecido.pessoa}, " +
                        "${quando(parecido.quandoMillis)} (${parecido.descricao}).",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.tertiary,
                )
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = onDiscard) { Text("É o mesmo") }
                    OutlinedButton(onClick = { onConfirm(nome) }) { Text("São dois") }
                    TextButton(onClick = onEdit) { Text("Editar") }
                }
            }
        }
    }
}

private val QuandoFmt = DateTimeFormatter.ofPattern("dd/MM 'às' HH:mm", PtBR)

private fun quando(millis: Long): String =
    Instant.ofEpochMilli(millis).atZone(ZoneId.systemDefault()).format(QuandoFmt)

@Composable
private fun CartaoPar(fica: TransactionEntity, sai: TransactionEntity, onMesmo: () -> Unit, onDois: () -> Unit) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(MoneyParser.formatBRL(fica.amountCents), fontWeight = FontWeight.Bold)
            for (tx in listOf(fica, sai)) {
                Text(
                    "${tx.person}, ${quando(tx.occurredAtMillis)}: ${tx.description}",
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
            Text(
                "Se for o mesmo, fica o de ${fica.person}.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = onMesmo) { Text("É o mesmo") }
                OutlinedButton(onClick = onDois) { Text("São dois") }
            }
        }
    }
}
