package br.casal.gastos.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Face
import androidx.compose.material3.Icon
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import br.casal.gastos.mascot.Fala
import br.casal.gastos.ui.theme.gastos

/*
 * Peças visuais do palco do mascote (balão com rabinho e "!" de alerta). Não dependem de Android nem do mundo: só lêem o
 * [PalcoVisual], que o laço único de quadros (PalcoDiretor) atualiza. Tudo que muda por quadro é lido DENTRO de
 * graphicsLayer/drawBehind, então não há recomposição nem alocação por quadro.
 */

/** Estado de desenho do palco, em px do palco. Escrito pelo diretor; lido só em lambdas de layer/draw. */
@Stable
class PalcoVisual {
    var largura by mutableFloatStateOf(0f)
    var altura by mutableFloatStateOf(0f)

    /** Topo da cabeça do mascote (já suavizado). */
    var cabecaX by mutableFloatStateOf(0f)
    var cabecaY by mutableFloatStateOf(0f)

    /** 0..1: entrada/saída do balão. */
    var balaoEnv by mutableFloatStateOf(0f)

    /** Letras já digitadas da fala atual. */
    var digitados by mutableIntStateOf(0)

    /** -1..1 (seno): pulso do "!". */
    var pulso by mutableFloatStateOf(0f)
    var fala by mutableStateOf<Fala?>(null)

    /** Há itens na fila "A revisar". */
    var alerta by mutableStateOf(false)
}

private const val CAUDA_DP = 26f
private const val MARGEM_DP = 12f

/** O balão nunca sobe até a barra de status / botão de trocar de mascote. */
private const val TOPO_MIN_DP = 56f

/** Calcula onde o balão fica (canto sup. esq., px do palco) para a cabeça em [v]; [out] = x, y. */
private fun posBalao(v: PalcoVisual, w: Float, h: Float, margem: Float, cauda: Float, topoMin: Float, out: FloatArray) {
    val maxX = (v.largura - w - margem).coerceAtLeast(margem)
    out[0] = (v.cabecaX - w / 2f).coerceIn(margem, maxX)
    out[1] = (v.cabecaY - cauda - h).coerceAtLeast(topoMin)
}

/** Balão de fala estilizado, com rabinho apontando para a cabeça do mascote. Entra/sai por [PalcoVisual.balaoEnv]. */
@Composable
fun BoxScope.FalaBalao(visual: PalcoVisual, onClick: (Fala) -> Unit, modifier: Modifier = Modifier) {
    val fala = visual.fala ?: return
    val alerta = fala.alerta
    val fundo = if (alerta) Color(0xFFFFF4CC) else MaterialTheme.colorScheme.surface
    val texto = if (alerta) Color(0xFF2A2000) else MaterialTheme.colorScheme.onSurface
    val borda = if (alerta) MaterialTheme.gastos.warn else Color.Transparent
    val sombra = Color(0x33000000)
    val tam = remember { floatArrayOf(0f, 0f) }
    val pos = remember { floatArrayOf(0f, 0f) }
    val cauda = remember { Path() }
    val semRipple = remember { MutableInteractionSource() }

    Box(
        modifier
            .align(Alignment.TopStart)
            .widthIn(max = 292.dp)
            .graphicsLayer {
                val e = visual.balaoEnv
                posBalao(visual, tam[0], tam[1], MARGEM_DP.dp.toPx(), CAUDA_DP.dp.toPx(), TOPO_MIN_DP.dp.toPx(), pos)
                translationX = pos[0]
                translationY = pos[1]
                // cresce a partir do rabinho (perto da cabeça)
                val sc = 0.75f + 0.25f * e
                scaleX = sc
                scaleY = sc
                alpha = e.coerceIn(0f, 1f)
                transformOrigin = TransformOrigin(
                    ((visual.cabecaX - pos[0]) / tam[0].coerceAtLeast(1f)).coerceIn(0f, 1f), 1f,
                )
            }
            .onSizeChanged { tam[0] = it.width.toFloat(); tam[1] = it.height.toFloat() }
            .drawBehind {
                val w = size.width
                val h = size.height
                val r = 18.dp.toPx()
                posBalao(visual, w, h, MARGEM_DP.dp.toPx(), CAUDA_DP.dp.toPx(), TOPO_MIN_DP.dp.toPx(), pos)
                val tipX = (visual.cabecaX - pos[0]).coerceIn(r, w - r)
                val tipY = visual.cabecaY - pos[1] - 5.dp.toPx()
                val temCauda = tipY > h + 6.dp.toPx()
                val gancho = tipX.coerceIn(r + 8.dp.toPx(), w - r - 8.dp.toPx())
                cauda.reset()
                if (temCauda) {
                    val meia = 9.dp.toPx()
                    cauda.moveTo(gancho - meia, h - 2f)
                    cauda.quadraticTo(gancho - 2.dp.toPx(), h + (tipY - h) * 0.55f, tipX, tipY)
                    cauda.quadraticTo(gancho + 3.dp.toPx(), h + (tipY - h) * 0.40f, gancho + meia, h - 2f)
                    cauda.close()
                }
                val dy = 2.dp.toPx()
                // sombra suave (deslocada) e depois o balão
                drawRoundRect(sombra, Offset(0f, dy), Size(w, h), CornerRadius(r, r))
                if (temCauda) { translateAndFill(cauda, 0f, dy, sombra) }
                drawRoundRect(fundo, Offset.Zero, Size(w, h), CornerRadius(r, r))
                if (temCauda) drawPath(cauda, fundo)
                if (borda != Color.Transparent) {
                    drawRoundRect(borda, Offset.Zero, Size(w, h), CornerRadius(r, r), style = Stroke(2.dp.toPx()))
                }
            }
            .clickable(interactionSource = semRipple, indication = null) { onClick(fala) }
            .padding(horizontal = 14.dp, vertical = 10.dp),
    ) {
        val digitados = visual.digitados.coerceIn(0, fala.texto.length)
        // o texto inteiro invisível reserva o tamanho: o balão não "cresce" enquanto digita
        Text(fala.texto, style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium), color = texto, modifier = Modifier.alpha(0f))
        Text(fala.texto.take(digitados), style = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium), color = texto)
    }
}

private fun androidx.compose.ui.graphics.drawscope.DrawScope.translateAndFill(p: Path, dx: Float, dy: Float, c: Color) {
    translate(dx, dy) { drawPath(p, c) }
}

/** "!" amarelo pulsando no canto da cabeça: há lançamentos para revisar. */
@Composable
fun BoxScope.AlertaBadge(visual: PalcoVisual, onClick: () -> Unit, modifier: Modifier = Modifier) {
    val cor = MaterialTheme.gastos.warn
    val tinta = MaterialTheme.gastos.onWarn
    val semRipple = remember { MutableInteractionSource() }
    Box(
        modifier
            .align(Alignment.TopStart)
            .size(40.dp)
            .graphicsLayer {
                val r = 20.dp.toPx()
                translationX = visual.cabecaX + 40.dp.toPx() - r
                translationY = visual.cabecaY + 2.dp.toPx() - r
                val p = 1f + 0.14f * visual.pulso
                scaleX = p
                scaleY = p
            }
            .drawBehind {
                // anel que se expande e some junto com o pulso
                val t = (visual.pulso + 1f) / 2f
                drawCircle(cor.copy(alpha = 0.35f * (1f - t)), radius = size.minDimension / 2f * (1f + 0.55f * t))
                drawCircle(Color(0x33000000), radius = size.minDimension / 2f - 3.dp.toPx(), center = center + Offset(0f, 1.5.dp.toPx()))
                drawCircle(cor, radius = size.minDimension / 2f - 3.dp.toPx())
            }
            .clip(CircleShape)
            .clickable(interactionSource = semRipple, indication = null, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Text("!", color = tinta, style = MaterialTheme.typography.titleLarge.copy(fontWeight = FontWeight.ExtraBold))
    }
}

/**
 * Tudo que fica sobre o palco: véus (legibilidade), balão, "!" e o botão de trocar de mascote. Separado do MascotStage para a
 * prévia do harness desenhar exatamente estas peças.
 */
@Composable
fun BoxScope.PalcoSobreposicoes(
    visual: PalcoVisual,
    onAbrir: (Fala) -> Unit,
    onAlerta: () -> Unit,
    onTrocarMascote: () -> Unit,
) {
    Box(
        Modifier.fillMaxWidth().height(96.dp).align(Alignment.TopCenter)
            .background(Brush.verticalGradient(listOf(Color(0x66000000), Color.Transparent))),
    )
    Box(
        Modifier.fillMaxWidth().height(110.dp).align(Alignment.BottomCenter)
            .background(Brush.verticalGradient(listOf(Color.Transparent, Color(0x99000000)))),
    )
    FalaBalao(visual, onClick = onAbrir)
    if (visual.alerta) AlertaBadge(visual, onClick = onAlerta)
    Box(
        Modifier
            .align(Alignment.TopEnd)
            .statusBarsPadding()
            .padding(top = 8.dp, end = 12.dp)
            .size(40.dp)
            .clip(CircleShape)
            .background(Color(0x59000000))
            .semantics { contentDescription = "Trocar mascote" }
            .clickable(onClick = onTrocarMascote),
        contentAlignment = Alignment.Center,
    ) {
        Icon(Icons.Filled.Face, contentDescription = null, tint = Color.White, modifier = Modifier.size(22.dp))
    }
}
