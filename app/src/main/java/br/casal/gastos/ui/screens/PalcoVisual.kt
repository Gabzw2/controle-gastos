package br.casal.gastos.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.shape.RoundedCornerShape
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
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.width
import androidx.compose.material.icons.filled.Pets
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.IconButtonDefaults
import androidx.compose.material3.minimumInteractiveComponentSize
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextOverflow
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
import br.casal.gastos.mascot.FalaAcao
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

    /** Tamanho medido do balão (px); 0 = sem balão. O "!" se ancora nele. */
    var balaoW by mutableFloatStateOf(0f)
    var balaoH by mutableFloatStateOf(0f)

    /** Letras já digitadas da fala atual. */
    var digitados by mutableIntStateOf(0)

    /** -1..1 (seno): pulso do "!". */
    var pulso by mutableFloatStateOf(0f)

    /** O anel do "!" ainda pulsa (só nos 3 primeiros ciclos). */
    var anel by mutableStateOf(false)
    var fala by mutableStateOf<Fala?>(null)

    /** Há itens na fila "A revisar". */
    var alerta by mutableStateOf(false)
}

private const val CAUDA_DP = 26f
private const val MARGEM_DP = 12f

/** Abaixo da barra de status: a linha de botões do topo (atalho da rotina e trocar mascote) ocupa 48 dp + margens. */
private const val TOPO_LINHA_DP = 60f

/** Meia largura da cabeça do mascote (px de dp) usada para o balão desviar dela quando ele voa alto. */
private const val CABECA_MEIA_DP = 46f

/** Balões de fala: o cenário é escuro nos dois temas, então o balão é SEMPRE claro (contraste fixo). */
private val BALAO_FUNDO = Color(0xFFFFFFFF)
private val BALAO_TEXTO = Color(0xFF101918)
private val BALAO_ALERTA_FUNDO = Color(0xFFFFF4CC)

/**
 * Calcula onde o balão fica (canto sup. esq., px do palco) para a cabeça em [v]; [out] = x, y.
 * Normal: acima da cabeça. Se a cabeça está tão alta que o balão a cobriria (ele voa), o balão vai para o LADO da cabeça
 * (o lado com mais espaço), preso abaixo da linha de botões do topo.
 */
private fun posBalao(v: PalcoVisual, w: Float, h: Float, margem: Float, cauda: Float, topoMin: Float, cabecaMeia: Float, out: FloatArray) {
    val maxX = (v.largura - w - margem).coerceAtLeast(margem)
    val y = v.cabecaY - cauda - h
    if (y >= topoMin) {
        out[0] = (v.cabecaX - w / 2f).coerceIn(margem, maxX)
        out[1] = y
        return
    }
    out[1] = topoMin
    val esquerda = v.cabecaX - cabecaMeia - w
    val direita = v.cabecaX + cabecaMeia
    out[0] = if (v.cabecaX > v.largura / 2f) esquerda.coerceIn(margem, maxX) else direita.coerceIn(margem, maxX)
}

/** Balão de fala estilizado, com rabinho apontando para a cabeça do mascote. Entra/sai por [PalcoVisual.balaoEnv]. */
@Composable
fun BoxScope.FalaBalao(
    visual: PalcoVisual,
    topoMinPx: Float,
    onClick: (Fala) -> Unit,
    modifier: Modifier = Modifier,
    onAcao: (Fala, FalaAcao) -> Unit = { _, _ -> },
) {
    val fala = visual.fala ?: return
    val alerta = fala.alerta
    val fundo = if (alerta) BALAO_ALERTA_FUNDO else BALAO_FUNDO
    val texto = BALAO_TEXTO
    val borda = if (alerta) MaterialTheme.gastos.warn else Color.Transparent
    val sombra = Color(0x33000000)
    val pos = remember { floatArrayOf(0f, 0f) }
    val cauda = remember { Path() }
    val semRipple = remember { MutableInteractionSource() }
    val estilo = MaterialTheme.typography.bodyMedium.copy(fontWeight = FontWeight.Medium)
    val comBotoes = fala.acoes.isNotEmpty()

    Box(
        modifier
            .align(Alignment.TopStart)
            .widthIn(max = if (comBotoes) 300.dp else 260.dp)
            .graphicsLayer {
                val e = visual.balaoEnv
                val tw = visual.balaoW
                posBalao(visual, tw, visual.balaoH, MARGEM_DP.dp.toPx(), CAUDA_DP.dp.toPx(), topoMinPx, CABECA_MEIA_DP.dp.toPx(), pos)
                translationX = pos[0]
                translationY = pos[1]
                // cresce a partir do rabinho (perto da cabeça)
                val sc = 0.75f + 0.25f * e
                scaleX = sc
                scaleY = sc
                alpha = e.coerceIn(0f, 1f)
                transformOrigin = TransformOrigin(
                    ((visual.cabecaX - pos[0]) / tw.coerceAtLeast(1f)).coerceIn(0f, 1f), 1f,
                )
            }
            .onSizeChanged { visual.balaoW = it.width.toFloat(); visual.balaoH = it.height.toFloat() }
            .drawBehind {
                val w = size.width
                val h = size.height
                val r = 18.dp.toPx()
                val folga = r + 8.dp.toPx()
                val dy = 2.dp.toPx()
                posBalao(visual, w, h, MARGEM_DP.dp.toPx(), CAUDA_DP.dp.toPx(), topoMinPx, CABECA_MEIA_DP.dp.toPx(), pos)
                // balão estreito demais para o rabinho (coerceIn com mín > máx lançaria exceção): só o corpo
                val podeCauda = w >= 2f * folga
                val tipX = if (podeCauda) (visual.cabecaX - pos[0]).coerceIn(r, w - r) else 0f
                val tipY = visual.cabecaY - pos[1] - 5.dp.toPx()
                val temCauda = podeCauda && tipY > h + 6.dp.toPx()
                cauda.reset()
                if (temCauda) {
                    val gancho = tipX.coerceIn(folga, w - folga)
                    val meia = 9.dp.toPx()
                    cauda.moveTo(gancho - meia, h - 2f)
                    cauda.quadraticTo(gancho - 2.dp.toPx(), h + (tipY - h) * 0.55f, tipX, tipY)
                    cauda.quadraticTo(gancho + 3.dp.toPx(), h + (tipY - h) * 0.40f, gancho + meia, h - 2f)
                    cauda.close()
                }
                // sombra suave (deslocada) e depois o balão
                drawRoundRect(sombra, Offset(0f, dy), Size(w, h), CornerRadius(r, r))
                if (temCauda) { translateAndFill(cauda, 0f, dy, sombra) }
                drawRoundRect(fundo, Offset.Zero, Size(w, h), CornerRadius(r, r))
                if (temCauda) drawPath(cauda, fundo)
                if (borda != Color.Transparent) {
                    drawRoundRect(borda, Offset.Zero, Size(w, h), CornerRadius(r, r), style = Stroke(2.dp.toPx()))
                }
            }
            .then(
                if (comBotoes) {
                    // com botões: o corpo do balão não avança (só os botões agem); o texto é lido e os botões são focáveis
                    Modifier
                } else {
                    Modifier
                        .clearAndSetSemantics {
                            contentDescription = fala.texto
                            role = Role.Button
                            onClick(label = if (alerta) "Revisar" else "Próxima dica") { onClick(fala); true }
                            if (alerta) liveRegion = LiveRegionMode.Polite
                        }
                        .clickable(interactionSource = semRipple, indication = null) { onClick(fala) }
                },
            )
            .padding(horizontal = 14.dp, vertical = 10.dp),
    ) {
        if (!comBotoes) {
            // o texto inteiro invisível reserva o tamanho: o balão não "cresce" enquanto digita
            Text(fala.texto, style = estilo, color = texto, maxLines = 3, overflow = TextOverflow.Ellipsis, modifier = Modifier.alpha(0f))
            TextoDigitado(visual, fala.texto, estilo, texto)
        } else {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Box(Modifier.semantics { contentDescription = fala.texto; liveRegion = LiveRegionMode.Polite }) {
                    Text(fala.texto, style = estilo, color = texto, maxLines = 3, overflow = TextOverflow.Ellipsis, modifier = Modifier.alpha(0f).clearAndSetSemantics { })
                    TextoDigitado(visual, fala.texto, estilo, texto, Modifier.clearAndSetSemantics { })
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    fala.acoes.take(3).forEach { acao ->
                        BotaoBalao(acao.rotulo, Modifier.weight(1f)) { onAcao(fala, acao) }
                    }
                }
            }
        }
    }
}

/** Só este texto recompõe a cada letra (~34 por segundo); o balão e os botões ficam parados. */
@Composable
private fun TextoDigitado(visual: PalcoVisual, texto: String, estilo: TextStyle, cor: Color, modifier: Modifier = Modifier) {
    val digitados = visual.digitados.coerceIn(0, texto.length)
    Text(texto.take(digitados), style = estilo, color = cor, maxLines = 3, overflow = TextOverflow.Ellipsis, modifier = modifier)
}

/** Fundo e tinta fixos dos botões do balão (o balão é sempre claro). */
private val BOTAO_FUNDO = Color(0xFFDDF1ED)
private val BOTAO_BORDA = Color(0xFF9CCFC6)
private val BOTAO_TEXTO = Color(0xFF0B4F4E)

/** Botão de 40 dp dentro do balão. */
@Composable
private fun BotaoBalao(rotulo: String, modifier: Modifier = Modifier, onClick: () -> Unit) {
    Box(
        modifier
            .height(40.dp)
            .clip(RoundedCornerShape(20.dp))
            .background(BOTAO_FUNDO)
            .border(1.dp, BOTAO_BORDA, RoundedCornerShape(20.dp))
            .clickable(role = Role.Button, onClick = onClick)
            .semantics { contentDescription = rotulo }
            .padding(horizontal = 8.dp),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            rotulo, color = BOTAO_TEXTO, style = MaterialTheme.typography.labelMedium.copy(fontWeight = FontWeight.SemiBold),
            maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis, modifier = Modifier.clearAndSetSemantics { },
        )
    }
}

private fun androidx.compose.ui.graphics.drawscope.DrawScope.translateAndFill(p: Path, dx: Float, dy: Float, c: Color) {
    translate(dx, dy) { drawPath(p, c) }
}

/**
 * "!" amarelo no canto superior direito do balão (ou na cabeça, sem balão): há lançamentos para revisar. Alvo de 48 dp;
 * o anel pulsa só nos 3 primeiros ciclos ([PalcoVisual.anel]).
 */
@Composable
fun BoxScope.AlertaBadge(visual: PalcoVisual, quantidade: Int, topoMinPx: Float, onClick: () -> Unit, modifier: Modifier = Modifier) {
    val cor = MaterialTheme.gastos.warn
    val tinta = MaterialTheme.gastos.onWarn
    val semRipple = remember { MutableInteractionSource() }
    val pos = remember { floatArrayOf(0f, 0f) }
    val descricao = if (quantidade == 1) "1 lançamento para revisar" else "$quantidade lançamentos para revisar"
    Box(
        modifier
            .align(Alignment.TopStart)
            .size(48.dp)
            .graphicsLayer {
                val meio = 24.dp.toPx()
                val bw = visual.balaoW
                if (visual.fala != null && bw > 0f && visual.balaoEnv > 0f) {
                    posBalao(visual, bw, visual.balaoH, MARGEM_DP.dp.toPx(), CAUDA_DP.dp.toPx(), topoMinPx, CABECA_MEIA_DP.dp.toPx(), pos)
                    // centro do "!" no canto sup. dir. do balão, deslocado (-12 dp, -12 dp)
                    translationX = pos[0] + bw - 12.dp.toPx() - meio
                    translationY = pos[1] - 12.dp.toPx() - meio
                } else {
                    translationX = visual.cabecaX + 40.dp.toPx() - meio
                    translationY = visual.cabecaY + 2.dp.toPx() - meio
                }
                val p = 1f + 0.10f * visual.pulso
                scaleX = p
                scaleY = p
            }
            .drawBehind {
                val raio = 18.dp.toPx()
                if (visual.anel) {
                    // anel que se expande e some junto com o pulso (só nos primeiros ciclos)
                    val t = (visual.pulso + 1f) / 2f
                    drawCircle(cor.copy(alpha = 0.35f * (1f - t)), radius = raio * (1f + 0.45f * t))
                }
                drawCircle(Color(0x33000000), radius = raio, center = center + Offset(0f, 1.5.dp.toPx()))
                drawCircle(cor, radius = raio)
            }
            .semantics {
                contentDescription = descricao
                role = Role.Button
            }
            .clip(CircleShape)
            .clickable(interactionSource = semRipple, indication = null, onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        Text("!", color = tinta, style = MaterialTheme.typography.titleLarge.copy(fontWeight = FontWeight.ExtraBold))
    }
}

/** Pílula do palco que mostra o ambiente da rotina ("Trabalho · até 12:00") e abre "Minha rotina". */
@Composable
fun AtalhoRotina(icone: ImageVector, texto: String, onClick: () -> Unit, modifier: Modifier = Modifier) {
    Box(
        modifier
            .minimumInteractiveComponentSize()
            .clip(CircleShape)
            .background(Color(0x8C0B1514))
            .clickable(onClickLabel = "Abrir minha rotina", onClick = onClick)
            .padding(start = 10.dp, end = 12.dp, top = 6.dp, bottom = 6.dp),
        contentAlignment = Alignment.Center,
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(icone, contentDescription = null, tint = Color.White, modifier = Modifier.size(16.dp))
            Spacer(Modifier.width(6.dp))
            Text(texto, color = Color.White, style = MaterialTheme.typography.labelMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
    }
}

/**
 * Tudo que fica sobre o palco: véus (legibilidade), balão, "!", atalho da rotina e o botão de trocar de mascote.
 * Separado do MascotStage para a prévia do harness desenhar exatamente estas peças.
 */
@Composable
fun BoxScope.PalcoSobreposicoes(
    visual: PalcoVisual,
    onAbrir: (Fala) -> Unit,
    onAlerta: () -> Unit,
    onTrocarMascote: () -> Unit,
    pendentes: Int = 0,
    atalho: Pair<ImageVector, String>? = null,
    onAtalho: () -> Unit = {},
    onAcao: (Fala, FalaAcao) -> Unit = { _, _ -> },
) {
    val densidade = LocalDensity.current
    // com alerta, o "!" fica acima do canto do balão: desce o balão para o "!" não encostar nos botões do topo
    val topoMinPx = WindowInsets.statusBars.getTop(densidade) +
        with(densidade) { (TOPO_LINHA_DP + if (visual.alerta) 26f else 0f).dp.toPx() }
    Box(
        Modifier.fillMaxWidth().height(96.dp).align(Alignment.TopCenter)
            .background(Brush.verticalGradient(listOf(Color(0x66000000), Color.Transparent))),
    )
    Box(
        Modifier.fillMaxWidth().height(110.dp).align(Alignment.BottomCenter)
            .background(Brush.verticalGradient(listOf(Color.Transparent, Color(0x99000000)))),
    )
    FalaBalao(visual, topoMinPx, onClick = onAbrir, onAcao = onAcao)
    if (visual.alerta) AlertaBadge(visual, pendentes, topoMinPx, onClick = onAlerta)
    if (atalho != null) {
        AtalhoRotina(
            atalho.first, atalho.second, onAtalho,
            Modifier.align(Alignment.TopStart).statusBarsPadding().padding(start = 8.dp, top = 4.dp),
        )
    }
    IconButton(
        onClick = onTrocarMascote,
        modifier = Modifier
            .align(Alignment.TopEnd)
            .statusBarsPadding()
            .padding(top = 4.dp, end = 8.dp)
            .size(48.dp),
        colors = IconButtonDefaults.iconButtonColors(containerColor = Color(0x59000000), contentColor = Color.White),
    ) {
        Icon(Icons.Filled.Pets, contentDescription = "Trocar mascote", modifier = Modifier.size(22.dp))
    }
}
