package br.casal.gastos.ui.treinador

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.screens.EstadoVazio
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos

/* Peças comuns das telas do treinador: mesma cara do Resumo (AppCard 22 dp, escala Espaco, tema petróleo, alvos de 48 dp). */

fun brl(centavos: Long): String = MoneyParser.formatBRL(centavos)

/** Tela com barra de topo (voltar; sem a seta quando [onBack] é null, ex.: aba) e lista que rola. [conteudo] monta os itens. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TelaTreinador(
    titulo: String,
    onBack: (() -> Unit)?,
    acoes: @Composable RowScope.() -> Unit = {},
    fab: @Composable () -> Unit = {},
    conteudo: LazyListScope.() -> Unit,
) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(titulo, maxLines = 1, overflow = TextOverflow.Ellipsis) },
                navigationIcon = {
                    if (onBack != null) {
                        IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Voltar") }
                    }
                },
                actions = acoes,
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background),
            )
        },
        floatingActionButton = fab,
        containerColor = MaterialTheme.colorScheme.background,
    ) { padding ->
        LazyColumn(
            Modifier.fillMaxSize().padding(padding),
            contentPadding = PaddingValues(start = Espaco.l, end = Espaco.l, top = Espaco.s, bottom = 104.dp),
            verticalArrangement = Arrangement.spacedBy(Espaco.l),
            content = conteudo,
        )
    }
}

/** Cartão com título e conteúdo, padding padrão. */
@Composable
fun CartaoSecao(titulo: String?, modifier: Modifier = Modifier, onClick: (() -> Unit)? = null, conteudo: @Composable () -> Unit) {
    AppCard(modifier.fillMaxWidth(), onClick = onClick) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            if (titulo != null) Text(titulo, style = MaterialTheme.typography.titleMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
            conteudo()
        }
    }
}

/** Estado vazio que ensina: ícone, título, texto e um botão. */
@Composable
fun VazioQueEnsina(icone: ImageVector, titulo: String, texto: String, botao: String?, onBotao: () -> Unit) {
    AppCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            EstadoVazio(icone = icone, titulo = titulo, texto = texto)
            if (botao != null) {
                Button(onClick = onBotao, modifier = Modifier.fillMaxWidth().height(48.dp), shape = MaterialTheme.shapes.medium) {
                    Text(botao, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
            }
        }
    }
}

/** Linha "rótulo ........ valor". */
@Composable
fun LinhaValor(rotulo: String, valor: String, destaque: Boolean = false, cor: Color = Color.Unspecified) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Text(
            rotulo, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis,
        )
        Text(
            valor, style = if (destaque) MaterialTheme.typography.titleSmall else MaterialTheme.typography.bodyMedium,
            fontWeight = if (destaque) FontWeight.SemiBold else FontWeight.Normal,
            color = if (cor == Color.Unspecified) MaterialTheme.colorScheme.onSurface else cor, maxLines = 1,
        )
    }
}

/**
 * Barra de progresso arredondada. [frac] 0..1 (cortado); [marcas] = posições (0..1) de risquinhos, ex.: 0,8 e 1,0 nos
 * limites. [descricao] vai para o leitor de tela.
 */
@Composable
fun BarraProgresso(
    frac: Float,
    cor: Color,
    modifier: Modifier = Modifier,
    altura: Dp = 10.dp,
    marcas: List<Float> = emptyList(),
    descricao: String? = null,
) {
    val trilho = MaterialTheme.colorScheme.surfaceVariant
    val marca = MaterialTheme.colorScheme.onSurfaceVariant.copy(alpha = 0.55f)
    val f = frac.coerceIn(0f, 1f)
    Canvas(
        modifier.fillMaxWidth().height(altura).then(
            if (descricao != null) Modifier.semantics { contentDescription = descricao } else Modifier,
        ),
    ) {
        val r = CornerRadius(size.height / 2f, size.height / 2f)
        drawRoundRect(trilho, size = size, cornerRadius = r)
        if (f > 0f) drawRoundRect(cor, Offset.Zero, Size((size.width * f).coerceAtLeast(size.height), size.height), r)
        marcas.forEach { m ->
            val x = (size.width * m.coerceIn(0f, 1f)).coerceIn(1.dp.toPx(), size.width - 1.dp.toPx())
            drawRect(marca, Offset(x - 1.dp.toPx(), -2.dp.toPx()), Size(2.dp.toPx(), size.height + 4.dp.toPx()))
        }
    }
}

/** Selo redondo pequeno com texto (ex.: "Alvo do plano", "80%"). */
@Composable
fun Selo(texto: String, fundo: Color, tinta: Color, modifier: Modifier = Modifier) {
    Box(
        modifier.clip(CircleShape).background(fundo).padding(horizontal = 10.dp, vertical = 3.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(texto, style = MaterialTheme.typography.labelMedium, color = tinta, maxLines = 1, softWrap = false)
    }
}

/** Ícone num círculo (mesma linguagem do Resumo). */
@Composable
fun IconeCirculo(icone: ImageVector, cor: Color, fundo: Color, tamanho: Dp = 40.dp) {
    Box(Modifier.size(tamanho).clip(CircleShape).background(fundo), contentAlignment = Alignment.Center) {
        Icon(icone, contentDescription = null, tint = cor, modifier = Modifier.size(tamanho * 0.55f))
    }
}

/** Campo de valor em reais (teclado numérico). */
@Composable
fun CampoDinheiro(valor: String, onValor: (String) -> Unit, rotulo: String, modifier: Modifier = Modifier) {
    val invalido = valor.isNotBlank() && parseAmountCents(valor) == null
    OutlinedTextField(
        value = valor,
        onValueChange = { novo -> onValor(novo.filter { it.isDigit() || it == ',' || it == '.' }.take(14)) },
        label = { Text(rotulo, maxLines = 1, overflow = TextOverflow.Ellipsis) },
        prefix = { Text("R$ ") },
        singleLine = true,
        isError = invalido,
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
        modifier = modifier.fillMaxWidth(),
    )
}

/** Campo de número inteiro (dia, percentual). */
@Composable
fun CampoNumero(valor: String, onValor: (String) -> Unit, rotulo: String, modifier: Modifier = Modifier, sufixo: String? = null, decimal: Boolean = false) {
    OutlinedTextField(
        value = valor,
        onValueChange = { novo -> onValor(novo.filter { it.isDigit() || (decimal && (it == ',' || it == '.')) }.take(6)) },
        label = { Text(rotulo, maxLines = 1, overflow = TextOverflow.Ellipsis) },
        suffix = if (sufixo != null) ({ Text(sufixo) }) else null,
        singleLine = true,
        keyboardOptions = KeyboardOptions(keyboardType = if (decimal) KeyboardType.Decimal else KeyboardType.Number),
        modifier = modifier.fillMaxWidth(),
    )
}

/** Diálogo de formulário com "Salvar" (habilitado por [podeSalvar]) e "Cancelar". */
@Composable
fun DialogoForm(
    titulo: String,
    podeSalvar: Boolean,
    onSalvar: () -> Unit,
    onFechar: () -> Unit,
    textoSalvar: String = "Salvar",
    extra: (@Composable () -> Unit)? = null,
    conteudo: @Composable () -> Unit,
) {
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text(titulo) },
        text = { Column(verticalArrangement = Arrangement.spacedBy(Espaco.m)) { conteudo() } },
        confirmButton = { TextButton(onClick = onSalvar, enabled = podeSalvar) { Text(textoSalvar) } },
        dismissButton = {
            Row {
                extra?.invoke()
                TextButton(onClick = onFechar) { Text("Cancelar") }
            }
        },
    )
}

/** Percentual em texto com o "%" colado. */
fun pct(n: Int): String = "$n%"

/** Cores de progresso suaves (nunca vermelho de alarme: o cheio usa âmbar). */
@Composable
fun corNivel(pct: Int): Color {
    val g = MaterialTheme.gastos
    return when {
        pct >= 100 -> g.warn
        pct >= 80 -> MaterialTheme.colorScheme.tertiary
        else -> MaterialTheme.colorScheme.primary
    }
}

/** "12,5" (%) -> 1250 centésimos; null se inválido. */
fun parseCentesimos(texto: String): Int? {
    val t = texto.trim().replace(',', '.')
    if (t.isEmpty()) return null
    val v = t.toBigDecimalOrNull() ?: return null
    if (v.signum() < 0 || v > java.math.BigDecimal(100)) return null
    return v.movePointRight(2).setScale(0, java.math.RoundingMode.HALF_UP).toInt()
}

/** 1250 -> "12,5". */
fun centesimosTexto(c: Int): String {
    val inteiro = c / 100
    val resto = c % 100
    return if (resto == 0) "$inteiro" else "$inteiro," + resto.toString().padStart(2, '0').trimEnd('0')
}

/**
 * Últimos movimentos (pagamentos de dívida ou depósitos/retiradas de meta), cada um com "Desfazer".
 * Só os [max] mais recentes; o resto fica no histórico.
 */
@Composable
fun ListaMovimentos(
    movimentos: List<br.casal.gastos.data.treinador.MovimentoEntity>,
    onDesfazer: (br.casal.gastos.data.treinador.MovimentoEntity) -> Unit,
    max: Int = 5,
) {
    if (movimentos.isEmpty()) return
    val zona = java.time.ZoneId.systemDefault()
    val fmt = java.time.format.DateTimeFormatter.ofPattern("dd/MM")
    Column(verticalArrangement = Arrangement.spacedBy(0.dp)) {
        Text("Movimentos", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
        movimentos.sortedByDescending { it.quandoMillis }.take(max).forEach { m ->
            val dia = java.time.Instant.ofEpochMilli(m.quandoMillis).atZone(zona).toLocalDate().format(fmt)
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text(
                    "$dia · " + (if (m.valorCents < 0) "-" else "") + brl(kotlin.math.abs(m.valorCents)) +
                        (if (m.txId != null) " · lançado" else ""),
                    Modifier.weight(1f), style = MaterialTheme.typography.bodySmall, maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
                TextButton(onClick = { onDesfazer(m) }) { Text("Desfazer") }
            }
        }
    }
}
