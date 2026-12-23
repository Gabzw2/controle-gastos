package br.casal.gastos.cenario

import androidx.compose.runtime.Stable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.Paint
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow

/*
 * Fundo do Resumo: a cena do mascote CONTINUA por baixo dos cartões, sem divisão (só APIs comuns do Compose: roda no
 * harness JVM). A cena vira uma textura minúscula e desfocada ([montarFundo]); embaixo do palco ela é desenhada
 * espelhada a partir da linha exata em que o palco termina, na mesma posição da câmera. Assim as cores dos dois lados da
 * emenda são as mesmas, e uma faixa no pé do palco ([drawFaixaEmenda]) só tira o foco da arte aos poucos.
 *
 * Custo por quadro: uma imagem pequena esticada (sem desfoque em tempo real, que o Android só tem a partir do 12).
 */

/** Lado (px de arte) de cada ponto da textura desfocada. */
private const val PX_ARTE = 8
internal const val FUNDO_W = CenarioGeom.W_CHAO / PX_ARTE
internal const val FUNDO_H = 448 / PX_ARTE

/** Quanto o reflexo é esticado na vertical (as manchas de cor ficam mais longas e calmas). */
private const val ESTICA = 1.3f

/** Limites de luminância do fundo: garantem 4,5:1 para o texto branco (fundo escuro) ou tinta 0xFF101918 (claro). */
internal const val LUM_MAX_ESCURO = 0.16f
internal const val LUM_MIN_CLARO = 0.26f

/** Chão com luminância média acima disto (neve, areia) pede fundo claro (só no tema claro do app). */
private const val LUM_CORTE = 0.30f

/** Cena desfocada: metade de cima espelhada (chão -> céu) e metade de baixo normal (céu -> chão). */
class FundoTextura(val imagem: ImageBitmap, val escuro: Boolean)

/** O que o palco conta para o fundo (qual cena, onde está a câmera, até onde o palco vai). */
@Stable
class CenaDoFundo {
    val mundo = MundoCena()
    var tema by mutableStateOf<String?>(null)
    var ambiente by mutableStateOf(Ambiente.CASA)
    var periodo by mutableStateOf(PeriodoDia.MANHA)

    /** Altura atual do palco em px (encolhe quando a lista rola). */
    var alturaPalco by mutableFloatStateOf(0f)

    /** Quanto a lista já rolou, em px: só dá profundidade às partículas. */
    var rolado by mutableFloatStateOf(0f)

    /** Textura na tela; null = ainda carregando (fundo liso do tema). */
    var textura by mutableStateOf<FundoTextura?>(null)
    var anterior by mutableStateOf<FundoTextura?>(null)

    /** 0..1: troca suave de [anterior] para [textura]. */
    var mistura by mutableFloatStateOf(0f)
}

private fun canal(v: Int): Float {
    val c = v / 255f
    return if (c <= 0.04045f) c / 12.92f else ((c + 0.055f) / 1.055f).pow(2.4f)
}

/** Luminância relativa (WCAG) de um ARGB. */
internal fun luminancia(argb: Int): Float =
    0.2126f * canal(argb shr 16 and 255) + 0.7152f * canal(argb shr 8 and 255) + 0.0722f * canal(argb and 255)

/** Mistura [argb] com preto (ou branco) o mínimo necessário para respeitar o limite de luminância. */
internal fun limitarLuminancia(argb: Int, escuro: Boolean): Int {
    fun ok(c: Int) = if (escuro) luminancia(c) <= LUM_MAX_ESCURO else luminancia(c) >= LUM_MIN_CLARO
    if (ok(argb)) return argb
    val alvo = if (escuro) 0 else 255
    fun com(k: Float): Int {
        fun m(v: Int) = (v + (alvo - v) * k).toInt().coerceIn(0, 255)
        return (0xFF shl 24) or (m(argb shr 16 and 255) shl 16) or (m(argb shr 8 and 255) shl 8) or m(argb and 255)
    }
    var lo = 0f
    var hi = 1f
    repeat(8) { val k = (lo + hi) / 2f; if (ok(com(k))) hi = k else lo = k }
    return com(hi)
}

/** Quem decide claro/escuro é o CHÃO (o terço de baixo): é ele que toca os cartões, e mudar a cor dele marcaria a emenda. */
internal fun chaoClaro(px: IntArray): Boolean {
    val ini = px.size * 2 / 3
    var soma = 0f
    for (i in ini until px.size) soma += luminancia(px[i])
    return soma / (px.size - ini) > LUM_CORTE
}

/** Desfoque por média (3 passadas de raio [r], bordas repetidas), sem alfa. */
internal fun desfocar(px: IntArray, w: Int, h: Int, r: Int = 2) {
    val tmp = IntArray(px.size)
    fun passada(de: IntArray, para: IntArray, horizontal: Boolean) {
        val n = 2 * r + 1
        for (y in 0 until h) for (x in 0 until w) {
            var sr = 0; var sg = 0; var sb = 0
            for (d in -r..r) {
                val c = if (horizontal) de[y * w + (x + d).coerceIn(0, w - 1)] else de[(y + d).coerceIn(0, h - 1) * w + x]
                sr += c shr 16 and 255; sg += c shr 8 and 255; sb += c and 255
            }
            para[y * w + x] = (0xFF shl 24) or ((sr + n / 2) / n shl 16) or ((sg + n / 2) / n shl 8) or (sb + n / 2) / n
        }
    }
    repeat(3) { passada(px, tmp, true); passada(tmp, px, false) }
}

/**
 * Monta a textura do fundo a partir das camadas (rode fora da thread da tela). [temaEscuro] = app no tema escuro: o fundo
 * é sempre escuro; no claro, uma cena de chão bem claro (neve, areia) vira fundo claro.
 */
fun montarFundo(camadas: CenarioCamadas, periodo: PeriodoDia, temaEscuro: Boolean): FundoTextura {
    // 1) cena inteira em tamanho reduzido (4 px de arte por ponto; depois a média 2x2 leva a 8)
    val w2 = FUNDO_W * 2
    val h2 = FUNDO_H * 2
    val cena = ImageBitmap(w2, h2)
    val tela = Canvas(cena)
    val tinta = Paint().apply { filterQuality = FilterQuality.Medium }
    for (im in arrayOf(camadas.longe, camadas.fundo, camadas.chao, camadas.meio)) {
        tela.drawImageRect(im, IntOffset.Zero, IntSize(im.width, im.height), IntOffset.Zero, IntSize(w2, h2), tinta)
    }
    val grande = IntArray(w2 * h2)
    cena.readPixels(grande)
    val m = CenarioCatalogo.tinta(periodo).multiplica
    val px = IntArray(FUNDO_W * FUNDO_H)
    for (y in 0 until FUNDO_H) for (x in 0 until FUNDO_W) {
        var r = 0; var g = 0; var b = 0
        for (dy in 0..1) for (dx in 0..1) {
            val c = grande[(y * 2 + dy) * w2 + x * 2 + dx]
            r += c shr 16 and 255; g += c shr 8 and 255; b += c and 255
        }
        fun t(soma: Int, k: Float) = (soma / 4f * k).toInt().coerceIn(0, 255)
        px[y * FUNDO_W + x] = (0xFF shl 24) or (t(r, m.red) shl 16) or (t(g, m.green) shl 8) or t(b, m.blue)
    }
    // 2) claro ou escuro, limite de luminância (texto legível em qualquer cena) e desfoque
    val escuro = temaEscuro || !chaoClaro(px)
    for (i in px.indices) px[i] = limitarLuminancia(px[i], escuro)
    desfocar(px, FUNDO_W, FUNDO_H)
    for (i in px.indices) px[i] = limitarLuminancia(px[i], escuro) // a média pode passar um pouco do limite
    // 3) espelho em cima, normal embaixo
    val img = ImageBitmap(FUNDO_W, FUNDO_H * 2)
    val saida = Canvas(img)
    val p = Paint().apply { isAntiAlias = false }
    for (y in 0 until FUNDO_H * 2) {
        val linha = if (y < FUNDO_H) FUNDO_H - 1 - y else y - FUNDO_H
        for (x in 0 until FUNDO_W) {
            p.color = Color(px[linha * FUNDO_W + x])
            saida.drawRect(Rect(x.toFloat(), y.toFloat(), x + 1f, y + 1f), p)
        }
    }
    return FundoTextura(img, escuro)
}

private fun DrawScope.textura(img: ImageBitmap, x: Float, y: Float, sx: Float, sy: Float, alfa: Float) {
    withTransform({ translate(x, y); scale(sx, sy, Offset.Zero) }) {
        drawImage(
            img, srcOffset = IntOffset.Zero, srcSize = IntSize(img.width, img.height),
            dstOffset = IntOffset.Zero, dstSize = IntSize(img.width, img.height), alpha = alfa, filterQuality = FilterQuality.Low,
        )
    }
}

/** Linha do mundo (px de arte) em que o palco termina, para um palco de [w] x [h] px. */
internal fun linhaDaEmenda(cameraY: Float, w: Float, h: Float): Float =
    cameraY + CenarioGeom.ARTE / 2f + h / (2f * CenarioGeom.escala(w, h))

/** Continuação da cena, começando em y = 0 deste DrawScope (= borda de baixo do palco, que mede [alturaPalco]). */
fun DrawScope.drawFundoAbaixo(tex: FundoTextura, camera: CameraCena, alturaPalco: Float, alfa: Float = 1f) {
    if (alturaPalco <= 0f || alfa <= 0f) return
    val s = CenarioGeom.escala(size.width, alturaPalco)
    val ox = (size.width - CenarioGeom.ARTE * s) / 2f
    val oculto = Mundo.ALTURA - linhaDaEmenda(camera.y, size.width, alturaPalco)
    val sy = s * ESTICA
    textura(tex.imagem, ox - camera.x * s, -oculto * sy, PX_ARTE * s, PX_ARTE * sy, alfa)
}

/** Faixa no pé do palco (o DrawScope mede só a faixa): a mesma cena, desfocada, no lugar exato. Use com [mascaraEmenda]. */
fun DrawScope.drawFaixaEmenda(tex: FundoTextura, camera: CameraCena, alturaPalco: Float, alfa: Float = 1f) {
    if (alturaPalco <= 0f || alfa <= 0f) return
    val s = CenarioGeom.escala(size.width, alturaPalco)
    val ox = (size.width - CenarioGeom.ARTE * s) / 2f
    val oy = (alturaPalco - CenarioGeom.ARTE * s) / 2f
    val topoMundo = oy - camera.y * s - (alturaPalco - size.height)
    textura(tex.imagem, ox - camera.x * s, topoMundo - Mundo.ALTURA * s, PX_ARTE * s, PX_ARTE * s, alfa)
}

/** Curva suave de 0 a 1 (de cima para baixo), para usar com BlendMode.DstIn numa camada própria. */
fun pincelEmenda(altura: Float, descendo: Boolean = true): Brush {
    val n = 8
    val paradas = Array(n + 1) { i ->
        val u = i / n.toFloat()
        val k = u * u * (3f - 2f * u)
        u to Color.Black.copy(alpha = if (descendo) k else 1f - k)
    }
    return Brush.verticalGradient(*paradas, startY = 0f, endY = altura)
}

/** Aplica [pincel] (feito para a altura toda) só nos [altura] px de baixo; acima disso a faixa fica transparente. */
fun DrawScope.mascaraEmenda(pincel: Brush, altura: Float = size.height) {
    val h = altura.coerceIn(1f, size.height)
    if (h < size.height) drawRect(Color.Transparent, size = Size(size.width, size.height - h), blendMode = BlendMode.Clear)
    withTransform({ scale(1f, h / size.height, Offset(0f, size.height)) }) { drawRect(pincel, blendMode = BlendMode.DstIn) }
}

/** Altura (px) da faixa que perde o foco: começa abaixo dos pés do mascote, também com o palco recolhido ou ele voando. */
internal fun alturaFaixa(cameraY: Float, w: Float, h: Float, minimo: Float, maximo: Float): Float =
    ((linhaDaEmenda(cameraY, w, h) - Mundo.Y_CHAO - 4f) * CenarioGeom.escala(w, h)).coerceIn(minimo, maximo)

/** Partículas do fundo no tema da cena: até 3 tipos dos emissores dela, espalhados pela área toda, poucas de cada. */
internal fun emissoresDoFundo(def: CenarioDef, alturaArte: Float): List<Emissor> {
    val tipos = def.emissores
        .filter { it.tipo != TipoParticula.NUVEM && it.tipo != TipoParticula.VAPOR && it.tipo != TipoParticula.VENTO }
        .distinctBy { it.tipo }
        .take(3)
    val base = tipos.ifEmpty { listOf(Emissor(TipoParticula.BRILHO, 1, 0f, 0f, 1f, 1f, Color(0xFFFFF4D8), periodo = 6f)) }
    val porTipo = max(4, 18 / base.size)
    return base.map {
        it.copy(
            n = porTipo, x0 = 0f, y0 = 0f, x1 = CenarioGeom.ARTE, y1 = alturaArte,
            tam = min(it.tam, 2f) * 1.25f, periodo = max(it.periodo, 7f), frente = false, plano = Plano.MEIO,
        )
    }
}

private val JANELA_X = floatArrayOf(0f, CenarioGeom.ARTE)

/** Desenha [ems] (feitos para [alturaArte]) com a rolagem deslocando tudo um pouco: dá profundidade atrás dos cartões. */
internal fun DrawScope.drawParticulasFundo(ems: List<Emissor>, alturaArte: Float, t: Float, rolado: Float, reduzido: Boolean, alfa: Float) {
    if (alturaArte <= 0f || alfa <= 0f) return
    val s = size.width / CenarioGeom.ARTE
    val desvio = (rolado * 0.2f / s) % alturaArte
    for (volta in 0..1) {
        withTransform({ scale(s, s, Offset.Zero); translate(0f, volta * alturaArte - desvio) }) {
            for (e in ems) particulas(e, if (reduzido) CENARIO_CICLO_S * 0.37f else t, CENARIO_CICLO_S, alfa, reduzido, JANELA_X)
        }
    }
}
