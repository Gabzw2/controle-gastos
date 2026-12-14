package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.PeriodoDia
import kotlin.math.floor
import kotlin.math.sqrt

/*
 * CAMADA SAZONAL (Primavera, Verão, Outono, Inverno, Festas): código puro + desenho em Compose comum (nada de imagens).
 * A enum e as regras de data (porData, codificar/decodificar "AUTO") ficam no core: br.casal.gastos.core.cenario.Estacao.
 *
 * ORDEM DE DESENHO (por quadro), de trás para a frente:
 *   longe -> fundo -> drawEstacaoFundo -> chao -> meio -> drawEstacaoMeio -> [sombra + dragão + rim] -> drawEstacaoFrente -> frente
 *   - Fundo: tinta do céu, raios de sol, fogos ao longe, bokeh, névoa (atrás do palco).
 *   - Meio: coisas presas ao chão do mundo (flores, montinhos de folhas, neve no chão/beirais, guirlanda, árvore/velas):
 *     o dragão passa NA FRENTE delas.
 *   - Frente: partículas aéreas (pétalas, folhas, neve, vagalumes, brilhos) por cima do dragão, atenuadas numa elipse
 *     em volta dele (parâmetro [dragao]) para nunca cobrir o rosto. Com [comMeio] = true a Frente desenha também o
 *     Meio (para quem prefere uma chamada só; aí os adereços ficam na frente do dragão).
 *
 * Tudo é função de (estação, ambiente, câmera, t, ciclo): sem estado, fecha em loop a cada [ciclo] s e não aloca
 * por quadro nos laços de partículas (orçamento em EstacaoParticulas.contagem, <= 120). [reduzido] congela o tempo.
 */

/** Ciclo (s) do loop sazonal no app: pétalas, neve, luzinhas e fogos repetem a cada 24 s sem emenda. */
const val ESTACAO_CICLO_S = 24f

/** Cena sazonal no mundo (px de arte): janela mostra 320x320; a elipse do dragão em volta do corpo/cabeça. */
internal const val DRAG_CENTRO_ACIMA = 80f
internal const val DRAG_RX = 78f
internal const val DRAG_RY = 104f

internal val YC: Float = Mundo.Y_CHAO.toFloat()

/** Estado reutilizável de um quadro (um só objeto; o desenho roda numa thread só). */
internal class EstCtx {
    var s = 1f
    var camX = 0f
    var camY = 0f
    var fase = 0f
    var ciclo = ESTACAO_CICLO_S
    var reduz = false
    var k = 1f
    var temDrag = false
    var dgX = 0f
    var dgY = 0f
    var olhaDir = 1f
    var noite = 0.6f
    var amb = Ambiente.TRABALHO
    val buf = FloatArray(6)

    fun prep(
        scale: Float, cx: Float, cy: Float, t: Float, ciclo: Float, reduzido: Boolean, intens: Float,
        amb: Ambiente, periodo: PeriodoDia?, dragao: Offset?, dirDir: Boolean,
    ) {
        s = scale; camX = cx; camY = cy; this.ciclo = ciclo; reduz = reduzido; k = intens.coerceIn(0f, 1f); this.amb = amb
        val x = if (reduzido) 0.37f else t / ciclo
        fase = x - floor(x)
        noite = when (periodo) { PeriodoDia.MANHA -> 0.1f; PeriodoDia.TARDE -> 0.55f; PeriodoDia.NOITE -> 1f; null -> 0.6f }
        temDrag = dragao != null
        if (dragao != null) { dgX = dragao.x; dgY = dragao.y }
        olhaDir = if (dirDir) 1f else -1f
    }

    /** x/y de tela (px) de um ponto do mundo com fator de paralaxe [f]. */
    fun sx(wx: Float, f: Float = 1f): Float = (wx - camX * f) * s
    fun sy(wy: Float, f: Float = 1f): Float = (wy - camY * f) * s

    /** Fator 0.08..1 que apaga o que passa pela elipse do dragão (posição de TELA em px). */
    fun att(px: Float, py: Float): Float {
        if (!temDrag) return 1f
        val ex = (px - (dgX - camX) * s) / (DRAG_RX * s)
        val ey = (py - (dgY - DRAG_CENTRO_ACIMA - camY) * s) / (DRAG_RY * s)
        val r = sqrt(ex * ex + ey * ey)
        val u = ((r - 0.7f) / 0.8f).coerceIn(0f, 1f)
        return 0.08f + 0.92f * (u * u * (3f - 2f * u))
    }
}

internal val EST = EstCtx()

private fun DrawScope.prep(
    amb: Ambiente, camera: CameraCena, t: Float, ciclo: Float, reduzido: Boolean, intens: Float,
    periodo: PeriodoDia?, dragao: Offset?, dirDir: Boolean,
) = EST.prep(size.width / 320f, camera.x, camera.y, t, ciclo, reduzido, intens, amb, periodo, dragao, dirDir)

/**
 * Atrás do palco (entre longe/fundo e chão): tinta do céu, luz, raios de sol, fogos ao longe, névoa.
 * [intensidade] 0..1 faz o fade na troca de estação; [periodo] ajusta o que é noturno (fogos, vagalumes).
 */
fun DrawScope.drawEstacaoFundo(
    estacao: Estacao, amb: Ambiente, camera: CameraCena, t: Float, reduzido: Boolean,
    ciclo: Float = ESTACAO_CICLO_S, periodo: PeriodoDia? = null, intensidade: Float = 1f,
) {
    if (estacao == Estacao.PADRAO || intensidade <= 0.01f) return
    prep(amb, camera, t, ciclo, reduzido, intensidade, periodo, null, true)
    fundoEstacao(estacao)
}

/** Adereços presos ao chão/alto do mundo (flores, montinhos, neve, guirlanda, árvore, velas): o dragão passa na frente. */
fun DrawScope.drawEstacaoMeio(
    estacao: Estacao, amb: Ambiente, camera: CameraCena, t: Float, reduzido: Boolean,
    ciclo: Float = ESTACAO_CICLO_S, periodo: PeriodoDia? = null, intensidade: Float = 1f,
) {
    if (estacao == Estacao.PADRAO || intensidade <= 0.01f) return
    prep(amb, camera, t, ciclo, reduzido, intensidade, periodo, null, true)
    meioEstacao(estacao)
}

/**
 * Partículas aéreas sobre o palco, atrás do primeiro plano. [dragao] = pé do dragão em coordenadas do MUNDO (atenua tudo
 * numa elipse em volta dele); [olhaDireita] orienta a respiração fria ([respiracao], só no Inverno). [comMeio] também
 * desenha os adereços de [drawEstacaoMeio] (uma chamada só, na frente do dragão).
 */
fun DrawScope.drawEstacaoFrente(
    estacao: Estacao, amb: Ambiente, camera: CameraCena, t: Float, reduzido: Boolean,
    ciclo: Float = ESTACAO_CICLO_S, dragao: Offset? = null, olhaDireita: Boolean = true, respiracao: Boolean = false,
    periodo: PeriodoDia? = null, intensidade: Float = 1f, comMeio: Boolean = false,
) {
    if (estacao == Estacao.PADRAO || intensidade <= 0.01f) return
    prep(amb, camera, t, ciclo, reduzido, intensidade, periodo, dragao, olhaDireita)
    if (comMeio) meioEstacao(estacao)
    frenteEstacao(estacao, respiracao)
}

private fun mul(c: Color, r: Float, g: Float, b: Float) = Color(c.red * r, c.green * g, c.blue * b, c.alpha)
private fun lerpC(a: Color, b: Color, k: Float) = Color(
    a.red + (b.red - a.red) * k, a.green + (b.green - a.green) * k, a.blue + (b.blue - a.blue) * k, a.alpha,
)

/**
 * Ajuste leve da luz do dragão pela estação (tinta e rim; sombra/direção ficam). Primavera: pastel; Verão: quente e
 * claro; Outono: âmbar baixo; Inverno: azul frio e rim gelo; Festas: dourado quente. PADRAO devolve [luz] igual.
 */
fun Estacao.ajusteLuz(luz: LuzCena): LuzCena = when (this) {
    Estacao.PADRAO -> luz
    Estacao.PRIMAVERA -> luz.copy(
        tintaMultiplicativa = mul(luz.tintaMultiplicativa, 1f, 0.99f, 0.97f),
        corRim = lerpC(luz.corRim, Color(0xFFFFD0E6), 0.25f),
    )
    Estacao.VERAO -> luz.copy(
        tintaMultiplicativa = mul(luz.tintaMultiplicativa, 1f, 0.97f, 0.88f),
        corRim = lerpC(luz.corRim, Color(0xFFFFE08A), 0.35f),
        intensidadeSombra = (luz.intensidadeSombra * 1.1f).coerceAtMost(0.9f),
    )
    Estacao.OUTONO -> luz.copy(
        tintaMultiplicativa = mul(luz.tintaMultiplicativa, 1f, 0.92f, 0.78f),
        corRim = lerpC(luz.corRim, Color(0xFFFF9A40), 0.40f),
        alongamento = luz.alongamento * 1.15f,
    )
    Estacao.INVERNO -> luz.copy(
        tintaMultiplicativa = mul(luz.tintaMultiplicativa, 0.86f, 0.93f, 1f),
        corRim = lerpC(luz.corRim, Color(0xFFBFE6FF), 0.45f),
        corRebote = lerpC(luz.corRebote, Color(0xFFBFE0FF), 0.4f),
    )
    Estacao.FESTAS -> luz.copy(
        tintaMultiplicativa = mul(luz.tintaMultiplicativa, 1f, 0.95f, 0.88f),
        corRim = lerpC(luz.corRim, Color(0xFFFFD27A), 0.3f),
    )
}

/** Gradiente vertical de tinta do céu por estação, guardado enquanto a altura não muda (sem recriar por quadro). */
internal object CeuBrush {
    private val h = FloatArray(6)
    private val b = arrayOfNulls<Brush>(6)
    fun get(e: Estacao, altura: Float): Brush {
        val i = e.ordinal
        val atual = b[i]
        if (atual != null && h[i] == altura) return atual
        val cores: Array<Pair<Float, Color>> = when (e) {
            Estacao.PRIMAVERA -> arrayOf(0f to Color(0xFFFFD6EC).copy(alpha = .15f), .45f to Color(0xFFFFF6D0).copy(alpha = .04f), 1f to Color(0xFFBDF5A0).copy(alpha = .13f))
            Estacao.VERAO -> arrayOf(0f to Color(0xFF1E7DFF).copy(alpha = .22f), .5f to Color(0xFF3CA0FF).copy(alpha = .05f), 1f to Color(0xFFFFC060).copy(alpha = .13f))
            Estacao.OUTONO -> arrayOf(0f to Color(0xFFFF9B3A).copy(alpha = .08f), .6f to Color(0xFFFF8A2A).copy(alpha = .11f), 1f to Color(0xFFD8501A).copy(alpha = .22f))
            Estacao.INVERNO -> arrayOf(0f to Color(0xFF7AB0FF).copy(alpha = .26f), .5f to Color(0xFFA6CCFF).copy(alpha = .11f), 1f to Color(0xFFE6F2FF).copy(alpha = .18f))
            Estacao.FESTAS -> arrayOf(0f to Color(0xFF241470).copy(alpha = .22f), .5f to Color(0xFF4A1A70).copy(alpha = .06f), 1f to Color(0xFFB02030).copy(alpha = .10f))
            Estacao.PADRAO -> arrayOf(0f to Color.Transparent, 1f to Color.Transparent)
        }
        val novo = Brush.verticalGradient(colorStops = cores, startY = 0f, endY = altura)
        b[i] = novo; h[i] = altura
        return novo
    }
}
