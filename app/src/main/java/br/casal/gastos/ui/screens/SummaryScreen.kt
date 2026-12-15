package br.casal.gastos.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.nestedscroll.NestedScrollConnection
import androidx.compose.ui.input.nestedscroll.NestedScrollSource
import androidx.compose.ui.input.nestedscroll.nestedScroll
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.mascot.FalaTx
import br.casal.gastos.mascot.MascotMonth
import br.casal.gastos.mascot.rememberReducedMotion
import br.casal.gastos.ui.PtBR
import br.casal.gastos.ui.capitalizePt
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import java.time.Instant
import java.time.YearMonth
import java.time.ZoneId
import java.time.format.TextStyle

/** Fila "A revisar" (dúvida / maquininha desconhecida), lida do mesmo repositório da tela A revisar. */
class SummaryExtrasViewModel(repository: TransactionRepository) : ViewModel() {
    val pending: StateFlow<List<TransactionEntity>> = repository.observePending()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
}

private fun resumoDe(items: List<TransactionEntity>): ResumoUi {
    val ganhos = items.filter { it.type == TransactionType.INCOME }.sumOf { it.amountCents }
    val despesas = items.filter { it.type == TransactionType.EXPENSE }
    val gastos = despesas.sumOf { it.amountCents }
    val cats = despesas.groupBy { it.category }
        .map { (k, v) -> k to v.sumOf(TransactionEntity::amountCents) }
        .sortedByDescending { it.second }
    val pessoas = despesas.groupBy { it.person }
        .map { (k, v) -> PessoaFatia(k, v.sumOf(TransactionEntity::amountCents)) }
        .sortedByDescending { it.centavos }
    return ResumoUi(ganhos, gastos, ganhos - gastos, cats, pessoas)
}

private val MESES_CURTOS = arrayOf("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")

private fun dataCurta(millis: Long, zona: ZoneId): String {
    val d = Instant.ofEpochMilli(millis).atZone(zona).toLocalDate()
    return "${d.dayOfMonth} ${MESES_CURTOS[d.monthValue - 1]}"
}

private fun TransactionEntity.paraFala() = FalaTx(
    id = id, centavos = amountCents, receita = type == TransactionType.INCOME,
    descricao = description, categoria = category, quando = occurredAtMillis, banco = bankName,
)

/** Recolhe o palco enquanto a lista rola (nunca some): consome a rolagem para cima primeiro, devolve ao descer até o topo. */
private class ColapsoPalco(private val maxPx: () -> Float) : NestedScrollConnection {
    var offset by mutableFloatStateOf(0f)

    override fun onPreScroll(available: Offset, source: NestedScrollSource): Offset {
        val max = maxPx()
        if (available.y < 0f && offset < max) {
            val novo = (offset - available.y).coerceAtMost(max)
            val usado = novo - offset
            offset = novo
            return Offset(0f, -usado)
        }
        return Offset.Zero
    }

    override fun onPostScroll(consumed: Offset, available: Offset, source: NestedScrollSource): Offset {
        if (available.y > 0f && offset > 0f) {
            val novo = (offset - available.y).coerceAtLeast(0f)
            val usado = offset - novo
            offset = novo
            return Offset(0f, usado)
        }
        return Offset.Zero
    }
}

@Composable
fun SummaryScreen(
    onOpenMascot: () -> Unit = {},
    onOpenReview: () -> Unit = {},
    onOpenTransaction: (String) -> Unit = {},
    onOpenTransactions: () -> Unit = {},
    onAdd: () -> Unit = {},
) {
    val vm = containerViewModel { MonthViewModel(it.repository) }
    val extras = containerViewModel { SummaryExtrasViewModel(it.repository) }
    val month by vm.month.collectAsStateWithLifecycle()
    val items by vm.transactions.collectAsStateWithLifecycle()
    val pendentes by extras.pending.collectAsStateWithLifecycle()

    val ui = remember(items) { resumoDe(items) }
    val zona = remember { ZoneId.systemDefault() }
    val recentes = remember(items) { items.take(30).map { it.paraFala() } }
    val fila = remember(pendentes) { pendentes.take(10).map { it.paraFala() } }
    val mes = MascotMonth(
        ui.ganhos, ui.gastos, ui.categorias.firstOrNull()?.first, ui.categorias.firstOrNull()?.second ?: 0L, pendentes.size,
    )

    val cores = MaterialTheme.gastos.chart
    val fatias = remember(ui, cores) {
        ui.categorias.mapIndexed { i, (nome, c) ->
            CatFatia(nome, c, if (nome.equals("Outros", true)) cores.last() else cores[i % (cores.size - 1)])
        }
    }
    val linhas = remember(items) {
        items.take(6).map {
            LinhaTx(it.id, it.description, it.category, dataCurta(it.occurredAtMillis, zona), it.amountCents, it.type == TransactionType.INCOME)
        }
    }

    var larguraPx by remember { mutableFloatStateOf(0f) }
    val colapso = remember { ColapsoPalco { larguraPx * COLAPSO_MAX } }
    val estado = rememberLazyListState()

    Column(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background)
            .onSizeChanged { larguraPx = it.width.toFloat() }
            .nestedScroll(colapso),
    ) {
        MascotStage(
            mes = mes,
            monthKey = month,
            recentes = recentes,
            pendentes = fila,
            onAlerta = onOpenReview,
            onAbrirTx = onOpenTransaction,
            onTrocarMascote = onOpenMascot,
            fracaoAltura = { if (larguraPx > 0f) 1f - colapso.offset / larguraPx else 1f },
            overlay = { SeletorMesFlutuante(month, vm::shift, Modifier.align(Alignment.BottomCenter).padding(bottom = 14.dp)) },
        )
        ResumoConteudo(
            ui = ui, fatias = fatias, linhas = linhas, mes = month, pendentes = pendentes.size,
            estado = estado, reduzirMovimento = rememberReducedMotion(),
            onOpenReview = onOpenReview, onOpenTransaction = onOpenTransaction,
            onOpenTransactions = onOpenTransactions, onAdd = onAdd,
            modifier = Modifier.weight(1f),
        )
    }
}

/** Quanto do palco recolhe ao rolar (fração da largura): de 1,0 até 0,70 da largura. */
private const val COLAPSO_MAX = 0.30f

