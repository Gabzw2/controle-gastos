package br.casal.gastos.ui.theme

import androidx.compose.material3.LocalTextStyle
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.isSpecified

private const val MENOR_ESCALA = 0.6f

/** Uma linha só que diminui a letra até caber: com a letra do celular grande, valor e aba não podem sair cortados. */
@Composable
fun TextoQueCabe(texto: String, modifier: Modifier = Modifier, style: TextStyle = LocalTextStyle.current) {
    val fonte = LocalDensity.current.fontScale
    var escala by remember(texto, fonte) { mutableFloatStateOf(1f) }
    Text(
        texto, modifier,
        style = if (style.fontSize.isSpecified) style.copy(fontSize = style.fontSize * escala) else style,
        maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis,
        onTextLayout = { if (it.hasVisualOverflow && escala > MENOR_ESCALA) escala *= 0.92f },
    )
}
