package br.casal.gastos.ui.screens

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.MoreHoriz
import androidx.compose.material.icons.filled.Movie
import androidx.compose.material.icons.filled.Payments
import androidx.compose.material.icons.filled.Pets
import androidx.compose.material.icons.filled.Restaurant
import androidx.compose.material.icons.filled.School
import androidx.compose.material.icons.filled.ShoppingBag
import androidx.compose.material.icons.filled.ShoppingCart
import androidx.compose.material.icons.filled.SwapHoriz
import androidx.compose.material.icons.filled.DirectionsCar
import androidx.compose.material.icons.filled.LocalHospital
import androidx.compose.material.icons.filled.Subscriptions
import androidx.compose.material.icons.filled.TrendingUp
import androidx.compose.ui.graphics.vector.ImageVector
import java.text.Normalizer

/** Marcas de acento (compilado uma vez: a função roda em cada linha da lista). */
private val MARCAS = Regex("\\p{M}+")

/** Ícone de cada categoria (CategoryGuesser). Fica separado para o harness de prévia trocar por ícones do core. */
fun categoriaIcone(categoria: String): ImageVector {
    val n = Normalizer.normalize(categoria.lowercase(), Normalizer.Form.NFD).replace(MARCAS, "")
    return when (n) {
        "mercado" -> Icons.Filled.ShoppingCart
        "alimentacao" -> Icons.Filled.Restaurant
        "transporte" -> Icons.Filled.DirectionsCar
        "moradia" -> Icons.Filled.Home
        "saude" -> Icons.Filled.LocalHospital
        "lazer" -> Icons.Filled.Movie
        "assinaturas" -> Icons.Filled.Subscriptions
        "compras" -> Icons.Filled.ShoppingBag
        "educacao" -> Icons.Filled.School
        "pets" -> Icons.Filled.Pets
        "transferencias", "pix recebido" -> Icons.Filled.SwapHoriz
        "salario", "outros ganhos", "reembolso" -> Icons.Filled.Payments
        "rendimentos" -> Icons.Filled.TrendingUp
        "outros" -> Icons.Filled.MoreHoriz
        else -> Icons.Filled.Info
    }
}
