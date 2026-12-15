package br.casal.gastos.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListState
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
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import java.time.YearMonth
import java.time.format.TextStyle
import java.util.Locale

private val PtBrLocale = Locale("pt", "BR")

fun YearMonth.titlePt(): String =
    "${month.getDisplayName(TextStyle.FULL, PtBrLocale).replaceFirstChar { it.titlecase(PtBrLocale) }} $year"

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

/** Tudo que o Resumo mostra, já calculado (pura; a tela e a prévia do harness usam o mesmo cálculo). */
@Immutable
class ResumoUi(
    val ganhos: Long,
    val gastos: Long,
    val saldo: Long,
    val categorias: List<Pair<String, Long>>,
    val pessoas: List<PessoaFatia>,
)

/** Corpo do Resumo (lista que rola sob o palco). */
@Composable
fun ResumoConteudo(
    ui: ResumoUi,
    fatias: List<CatFatia>,
    linhas: List<LinhaTx>,
    mes: YearMonth,
    pendentes: Int,
    estado: LazyListState,
    reduzirMovimento: Boolean,
    onOpenReview: () -> Unit,
    onOpenTransaction: (String) -> Unit,
    onOpenTransactions: () -> Unit,
    onAdd: () -> Unit,
    modifier: Modifier = Modifier,
) {
    LazyColumn(
        modifier = modifier.fillMaxWidth(),
        state = estado,
        contentPadding = PaddingValues(start = Espaco.l, end = Espaco.l, top = Espaco.l, bottom = 104.dp),
        verticalArrangement = Arrangement.spacedBy(Espaco.l),
    ) {
        if (pendentes > 0) item { AvisoRevisao(pendentes, onOpenReview) }
        item {
            SaldoCard(ui.saldo, ui.ganhos, ui.gastos, mes.month.getDisplayName(TextStyle.FULL, PtBrLocale))
        }
        item { CategoriasCard(fatias, ui.gastos, reduzirMovimento) }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
                SectionHeader("Últimos lançamentos", acao = if (linhas.isNotEmpty()) "Ver todos" else null, onAcao = onOpenTransactions)
                UltimosCard(linhas, onAbrir = onOpenTransaction, onAdicionar = onAdd)
            }
        }
        if (ui.pessoas.size > 1) item { PessoasCard(ui.pessoas, ui.gastos) }
    }
}

@Composable
private fun AvisoRevisao(qtd: Int, onClick: () -> Unit) {
    val g = MaterialTheme.gastos
    Row(
        Modifier
            .fillMaxWidth()
            .clip(MaterialTheme.shapes.large)
            .background(Color(0xFFFFF1C2))
            .clickable(onClick = onClick)
            .padding(horizontal = Espaco.l, vertical = Espaco.m),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(Espaco.m),
    ) {
        Box(Modifier.size(32.dp).clip(CircleShape).background(g.warn), contentAlignment = Alignment.Center) {
            Icon(Icons.Filled.Warning, contentDescription = null, tint = g.onWarn, modifier = Modifier.size(18.dp))
        }
        Column(Modifier.weight(1f)) {
            Text(
                if (qtd == 1) "1 lançamento para revisar" else "$qtd lançamentos para revisar",
                style = MaterialTheme.typography.titleSmall,
                color = Color(0xFF2A2000),
            )
            Text(
                "Confirme a categoria para o resumo ficar certo.",
                style = MaterialTheme.typography.bodySmall,
                color = Color(0xFF5C4A00),
            )
        }
        Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null, tint = Color(0xFF5C4A00))
    }
}

/** Seletor de mês flutuante sobre o palco (pílula escura translúcida). */
@Composable
fun SeletorMesFlutuante(month: YearMonth, onShift: (Long) -> Unit, modifier: Modifier = Modifier) {
    Row(
        modifier.clip(CircleShape).background(Color(0x8C0B1514)),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconButton(onClick = { onShift(-1) }, Modifier.size(40.dp)) {
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowLeft, contentDescription = "Mês anterior", tint = Color.White)
        }
        Text(
            month.titlePt(),
            style = MaterialTheme.typography.titleSmall,
            color = Color.White,
            modifier = Modifier.padding(horizontal = 6.dp),
        )
        IconButton(onClick = { onShift(1) }, Modifier.size(40.dp)) {
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = "Próximo mês", tint = Color.White)
        }
    }
}
