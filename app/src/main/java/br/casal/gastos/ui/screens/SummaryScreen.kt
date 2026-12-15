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
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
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
import android.app.Activity
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.Saver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.notifications.NotificationAccess
import kotlin.math.min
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
    /** null até a 1ª leitura do banco (as falas do mascote só começam com dados reais). */
    val pending: StateFlow<List<TransactionEntity>?> = repository.observePending()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)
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
private class ColapsoPalco(private val maxPx: () -> Float, inicial: Float = 0f) : NestedScrollConnection {
    var offset by mutableFloatStateOf(inicial)

    companion object {
        /** Guarda o quanto o palco estava recolhido (rotação / volta de outra aba). */
        fun saver(maxPx: () -> Float) = Saver<ColapsoPalco, Float>(save = { it.offset }, restore = { ColapsoPalco(maxPx, it) })
    }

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
    onOpenRotina: () -> Unit = {},
    /** Estado da lista (vem de fora para o FAB recolher quando a lista rola). */
    estado: LazyListState = rememberLazyListState(),
) {
    val vm = containerViewModel { MonthViewModel(it.repository) }
    val extras = containerViewModel { SummaryExtrasViewModel(it.repository) }
    val month by vm.month.collectAsStateWithLifecycle()
    val carregadoMes by vm.carregado.collectAsStateWithLifecycle()
    val pendentesOuNull by extras.pending.collectAsStateWithLifecycle()

    // durante a troca de mês mantém a lista anterior na tela (sem piscar o estado vazio); as falas esperam o mês certo
    val items = carregadoMes?.itens ?: emptyList()
    val pendentes = pendentesOuNull ?: emptyList()
    val dadosProntos = carregadoMes?.mes == month && pendentesOuNull != null
    val pendingCount = pendentes.size

    val ui = remember(items) { resumoDe(items) }
    val zona = remember { ZoneId.systemDefault() }
    val recentes = remember(items) { items.take(30).map { it.paraFala() } }
    val fila = remember(pendentes) { pendentes.take(10).map { it.paraFala() } }
    val mes = MascotMonth(
        ui.ganhos, ui.gastos, ui.categorias.firstOrNull()?.first, ui.categorias.firstOrNull()?.second ?: 0L, pendingCount,
    )

    val cores = MaterialTheme.gastos.chart
    val fatias = remember(ui, cores) { fatiasCategorias(ui.categorias, cores) }
    val linhas = remember(items) {
        items.take(6).map {
            LinhaTx(it.id, it.description, it.category, dataCurta(it.occurredAtMillis, zona), it.amountCents, it.type == TransactionType.INCOME)
        }
    }

    // notificações do banco: oferece ativar no estado vazio quando o acesso ainda não foi dado
    val context = LocalContext.current
    var acessoNotificacoes by remember { mutableStateOf(NotificationAccess.isEnabled(context)) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        acessoNotificacoes = NotificationAccess.isEnabled(context)
        vm.atualizarMesAtual() // o app ficou aberto na virada do mês
    }

    // o palco é escuro por baixo da barra de status: ícones claros enquanto o Resumo está na tela
    val view = LocalView.current
    DisposableEffect(view) {
        val janela = (view.context as? Activity)?.window
        val controle = janela?.let { WindowCompat.getInsetsController(it, view) }
        val antes = controle?.isAppearanceLightStatusBars
        controle?.isAppearanceLightStatusBars = false
        onDispose { if (antes != null) controle?.isAppearanceLightStatusBars = antes }
    }

    BoxWithConstraints(
        Modifier
            .fillMaxSize()
            .background(MaterialTheme.colorScheme.background),
    ) {
        val densidade = LocalDensity.current
        // palco quadrado no celular em pé; em paisagem/tablet no máximo 55% da altura (o conteúdo não some)
        val alturaBasePx = with(densidade) { min(maxWidth.toPx(), maxHeight.toPx() * 0.55f) }
        val alturaBase by rememberUpdatedState(alturaBasePx)
        val colapso = rememberSaveable(saver = ColapsoPalco.saver { alturaBase * COLAPSO_MAX }) {
            ColapsoPalco({ alturaBase * COLAPSO_MAX })
        }

        Column(Modifier.fillMaxSize().nestedScroll(colapso)) {
            MascotStage(
                mes = mes,
                monthKey = month,
                recentes = recentes,
                pendentes = fila,
                pendentesTotal = pendingCount,
                carregado = dadosProntos,
                onAlerta = onOpenReview,
                onAbrirTx = onOpenTransaction,
                onTrocarMascote = onOpenMascot,
                onAdd = onAdd,
                onAbrirRotina = onOpenRotina,
                alturaBase = { alturaBase },
                fracaoAltura = { if (alturaBase > 0f) 1f - colapso.offset / alturaBase else 1f },
                overlay = { SeletorMesFlutuante(month, vm::shift, Modifier.align(Alignment.BottomCenter).padding(bottom = 14.dp)) },
            )
            ResumoConteudo(
                ui = ui, fatias = fatias, linhas = linhas, mes = month, pendentes = pendingCount,
                estado = estado, reduzirMovimento = rememberReducedMotion(),
                onOpenReview = onOpenReview, onOpenTransaction = onOpenTransaction,
                onOpenTransactions = onOpenTransactions, onAdd = onAdd,
                modifier = Modifier.weight(1f),
                mesVazio = dadosProntos && items.isEmpty(),
                onAtivarNotificacoes = if (acessoNotificacoes) null else ({ NotificationAccess.openSettings(context) }),
            )
        }
    }
}

/** Quanto do palco recolhe ao rolar (fração da altura do palco inteiro): de 1,0 até 0,70. */
private const val COLAPSO_MAX = 0.30f
