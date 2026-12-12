package br.casal.gastos.cenario

import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.rotate
import br.casal.gastos.core.cenario.Evento
import br.casal.gastos.mascot.rememberReducedMotion
import kotlin.math.PI
import kotlin.math.sin
import kotlin.random.Random

/**
 * Partículas sazonais leves em Canvas do Compose, por cima do cenário: neve (NATAL), confete (CARNAVAL e ANO_NOVO),
 * corações (NAMORADOS), balões (DIA_DAS_CRIANCAS) e morcegos (HALLOWEEN). Outros eventos não desenham nada.
 *
 * Sem estado por partícula: a posição é função fechada do tempo, então o único estado é o relógio, lido só dentro
 * do desenho (sem recomposição por quadro). Com [rememberReducedMotion] ligado desenha um quadro estático.
 * [ativo] = false pausa o relógio (fora da tela).
 */
@Composable
fun ParticulasSazonais(
    evento: Evento?,
    modifier: Modifier = Modifier,
    ativo: Boolean = true,
) {
    val tipo = evento?.let { tipoDe(it) } ?: return
    val reduzido = rememberReducedMotion()
    val particulas = remember(tipo) { gerar(tipo) }
    val relogio = remember { mutableLongStateOf(0L) }
    val caminho = remember { Path() }

    LaunchedEffect(ativo, reduzido) {
        if (ativo && !reduzido) {
            var inicio = 0L
            while (true) {
                withFrameNanos { t ->
                    if (inicio == 0L) inicio = t
                    relogio.longValue = t - inicio
                }
            }
        }
    }

    Canvas(modifier = modifier) {
        val t = if (reduzido) 3f else relogio.longValue / 1_000_000_000f
        val unidade = minOf(size.width, size.height)
        for (p in particulas) desenhar(tipo, p, t, unidade, caminho)
    }
}

private enum class Tipo { NEVE, CONFETE, CORACAO, BALAO, MORCEGO }

private fun tipoDe(e: Evento): Tipo? = when (e) {
    Evento.NATAL -> Tipo.NEVE
    Evento.CARNAVAL, Evento.ANO_NOVO -> Tipo.CONFETE
    Evento.NAMORADOS -> Tipo.CORACAO
    Evento.DIA_DAS_CRIANCAS -> Tipo.BALAO
    Evento.HALLOWEEN -> Tipo.MORCEGO
    else -> null
}

private class Particula(
    val x0: Float,        // posição horizontal base (0..1)
    val fase: Float,      // 0..1
    val periodo: Float,   // segundos para atravessar a tela
    val tamanho: Float,   // 0.6..1.4
    val balanco: Float,   // amplitude horizontal (fração da largura)
    val freq: Float,      // Hz do balanço
    val cor: Int,         // índice na paleta
)

private fun gerar(tipo: Tipo): List<Particula> {
    val rnd = Random(tipo.ordinal * 7919 + 13)
    val n = when (tipo) {
        Tipo.NEVE -> 22
        Tipo.CONFETE -> 20
        Tipo.CORACAO -> 9
        Tipo.BALAO -> 7
        Tipo.MORCEGO -> 4
    }
    return List(n) {
        Particula(
            x0 = rnd.nextFloat(),
            fase = rnd.nextFloat(),
            periodo = when (tipo) {
                Tipo.NEVE -> 9f + rnd.nextFloat() * 7f
                Tipo.CONFETE -> 6f + rnd.nextFloat() * 5f
                Tipo.CORACAO -> 8f + rnd.nextFloat() * 5f
                Tipo.BALAO -> 12f + rnd.nextFloat() * 6f
                Tipo.MORCEGO -> 8f + rnd.nextFloat() * 6f
            },
            tamanho = 0.6f + rnd.nextFloat() * 0.8f,
            balanco = 0.01f + rnd.nextFloat() * 0.04f,
            freq = 0.15f + rnd.nextFloat() * 0.35f,
            cor = rnd.nextInt(1000),
        )
    }
}

private val CONFETES = listOf(
    Color(0xFFFF4081), Color(0xFFFFC107), Color(0xFF00E5FF), Color(0xFF69F0AE), Color(0xFFB388FF), Color(0xFFFF6E40),
)
private val BALOES = listOf(
    Color(0xFFEF5350), Color(0xFF42A5F5), Color(0xFFFFCA28), Color(0xFF66BB6A), Color(0xFFAB47BC), Color(0xFFFF7043),
)

private fun DrawScope.desenhar(tipo: Tipo, p: Particula, t: Float, unidade: Float, caminho: Path) {
    // u: progresso 0..1 do ciclo (cada partícula com sua fase)
    val u = ((t / p.periodo) + p.fase) % 1f
    val w = size.width
    val h = size.height
    val balanco = sin(2.0 * PI * (t * p.freq + p.fase)).toFloat() * p.balanco * w
    val s = unidade * p.tamanho
    when (tipo) {
        Tipo.NEVE -> {
            val x = p.x0 * w + balanco
            val y = u * (h + 20f) - 10f
            drawCircle(Color.White.copy(alpha = 0.85f), radius = s * 0.012f + 1.5f, center = Offset(x, y))
        }
        Tipo.CONFETE -> {
            val x = p.x0 * w + balanco * 2f
            val y = u * (h + 20f) - 10f
            val cor = CONFETES[p.cor % CONFETES.size]
            rotate(degrees = (t * 120f * p.freq + p.fase * 360f) % 360f, pivot = Offset(x, y)) {
                drawRect(cor, topLeft = Offset(x - s * 0.02f, y - s * 0.01f), size = Size(s * 0.04f, s * 0.02f))
            }
        }
        Tipo.CORACAO -> {
            val x = p.x0 * w + balanco * 2f
            val y = h * (1.05f - u * 1.15f)
            val alfa = (1f - u).coerceIn(0f, 1f) * 0.9f
            coracao(caminho, x, y, s * 0.035f)
            drawPath(caminho, Color(0xFFFF4D6D).copy(alpha = alfa))
        }
        Tipo.BALAO -> {
            val x = p.x0 * w + balanco * 3f
            val y = h * (1.1f - u * 1.25f)
            val cor = BALOES[p.cor % BALOES.size]
            val rx = s * 0.035f
            val ry = s * 0.045f
            drawLine(Color.White.copy(alpha = 0.7f), Offset(x, y + ry), Offset(x + balanco * 0.3f, y + ry + s * 0.12f), strokeWidth = 1.2f)
            drawOval(cor, topLeft = Offset(x - rx, y - ry), size = Size(rx * 2f, ry * 2f))
            drawOval(Color.White.copy(alpha = 0.35f), topLeft = Offset(x - rx * 0.5f, y - ry * 0.6f), size = Size(rx * 0.5f, ry * 0.6f))
        }
        Tipo.MORCEGO -> {
            // atravessa a tela na horizontal, no terço de cima, batendo asa
            val x = u * (w + 80f) - 40f
            val y = h * (0.12f + 0.22f * p.x0) + sin(2.0 * PI * (t * 0.35f + p.fase)).toFloat() * h * 0.04f
            val bater = sin(2.0 * PI * (t * 3.2f + p.fase)).toFloat()
            morcego(caminho, x, y, s * 0.05f, bater)
            drawPath(caminho, Color(0xFF1B1030).copy(alpha = 0.92f))
        }
    }
}

private fun coracao(path: Path, cx: Float, cy: Float, s: Float) {
    path.reset()
    path.moveTo(cx, cy + s * 0.8f)
    path.cubicTo(cx - s * 1.3f, cy - s * 0.1f, cx - s * 0.6f, cy - s * 0.95f, cx, cy - s * 0.35f)
    path.cubicTo(cx + s * 0.6f, cy - s * 0.95f, cx + s * 1.3f, cy - s * 0.1f, cx, cy + s * 0.8f)
    path.close()
}

/** [bater] -1..1 move a ponta das asas para cima/baixo. */
private fun morcego(path: Path, cx: Float, cy: Float, s: Float, bater: Float) {
    val f = bater * s * 0.5f
    path.reset()
    path.moveTo(cx, cy)
    path.quadTo(cx - s * 0.5f, cy - s * 0.6f - f, cx - s, cy - s * 0.1f - f)
    path.quadTo(cx - s * 0.7f, cy + s * 0.1f, cx - s * 0.5f, cy + s * 0.2f)
    path.quadTo(cx - s * 0.3f, cy + s * 0.05f, cx, cy + s * 0.25f)
    path.quadTo(cx + s * 0.3f, cy + s * 0.05f, cx + s * 0.5f, cy + s * 0.2f)
    path.quadTo(cx + s * 0.7f, cy + s * 0.1f, cx + s, cy - s * 0.1f - f)
    path.quadTo(cx + s * 0.5f, cy - s * 0.6f - f, cx, cy)
    path.close()
}
