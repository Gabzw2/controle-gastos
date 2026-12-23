package br.casal.gastos.ui.prints

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.outlined.Delete
import androidx.compose.material.icons.outlined.Image
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.foundation.selection.toggleable
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import br.casal.gastos.core.MoneyParser
import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.prints.Duplicidade
import br.casal.gastos.core.prints.PrintParser
import br.casal.gastos.core.prints.TipoPrint
import br.casal.gastos.ui.CategoryDropdown
import br.casal.gastos.ui.formatBR
import br.casal.gastos.ui.parseAmountCents
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

fun nomeDoTipo(t: TipoPrint): String = when (t) {
    TipoPrint.COMPROVANTE -> "Comprovante"
    TipoPrint.EXTRATO -> "Extrato"
    TipoPrint.FATURA_CARTAO -> "Fatura do cartão"
    TipoPrint.PEDIDO_LOJA -> "Pedido de loja"
    TipoPrint.PEDIDO_DELIVERY -> "Pedido de delivery"
    TipoPrint.DESCONHECIDO -> "Print"
}

private fun plural(n: Int, um: String, varios: String) = if (n == 1) "1 $um" else "$n $varios"

/** Cabeçalho de um print na revisão: miniatura (toque amplia), tipo e quantos lançamentos saíram dele. */
@Composable
fun CabecalhoPrint(numero: Int, imagem: ImagemLida, quantos: Int, onAmpliar: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(top = 12.dp, bottom = 4.dp)
            .semantics(mergeDescendants = true) { heading() },
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        MiniaturaPrint(
            uri = imagem.uri,
            descricao = "Print $numero. Toque para ampliar",
            modifier = Modifier.size(56.dp),
            onClick = onAmpliar,
        )
        Column(Modifier.weight(1f)) {
            Text(
                "Print $numero · ${nomeDoTipo(imagem.tipo)}",
                style = MaterialTheme.typography.titleSmall,
                fontWeight = FontWeight.SemiBold,
            )
            val detalhe = when {
                imagem.falhou -> "Não consegui ler este print"
                quantos == 0 -> "Nada para lançar aqui"
                else -> plural(quantos, "lançamento", "lançamentos")
            }
            val pulei = if (imagem.ignoradas > 0) " · pulei ${plural(imagem.ignoradas, "linha", "linhas")} (saldo, limite, totais, agendados)" else ""
            Text(
                detalhe + pulei,
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

/** Miniatura carregada fora da thread principal, reduzida para não pesar na memória. */
@Composable
fun MiniaturaPrint(uri: Uri, descricao: String, modifier: Modifier = Modifier, onClick: () -> Unit) {
    val context = LocalContext.current
    val bitmap by produceState<ImageBitmap?>(null, uri) {
        value = withContext(Dispatchers.IO) { decodificar(context, uri, 192, 192 * 4) }
    }
    Box(
        modifier = modifier
            .clip(RoundedCornerShape(8.dp))
            .background(MaterialTheme.colorScheme.surfaceVariant)
            .clickable(onClickLabel = "ampliar", role = Role.Button, onClick = onClick)
            .semantics { contentDescription = descricao },
        contentAlignment = Alignment.Center,
    ) {
        val b = bitmap
        if (b != null) {
            Image(b, contentDescription = null, contentScale = ContentScale.Crop, modifier = Modifier.fillMaxSize())
        } else {
            Icon(Icons.Outlined.Image, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

/** O print em tela cheia, rolando na vertical (prints de rolagem são compridos). */
@Composable
fun PrintAmpliado(uri: Uri, numero: Int, onFechar: () -> Unit) {
    val context = LocalContext.current
    val bitmap by produceState<ImageBitmap?>(null, uri) {
        value = withContext(Dispatchers.IO) { decodificar(context, uri, 1440, 12000) }
    }
    Dialog(onDismissRequest = onFechar, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(color = Color.Black, modifier = Modifier.fillMaxSize()) {
            Box(Modifier.fillMaxSize()) {
                val b = bitmap
                if (b != null) {
                    Image(
                        b,
                        contentDescription = "Print $numero ampliado",
                        contentScale = ContentScale.FillWidth,
                        modifier = Modifier.fillMaxWidth().verticalScroll(rememberScrollState()),
                    )
                } else {
                    Text("Abrindo...", color = Color.White, modifier = Modifier.align(Alignment.Center))
                }
                IconButton(
                    onClick = onFechar,
                    modifier = Modifier
                        .align(Alignment.TopEnd)
                        .padding(8.dp)
                        .background(Color.Black.copy(alpha = 0.6f), RoundedCornerShape(50)),
                ) {
                    Icon(Icons.Filled.Close, contentDescription = "Fechar", tint = Color.White)
                }
            }
        }
    }
}

/** Decodifica reduzindo (potência de 2) até caber em [larguraMax] x [alturaMax]. Null se não abrir. */
private fun decodificar(context: Context, uri: Uri, larguraMax: Int, alturaMax: Int): ImageBitmap? = try {
    val limites = BitmapFactory.Options().apply { inJustDecodeBounds = true }
    context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, limites) }
    if (limites.outWidth <= 0 || limites.outHeight <= 0) {
        null
    } else {
        var amostra = 1
        while (limites.outWidth / (amostra * 2) >= larguraMax || limites.outHeight / amostra > alturaMax) amostra *= 2
        val opcoes = BitmapFactory.Options().apply {
            inSampleSize = amostra
            inPreferredConfig = Bitmap.Config.RGB_565
        }
        context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, opcoes) }?.asImageBitmap()
    }
} catch (e: Exception) {
    null
} catch (e: OutOfMemoryError) {
    null
}

@Composable
private fun Selo(texto: String, fundo: Color, cor: Color) {
    Text(
        texto,
        style = MaterialTheme.typography.labelMedium,
        color = cor,
        maxLines = 1,
        modifier = Modifier
            .background(fundo, RoundedCornerShape(50))
            .padding(horizontal = 10.dp, vertical = 4.dp),
    )
}

/** Cartão de um lançamento candidato: marcar, ver selos e avisos, editar ou descartar. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun CartaoCandidato(item: ItemRevisao, onEscolherData: () -> Unit, onDescartar: () -> Unit) {
    val cores = MaterialTheme.colorScheme
    val destaque = item.confira || item.erro != null
    Card(
        modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp),
        colors = CardDefaults.cardColors(
            containerColor = if (item.marcado) cores.surfaceContainerHigh else cores.surfaceContainerLow,
        ),
        border = if (destaque) BorderStroke(2.dp, if (item.erro != null) cores.error else cores.tertiary) else null,
    ) {
        Column(Modifier.padding(start = 4.dp, end = 4.dp, bottom = 8.dp)) {
            val valor = parseAmountCents(item.valorTexto)
            val valorFalado = valor?.let { MoneyParser.formatBRL(it) } ?: "sem valor"
            val sentido = if (item.tipo == TransactionType.INCOME) "Ganho" else "Gasto"
            val titulo = item.descricao.ifBlank { "Sem descrição" }
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .heightIn(min = 56.dp)
                    .toggleable(value = item.marcado, role = Role.Checkbox, onValueChange = { item.marcado = it })
                    .semantics {
                        stateDescription = if (item.marcado) "vai ser salvo" else "não vai ser salvo"
                    },
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Checkbox(checked = item.marcado, onCheckedChange = null, modifier = Modifier.padding(horizontal = 12.dp))
                Column(Modifier.weight(1f).padding(vertical = 8.dp)) {
                    Text(titulo, style = MaterialTheme.typography.titleMedium, maxLines = 2, overflow = TextOverflow.Ellipsis)
                    Text(
                        "$sentido · ${item.data.formatBR()} · ${item.categoria}" + (item.original.banco?.let { " · $it" } ?: ""),
                        style = MaterialTheme.typography.bodySmall,
                        color = cores.onSurfaceVariant,
                    )
                }
                Text(
                    (if (item.tipo == TransactionType.INCOME) "+" else "") + valorFalado,
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                    color = if (item.tipo == TransactionType.INCOME) cores.primary else cores.onSurface,
                    modifier = Modifier.padding(end = 8.dp),
                )
            }

            // selos
            val selos = buildList {
                when (item.veredito.duplicidade) {
                    Duplicidade.CERTO -> add(Triple("Já lançado", cores.errorContainer, cores.onErrorContainer))
                    Duplicidade.PROVAVEL -> add(Triple("Parecido com...", cores.secondaryContainer, cores.onSecondaryContainer))
                    Duplicidade.NOVO -> Unit
                }
                if (item.confira) add(Triple("Confira", cores.tertiaryContainer, cores.onTertiaryContainer))
                val pa = item.original.parcelaAtual
                val pt = item.original.parcelaTotal
                if (pa != null && pt != null) add(Triple("Parcela $pa/$pt", cores.surfaceVariant, cores.onSurfaceVariant))
                else if (pt != null) add(Triple("Em ${pt}x", cores.surfaceVariant, cores.onSurfaceVariant))
            }
            if (selos.isNotEmpty()) {
                FlowRow(
                    modifier = Modifier.padding(horizontal = 12.dp),
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    verticalArrangement = Arrangement.spacedBy(4.dp),
                ) {
                    selos.forEach { (t, f, c) -> Selo(t, f, c) }
                }
            }

            // avisos em texto
            val avisos = buildList {
                item.existente?.let { e ->
                    val onde = "${e.descricao} · ${e.quando.toLocalDate().formatBR()} · ${MoneyParser.formatBRL(e.valorCents)}" +
                        if (e.pendente) " (na fila A revisar)" else ""
                    add(
                        if (item.veredito.duplicidade == Duplicidade.CERTO) "Já existe: $onde"
                        else "Parecido com: $onde. Marque só se for outro lançamento.",
                    )
                }
                if (item.original.data == null && item.imagem >= 0) add("O print não mostra a data: coloquei hoje.")
                addAll(item.original.avisos)
                item.duvida?.let { if (it !in item.original.avisos) add(it) }
                if (item.parcelada && PrintParser.AVISO_PARCELA !in item.original.avisos) add(PrintParser.AVISO_PARCELA)
                item.erro?.let { add(it) }
            }
            avisos.forEach { a ->
                Text(
                    a,
                    style = MaterialTheme.typography.bodySmall,
                    color = if (a == item.erro) cores.error else cores.onSurfaceVariant,
                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 2.dp),
                )
            }

            Row(
                modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                TextButton(onClick = { item.expandido = !item.expandido }) {
                    Text(if (item.expandido) "Fechar edição" else "Editar")
                }
                Spacer(Modifier.weight(1f))
                IconButton(onClick = onDescartar) {
                    Icon(Icons.Outlined.Delete, contentDescription = "Descartar $titulo")
                }
            }

            if (item.expandido) CamposEdicao(item, onEscolherData)
        }
    }
}

@Composable
private fun CamposEdicao(item: ItemRevisao, onEscolherData: () -> Unit) {
    Column(
        modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
            SegmentedButton(
                selected = item.tipo == TransactionType.EXPENSE,
                onClick = { item.mudarTipo(TransactionType.EXPENSE) },
                shape = SegmentedButtonDefaults.itemShape(index = 0, count = 2),
            ) { Text("Gasto") }
            SegmentedButton(
                selected = item.tipo == TransactionType.INCOME,
                onClick = { item.mudarTipo(TransactionType.INCOME) },
                shape = SegmentedButtonDefaults.itemShape(index = 1, count = 2),
            ) { Text("Ganho") }
        }
        OutlinedTextField(
            value = item.valorTexto,
            onValueChange = { t -> item.valorTexto = t.filter { it.isDigit() || it == ',' || it == '.' }.take(14) },
            label = { Text("Valor") },
            prefix = { Text("R$ ") },
            singleLine = true,
            isError = item.erro != null && (parseAmountCents(item.valorTexto) ?: 0L) <= 0L,
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
            modifier = Modifier.fillMaxWidth(),
        )
        OutlinedTextField(
            value = item.descricao,
            onValueChange = item::mudarDescricao,
            label = { Text("Descrição") },
            singleLine = true,
            isError = item.erro != null && item.descricao.isBlank(),
            keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences),
            modifier = Modifier.fillMaxWidth(),
        )
        OutlinedTextField(
            value = item.data.formatBR(),
            onValueChange = {},
            readOnly = true,
            label = { Text("Data") },
            trailingIcon = {
                IconButton(onClick = onEscolherData) {
                    Icon(Icons.Filled.DateRange, contentDescription = "Escolher data")
                }
            },
            modifier = Modifier.fillMaxWidth(),
        )
        CategoryDropdown(selected = item.categoria, onSelected = item::mudarCategoria, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(
            value = item.pessoa,
            onValueChange = { item.pessoa = it },
            label = { Text("Pessoa") },
            singleLine = true,
            keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Words),
            modifier = Modifier.fillMaxWidth(),
        )
    }
}
