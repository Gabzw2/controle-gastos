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

/** "45,90" / "1.234,56" / "R$ 45,90" -> centavos. Retorna null se inválido. */
fun parseAmountCents(text: String): Long? {
    var s = text.replace("R$", "").replace(" ", "").trim()
    if (s.isEmpty()) return null
    s = if (s.contains(',')) {
        s.replace(".", "").replace(',', '.')
    } else {
        // só ponto: "45.90" é decimal; "1.234" é milhar
        val parts = s.split('.')
        if (parts.size == 2 && parts[1].length <= 2) s else s.replace(".", "")
    }
    val value = s.toBigDecimalOrNull() ?: return null
    return value.movePointRight(2).setScale(0, java.math.RoundingMode.HALF_UP).toLong()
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
    categories: List<String> = CategoryGuesser.categories,
) {
    var expanded by remember { mutableStateOf(false) }
    val options = (categories + selected).filter { it.isNotBlank() }.distinct()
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
