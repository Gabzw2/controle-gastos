package br.casal.gastos.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/*
 * Identidade visual: papel frio + tinta petróleo, com verde (ganhos), coral (gastos) e âmbar (alerta) como únicas cores
 * "de significado". Claro e escuro próprios (sem cor dinâmica do sistema, para o app ter a mesma cara em todo aparelho).
 */

/** Cores de significado e do gráfico que o Material não tem. */
@Immutable
class GastosColors(
    val income: Color,
    val expense: Color,
    val warn: Color,
    val onWarn: Color,
    val incomeSoft: Color,
    val expenseSoft: Color,
    /** Linha fina de cartão/divisória. */
    val hairline: Color,
    /** Categorias do gráfico (a última é "Outros"). */
    val chart: List<Color>,
)

private val ChartLight = listOf(
    Color(0xFF0E9F8E), Color(0xFF5B6CF0), Color(0xFFE9A100), Color(0xFFE5484D),
    Color(0xFF2E9BE0), Color(0xFF9B5DE5), Color(0xFF7CB518), Color(0xFF8A9A97),
)
private val ChartDark = listOf(
    Color(0xFF3FD0BE), Color(0xFF8B97FF), Color(0xFFFFC445), Color(0xFFFF7A72),
    Color(0xFF58B8F5), Color(0xFFC08BFF), Color(0xFFA5D84A), Color(0xFF7E8E8B),
)

private val LightGastos = GastosColors(
    income = Color(0xFF0A7A54), expense = Color(0xFFC0353B),
    warn = Color(0xFFFFC21A), onWarn = Color(0xFF3A2A00),
    incomeSoft = Color(0xFFDDF4EA), expenseSoft = Color(0xFFFBE4E4),
    hairline = Color(0xFFE1E7E5), chart = ChartLight,
)
private val DarkGastos = GastosColors(
    income = Color(0xFF3DD598), expense = Color(0xFFFF7A72),
    warn = Color(0xFFFFC21A), onWarn = Color(0xFF3A2A00),
    incomeSoft = Color(0xFF123A2D), expenseSoft = Color(0xFF3F1F1F),
    hairline = Color(0xFF263230), chart = ChartDark,
)

private val LightColors = lightColorScheme(
    primary = Color(0xFF0B6B6A),
    onPrimary = Color.White,
    primaryContainer = Color(0xFFCFEFEA),
    onPrimaryContainer = Color(0xFF00302F),
    secondary = Color(0xFF3F5755),
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFE3ECEA),
    onSecondaryContainer = Color(0xFF14201F),
    tertiary = Color(0xFFB07A00),
    onTertiary = Color.White,
    // aviso "A revisar" do Resumo (âmbar claro / tinta escura)
    tertiaryContainer = Color(0xFFFFE9A8),
    onTertiaryContainer = Color(0xFF3A2A00),
    background = Color(0xFFF1F4F3),
    onBackground = Color(0xFF101918),
    surface = Color(0xFFFFFFFF),
    onSurface = Color(0xFF101918),
    surfaceVariant = Color(0xFFE6ECEA),
    onSurfaceVariant = Color(0xFF55635F),
    surfaceTint = Color(0xFF0B6B6A),
    surfaceBright = Color(0xFFFFFFFF),
    surfaceDim = Color(0xFFD9E0DE),
    surfaceContainerLowest = Color(0xFFFFFFFF),
    surfaceContainerLow = Color(0xFFF7F9F8),
    surfaceContainer = Color(0xFFF1F4F3),
    surfaceContainerHigh = Color(0xFFE9EEED),
    surfaceContainerHighest = Color(0xFFE1E8E6),
    outline = Color(0xFF8A9A97),
    outlineVariant = Color(0xFFD5DDDB),
    error = Color(0xFFD93F45),
    onError = Color.White,
)

private val DarkColors = darkColorScheme(
    primary = Color(0xFF4FD1C5),
    onPrimary = Color(0xFF00302E),
    primaryContainer = Color(0xFF12403E),
    onPrimaryContainer = Color(0xFFB4F0EA),
    secondary = Color(0xFFA9C2BE),
    onSecondary = Color(0xFF0F2220),
    secondaryContainer = Color(0xFF223130),
    onSecondaryContainer = Color(0xFFD3E8E4),
    tertiary = Color(0xFFFFC21A),
    onTertiary = Color(0xFF3A2A00),
    tertiaryContainer = Color(0xFF4A3800),
    onTertiaryContainer = Color(0xFFFFE9A8),
    background = Color(0xFF0B1110),
    onBackground = Color(0xFFE6EDEB),
    surface = Color(0xFF131B1A),
    onSurface = Color(0xFFE6EDEB),
    surfaceVariant = Color(0xFF1E2928),
    onSurfaceVariant = Color(0xFF9DADAA),
    surfaceTint = Color(0xFF4FD1C5),
    surfaceBright = Color(0xFF2A3634),
    surfaceDim = Color(0xFF0B1110),
    surfaceContainerLowest = Color(0xFF080D0C),
    surfaceContainerLow = Color(0xFF101716),
    surfaceContainer = Color(0xFF161F1E),
    surfaceContainerHigh = Color(0xFF1C2625),
    surfaceContainerHighest = Color(0xFF243130),
    outline = Color(0xFF6F807C),
    outlineVariant = Color(0xFF2B3836),
    error = Color(0xFFFF7A72),
    onError = Color(0xFF3F0D0A),
)

/** Números sempre com largura fixa (tnum): os valores em coluna não "dançam". */
private const val TNUM = "tnum"

private val AppTypography = Typography(
    displayLarge = TextStyle(fontFamily = FontFamily.Default, fontWeight = FontWeight.Bold, fontSize = 44.sp, lineHeight = 48.sp, letterSpacing = (-1.2).sp, fontFeatureSettings = TNUM),
    displayMedium = TextStyle(fontFamily = FontFamily.Default, fontWeight = FontWeight.Bold, fontSize = 36.sp, lineHeight = 40.sp, letterSpacing = (-1).sp, fontFeatureSettings = TNUM),
    displaySmall = TextStyle(fontFamily = FontFamily.Default, fontWeight = FontWeight.Bold, fontSize = 30.sp, lineHeight = 34.sp, letterSpacing = (-0.6).sp, fontFeatureSettings = TNUM),
    headlineMedium = TextStyle(fontWeight = FontWeight.SemiBold, fontSize = 26.sp, lineHeight = 32.sp, letterSpacing = (-0.4).sp),
    headlineSmall = TextStyle(fontWeight = FontWeight.SemiBold, fontSize = 22.sp, lineHeight = 28.sp, letterSpacing = (-0.3).sp),
    titleLarge = TextStyle(fontWeight = FontWeight.SemiBold, fontSize = 20.sp, lineHeight = 26.sp, letterSpacing = (-0.2).sp),
    titleMedium = TextStyle(fontWeight = FontWeight.SemiBold, fontSize = 16.sp, lineHeight = 22.sp, letterSpacing = 0.sp),
    titleSmall = TextStyle(fontWeight = FontWeight.SemiBold, fontSize = 14.sp, lineHeight = 20.sp, letterSpacing = 0.1.sp),
    bodyLarge = TextStyle(fontWeight = FontWeight.Normal, fontSize = 16.sp, lineHeight = 23.sp),
    bodyMedium = TextStyle(fontWeight = FontWeight.Normal, fontSize = 14.sp, lineHeight = 20.sp),
    bodySmall = TextStyle(fontWeight = FontWeight.Normal, fontSize = 12.sp, lineHeight = 16.sp, letterSpacing = 0.1.sp),
    labelLarge = TextStyle(fontWeight = FontWeight.SemiBold, fontSize = 14.sp, lineHeight = 20.sp, letterSpacing = 0.1.sp),
    labelMedium = TextStyle(fontWeight = FontWeight.Medium, fontSize = 12.sp, lineHeight = 16.sp, letterSpacing = 0.2.sp),
    labelSmall = TextStyle(fontWeight = FontWeight.Medium, fontSize = 11.sp, lineHeight = 14.sp, letterSpacing = 0.3.sp),
)

private val AppShapes = Shapes(
    extraSmall = RoundedCornerShape(6.dp),
    small = RoundedCornerShape(10.dp),
    medium = RoundedCornerShape(16.dp),
    large = RoundedCornerShape(22.dp),
    extraLarge = RoundedCornerShape(30.dp),
)

private val LocalGastosColors = staticCompositionLocalOf { LightGastos }

/** Escala de espaçamento do app (múltiplos de 4 dp): use estes em vez de números soltos. */
object Espaco {
    val xs = 4.dp
    val s = 8.dp
    val m = 12.dp
    val l = 16.dp
    val xl = 24.dp
    val xxl = 32.dp
}

val MaterialTheme.gastos: GastosColors
    @Composable @ReadOnlyComposable get() = LocalGastosColors.current

@Composable
fun GastosTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    val colorScheme: ColorScheme = if (darkTheme) DarkColors else LightColors
    CompositionLocalProvider(LocalGastosColors provides (if (darkTheme) DarkGastos else LightGastos)) {
        MaterialTheme(colorScheme = colorScheme, typography = AppTypography, shapes = AppShapes, content = content)
    }
}

/** Verde usado para ganhos. */
@Composable
@ReadOnlyComposable
fun incomeColor(): Color = LocalGastosColors.current.income

/** Vermelho (coral) usado para gastos. */
@Composable
@ReadOnlyComposable
fun expenseColor(): Color = LocalGastosColors.current.expense
