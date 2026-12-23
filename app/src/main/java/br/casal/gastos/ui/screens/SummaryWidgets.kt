package br.casal.gastos.ui.screens

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Button
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos

/* Peças visuais do Resumo: sem ViewModel nem Android, só dados já prontos (a prévia do harness desenha estas mesmas peças). */

@Immutable
data class CatFatia(val nome: String, val centavos: Long, val cor: Color)

@Immutable
data class LinhaTx(
    val id: String,
    val titulo: String,
    val categoria: String,
    val dataTxt: String,
    val centavos: Long,
    val receita: Boolean,
)

@Immutable
data class PessoaFatia(val nome: String, val centavos: Long)

/** Como cartões e títulos se adaptam quando há um cenário atrás deles (Resumo). */
@Immutable
class SobreCenario(val alfaCartao: Float, val texto: Color)

/** null = tela com fundo liso (o normal). */
val LocalSobreCenario = compositionLocalOf<SobreCenario?> { null }

/** Cartão base: fundo de superfície, linha fina e sombra bem leve. Sobre um cenário fica levemente translúcido. */
@Composable
fun AppCard(
    modifier: Modifier = Modifier,
    onClick: (() -> Unit)? = null,
    content: @Composable ColumnScope.() -> Unit,
) {
    val shape = MaterialTheme.shapes.large
    val border = BorderStroke(1.dp, MaterialTheme.gastos.hairline)
    val cenario = LocalSobreCenario.current
    val cor = MaterialTheme.colorScheme.surface.copy(alpha = cenario?.alfaCartao ?: 1f)
    // a sombra apareceria por dentro do cartão translúcido
    val sombra = if (cenario == null) 2.dp else 0.dp
    val inner: @Composable () -> Unit = { Column(Modifier.fillMaxWidth(), content = content) }
    if (onClick != null) {
        Surface(
            onClick = onClick, modifier = modifier, shape = shape, color = cor, contentColor = MaterialTheme.colorScheme.onSurface,
            border = border, shadowElevation = sombra, tonalElevation = 0.dp,
        ) { inner() }
    } else {
        Surface(
            modifier = modifier, shape = shape, color = cor, contentColor = MaterialTheme.colorScheme.onSurface,
            border = border, shadowElevation = sombra, tonalElevation = 0.dp,
        ) { inner() }
    }
}

@Composable
fun SectionHeader(titulo: String, modifier: Modifier = Modifier, acao: String? = null, onAcao: () -> Unit = {}) {
    Row(
        modifier.fillMaxWidth().padding(horizontal = Espaco.xs),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Text(titulo, style = MaterialTheme.typography.titleMedium, color = LocalSobreCenario.current?.texto ?: MaterialTheme.colorScheme.onBackground)
        if (acao != null) {
            TextButton(onClick = onAcao) {
                Text(acao, style = MaterialTheme.typography.labelLarge, color = LocalSobreCenario.current?.texto ?: MaterialTheme.colorScheme.primary)
            }
        }
    }
}

@Composable
private fun IconeRedondo(icone: ImageVector, cor: Color, fundo: Color, tamanho: Int = 32, descricao: String? = null) {
    Box(Modifier.size(tamanho.dp).clip(CircleShape).background(fundo), contentAlignment = Alignment.Center) {
        Icon(icone, contentDescription = descricao, tint = cor, modifier = Modifier.size((tamanho * 0.58f).dp))
    }
}

/** Saldo do mês em destaque, barra ganhos x gastos e os dois totais. */
@Composable
fun SaldoCard(saldo: Long, ganhos: Long, gastos: Long, mesTxt: String, modifier: Modifier = Modifier) {
    val g = MaterialTheme.gastos
    AppCard(modifier) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                Text("Saldo de $mesTxt", Modifier.weight(1f), style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                if (ganhos > 0 || gastos > 0) {
                    val ok = saldo >= 0
                    // sem nenhum ganho lançado o saldo negativo só diz que falta anotar o que entrou
                    val faltaGanho = !ok && ganhos == 0L
                    Row(
                        Modifier.clip(CircleShape)
                            .background(if (ok) g.incomeSoft else if (faltaGanho) MaterialTheme.colorScheme.surfaceVariant else g.expenseSoft)
                            .padding(start = 6.dp, end = 10.dp, top = 3.dp, bottom = 3.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        val tinta = if (ok) g.income else if (faltaGanho) MaterialTheme.colorScheme.onSurfaceVariant else g.expense
                        Icon(
                            if (ok) Icons.Filled.Check else if (faltaGanho) Icons.Filled.Info else Icons.Filled.Warning, contentDescription = null,
                            tint = tinta, modifier = Modifier.size(14.dp),
                        )
                        Spacer(Modifier.width(4.dp))
                        Text(
                            if (ok) "No azul" else if (faltaGanho) "Faltam os ganhos" else "No vermelho",
                            style = MaterialTheme.typography.labelMedium, color = tinta,
                        )
                    }
                }
            }
            Text(
                MoneyParser.formatBRL(saldo),
                style = MaterialTheme.typography.displayMedium,
                color = if (saldo < 0) g.expense else MaterialTheme.colorScheme.onSurface,
            )
            BarraGanhosGastos(ganhos, gastos)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                TotalMini("Ganhos", ganhos, g.income, g.incomeSoft, Icons.Filled.KeyboardArrowUp, Modifier.weight(1f))
                TotalMini("Gastos", gastos, g.expense, g.expenseSoft, Icons.Filled.KeyboardArrowDown, Modifier.weight(1f))
            }
        }
    }
}

@Composable
private fun BarraGanhosGastos(ganhos: Long, gastos: Long) {
    val g = MaterialTheme.gastos
    val trilho = MaterialTheme.colorScheme.surfaceVariant
    val soma = (ganhos + gastos).coerceAtLeast(0L)
    Canvas(Modifier.fillMaxWidth().height(10.dp)) {
        val r = size.height / 2f
        drawRoundRect(trilho, size = size, cornerRadius = androidx.compose.ui.geometry.CornerRadius(r, r))
        if (soma > 0) {
            val gap = 3.dp.toPx()
            val util = size.width - if (ganhos > 0 && gastos > 0) gap else 0f
            val wG = util * ganhos / soma
            val wD = util * gastos / soma
            if (ganhos > 0) drawRoundRect(g.income, Offset.Zero, Size(wG.coerceAtLeast(r * 2), size.height), androidx.compose.ui.geometry.CornerRadius(r, r))
            if (gastos > 0) {
                val x = size.width - wD.coerceAtLeast(r * 2)
                drawRoundRect(g.expense, Offset(x, 0f), Size(wD.coerceAtLeast(r * 2), size.height), androidx.compose.ui.geometry.CornerRadius(r, r))
            }
        }
    }
}

@Composable
private fun TotalMini(titulo: String, centavos: Long, cor: Color, fundo: Color, icone: ImageVector, modifier: Modifier) {
    Row(modifier, verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
        IconeRedondo(icone, cor, fundo, tamanho = 34)
        Column {
            Text(titulo, style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(
                MoneyParser.formatBRL(centavos), style = MaterialTheme.typography.titleSmall,
                color = MaterialTheme.colorScheme.onSurface, maxLines = 1, overflow = TextOverflow.Ellipsis,
            )
        }
    }
}

/**
 * Fatias da rosca: as 5 maiores categorias (fora "Outros") e uma única fatia "Outras" com o resto MAIS a categoria
 * "Outros" (antes eram duas fatias cinza iguais). [categorias] já vem em ordem decrescente; a última cor é a de "Outras".
 */
fun fatiasCategorias(categorias: List<Pair<String, Long>>, cores: List<Color>, max: Int = 5): List<CatFatia> {
    val (outros, nomeadas) = categorias.partition { it.first.equals("Outros", ignoreCase = true) }
    val top = nomeadas.take(max).mapIndexed { i, (nome, c) -> CatFatia(nome, c, cores[i % (cores.size - 1)]) }
    val resto = nomeadas.drop(max).sumOf { it.second } + outros.sumOf { it.second }
    return if (resto > 0) top + CatFatia("Outras", resto, cores.last()) else top
}

/** Rosca de gastos por categoria + legenda ([fatias] já agrupadas por [fatiasCategorias]). */
@Composable
fun CategoriasCard(fatias: List<CatFatia>, total: Long, reduzirMovimento: Boolean, modifier: Modifier = Modifier) {
    AppCard(modifier) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.l)) {
            Text("Para onde foi o dinheiro", style = MaterialTheme.typography.titleMedium)
            if (fatias.isEmpty() || total <= 0) {
                EstadoVazio(
                    icone = Icons.Filled.Info,
                    titulo = "Nenhum gasto neste mês",
                    texto = "Assim que você lançar um gasto, ele aparece aqui dividido por categoria.",
                )
            } else {
                val linhas = fatias
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.l)) {
                    Rosca(linhas, total, reduzirMovimento, Modifier.size(132.dp))
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
                        linhas.forEach { f -> LegendaLinha(f, total) }
                    }
                }
            }
        }
    }
}

@Composable
private fun LegendaLinha(f: CatFatia, total: Long) {
    val pct = (f.centavos * 100f / total)
    Row(verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.size(10.dp).clip(CircleShape).background(f.cor))
        Spacer(Modifier.width(Espaco.s))
        Column(Modifier.weight(1f)) {
            Text(f.nome, style = MaterialTheme.typography.bodyMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(
                MoneyParser.formatBRL(f.centavos), style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1,
            )
        }
        Text(
            (if (pct < 1f) "<1" else pct.toInt().toString()) + "%",
            style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurface,
        )
    }
}

@Composable
private fun Rosca(fatias: List<CatFatia>, total: Long, reduzirMovimento: Boolean, modifier: Modifier) {
    // anima só na 1ª vez: ao voltar de outra tela (ou girar) a rosca já aparece cheia
    var jaAnimou by rememberSaveable { mutableStateOf(false) }
    val progresso = remember { Animatable(if (reduzirMovimento || jaAnimou) 1f else 0f) }
    LaunchedEffect(Unit) {
        if (!reduzirMovimento && !jaAnimou) progresso.animateTo(1f, tween(700))
        jaAnimou = true
    }
    val trilho = MaterialTheme.colorScheme.surfaceVariant
    Box(modifier, contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            val espessura = size.minDimension * 0.17f
            val diam = size.minDimension - espessura
            val topo = Offset((size.width - diam) / 2f, (size.height - diam) / 2f)
            val area = Size(diam, diam)
            drawArc(trilho, 0f, 360f, false, topo, area, style = Stroke(espessura))
            var ang = -90f
            val folga = if (fatias.size > 1) 2.5f else 0f
            val varre = 360f * progresso.value
            var usado = 0f
            for (f in fatias) {
                val fatiaDeg = 360f * f.centavos / total
                val desenhar = (fatiaDeg - folga).coerceAtLeast(0.5f)
                val visivel = (varre - usado).coerceIn(0f, desenhar)
                if (visivel > 0f) drawArc(f.cor, ang + folga / 2f, visivel, false, topo, area, style = Stroke(espessura, cap = StrokeCap.Butt))
                ang += fatiaDeg
                usado += fatiaDeg
            }
        }
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text("Gastos", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(abreviar(total), style = MaterialTheme.typography.titleMedium)
        }
    }
}

/** "R$ 1,2 mil" / "R$ 850" para o miolo da rosca. */
fun abreviar(centavos: Long): String {
    val reais = centavos / 100
    return when {
        reais >= 1_000_000 -> "R$ " + "%.1f".format(java.util.Locale("pt", "BR"), reais / 1_000_000.0) + " mi"
        reais >= 10_000 -> "R$ " + (reais / 1000) + " mil"
        reais >= 1_000 -> "R$ " + "%.1f".format(java.util.Locale("pt", "BR"), reais / 1000.0) + " mil"
        else -> "R$ $reais"
    }
}

/** Divisão por pessoa em barras finas. */
@Composable
fun PessoasCard(pessoas: List<PessoaFatia>, total: Long, modifier: Modifier = Modifier) {
    AppCard(modifier) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            Text("Divisão entre vocês", style = MaterialTheme.typography.titleMedium)
            pessoas.forEachIndexed { i, p ->
                val cor = MaterialTheme.gastos.chart[i % (MaterialTheme.gastos.chart.size - 1)]
                val frac = if (total > 0) (p.centavos.toFloat() / total).coerceIn(0f, 1f) else 0f
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        Text(p.nome, style = MaterialTheme.typography.bodyMedium)
                        Text(
                            MoneyParser.formatBRL(p.centavos) + "  ·  " + (frac * 100).toInt() + "%",
                            style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    val trilho = MaterialTheme.colorScheme.surfaceVariant
                    Canvas(Modifier.fillMaxWidth().height(8.dp)) {
                        val r = androidx.compose.ui.geometry.CornerRadius(size.height / 2f)
                        drawRoundRect(trilho, size = size, cornerRadius = r)
                        if (frac > 0f) drawRoundRect(cor, size = Size((size.width * frac).coerceAtLeast(size.height), size.height), cornerRadius = r)
                    }
                }
            }
        }
    }
}

/** Mês sem nenhum lançamento: um único convite no lugar de Categorias e Últimos. */
@Composable
fun ComeceSeuMesCard(onAdd: () -> Unit, onAtivarNotificacoes: (() -> Unit)?, modifier: Modifier = Modifier) {
    AppCard(modifier) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            EstadoVazio(
                icone = Icons.Filled.Info,
                titulo = "Comece seu mês",
                texto = "Anote um gasto ou ative as notificações do banco",
            )
            Button(onClick = onAdd, modifier = Modifier.fillMaxWidth(), shape = MaterialTheme.shapes.medium) {
                Text("Lançar agora")
            }
            if (onAtivarNotificacoes != null) {
                OutlinedButton(onClick = onAtivarNotificacoes, modifier = Modifier.fillMaxWidth(), shape = MaterialTheme.shapes.medium) {
                    Text("Ativar notificações")
                }
            }
        }
    }
}

/** Últimos lançamentos (confirmados do mês). */
@Composable
fun UltimosCard(linhas: List<LinhaTx>, onAbrir: (String) -> Unit, onAdicionar: () -> Unit, modifier: Modifier = Modifier) {
    AppCard(modifier) {
        if (linhas.isEmpty()) {
            Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
                EstadoVazio(
                    icone = Icons.Filled.Info,
                    titulo = "Nada lançado ainda",
                    texto = "Anote um gasto ou um ganho para começar o mês. As notificações dos bancos também entram sozinhas.",
                )
                Button(onClick = onAdicionar, modifier = Modifier.fillMaxWidth(), shape = MaterialTheme.shapes.medium) {
                    Text("Adicionar lançamento")
                }
            }
        } else {
            Column(Modifier.padding(vertical = Espaco.xs)) {
                linhas.forEachIndexed { i, l ->
                    LinhaLancamento(l, onClick = { onAbrir(l.id) })
                    if (i < linhas.lastIndex) {
                        Box(Modifier.padding(start = 68.dp, end = Espaco.l).fillMaxWidth().height(1.dp).background(MaterialTheme.gastos.hairline))
                    }
                }
            }
        }
    }
}

@Composable
private fun LinhaLancamento(l: LinhaTx, onClick: () -> Unit) {
    val g = MaterialTheme.gastos
    val cor = if (l.receita) g.income else MaterialTheme.colorScheme.onSurfaceVariant
    val fundo = if (l.receita) g.incomeSoft else MaterialTheme.colorScheme.surfaceVariant
    Row(
        Modifier.fillMaxWidth().clickable(onClick = onClick).padding(horizontal = Espaco.l, vertical = Espaco.m),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(Espaco.m),
    ) {
        IconeRedondo(categoriaIcone(l.categoria), cor, fundo, tamanho = 40)
        Column(Modifier.weight(1f)) {
            Text(l.titulo, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Medium, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(
                l.categoria + "  ·  " + l.dataTxt, style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis,
            )
        }
        Text(
            (if (l.receita) "+ " else "- ") + MoneyParser.formatBRL(l.centavos),
            style = MaterialTheme.typography.titleSmall,
            color = if (l.receita) g.income else MaterialTheme.colorScheme.onSurface,
            maxLines = 1,
        )
    }
}

@Composable
fun EstadoVazio(icone: ImageVector, titulo: String, texto: String, modifier: Modifier = Modifier) {
    Column(modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
        IconeRedondo(icone, MaterialTheme.colorScheme.primary, MaterialTheme.colorScheme.primaryContainer, tamanho = 48)
        Text(titulo, style = MaterialTheme.typography.titleSmall, textAlign = TextAlign.Center)
        Text(
            texto, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
            textAlign = TextAlign.Center,
        )
    }
}
