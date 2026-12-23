package br.casal.gastos.ui

import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExposedDropdownMenuBox
import androidx.compose.material3.ExposedDropdownMenuDefaults
import androidx.compose.material3.MenuAnchorType
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import br.casal.gastos.AppContainer
import br.casal.gastos.GastosApp
import br.casal.gastos.core.CategoryGuesser
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

val PtBR: Locale = Locale("pt", "BR")

val DateFmt: DateTimeFormatter = DateTimeFormatter.ofPattern("dd/MM/yyyy", PtBR)

@Composable
fun rememberContainer(): AppContainer {
    val appContext = LocalContext.current.applicationContext
    return remember(appContext) { (appContext as GastosApp).container }
}

/** Cria um ViewModel recebendo o AppContainer. */
@Composable
inline fun <reified VM : ViewModel> containerViewModel(
    key: String? = null,
    crossinline create: (AppContainer) -> VM,
): VM {
    val container = rememberContainer()
    return viewModel(
        key = key,
        factory = viewModelFactory { initializer { create(container) } },
    )
}

fun String.capitalizePt(): String =
    replaceFirstChar { if (it.isLowerCase()) it.titlecase(PtBR) else it.toString() }

/** Maior valor aceito no campo: R$ 10.000.000,00 (em centavos). */
const val MAX_VALOR_CENTAVOS: Long = 1_000_000_000L

private val SO_NUMERO = Regex("[0-9.,]+")
private val AMERICANO = Regex("""\d{1,3}(,\d{3})+\.\d{0,2}""")
private val ESPACOS = Regex("[\\s\\u00A0]")

/**
 * "45,90" / "1.234,56" / "1234.56" / "R$ 12,30" -> centavos.
 * "1,234.56" (americano) vale 1234,56; "1,234" é ambíguo e é recusado (errar por 1000x é pior).
 * Retorna null se vazio, inválido, negativo ou acima de [MAX_VALOR_CENTAVOS] (sem estourar Long).
 */
fun parseAmountCents(text: String): Long? {
    val s0 = text.replace("R$", "").replace(ESPACOS, "")
    if (s0.isEmpty() || !SO_NUMERO.matches(s0)) return null
    val s = if (s0.contains(',') && s0.lastIndexOf('.') > s0.lastIndexOf(',')) {
        if (!AMERICANO.matches(s0)) return null
        s0.replace(",", "")
    } else if (s0.contains(',')) {
        if (s0.length - s0.lastIndexOf(',') > 3) return null // 3+ casas depois da vírgula
        s0.replace(".", "").replace(',', '.')
    } else {
        // só ponto: "45.90" é decimal; "1.234" é milhar
        val parts = s0.split('.')
        if (parts.size == 2 && parts[1].length <= 2) s0 else s0.replace(".", "")
    }
    val value = s.toBigDecimalOrNull() ?: return null
    // compara em BigDecimal ANTES de converter para Long (número gigante não estoura)
    val cents = value.movePointRight(2).setScale(0, java.math.RoundingMode.HALF_UP)
    if (cents.signum() < 0 || cents > java.math.BigDecimal.valueOf(MAX_VALOR_CENTAVOS)) return null
    return cents.toLong()
}

fun centsToInput(cents: Long): String =
    "${cents / 100},${(cents % 100).toString().padStart(2, '0')}"

fun LocalDate.formatBR(): String = format(DateFmt)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CategoryDropdown(
    selected: String,
    onSelected: (String) -> Unit,
    modifier: Modifier = Modifier,
    label: String = "Categoria",
) {
    var expanded by remember { mutableStateOf(false) }
    val options = (CategoryGuesser.categories + selected).filter { it.isNotBlank() }.distinct()
    ExposedDropdownMenuBox(
        expanded = expanded,
        onExpandedChange = { expanded = it },
        modifier = modifier,
    ) {
        OutlinedTextField(
            value = selected,
            onValueChange = {},
            readOnly = true,
            singleLine = true,
            label = { Text(label) },
            trailingIcon = { ExposedDropdownMenuDefaults.TrailingIcon(expanded = expanded) },
            modifier = Modifier
                .menuAnchor(MenuAnchorType.PrimaryNotEditable)
                .fillMaxWidth(),
        )
        ExposedDropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
            options.forEach { option ->
                DropdownMenuItem(
                    text = { Text(option) },
                    onClick = {
                        onSelected(option)
                        expanded = false
                    },
                )
            }
        }
    }
}
