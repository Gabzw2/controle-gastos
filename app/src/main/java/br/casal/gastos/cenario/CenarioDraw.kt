package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import br.casal.gastos.core.cenario.PeriodoDia
import kotlin.math.PI
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt
import kotlin.math.sin

/*
 * Desenho do MUNDO (só APIs comuns do Compose: roda no app e no harness JVM).
 * Tudo é função pura do tempo [t] (s) dentro de um [ciclo] (s): cada movimento tem um número INTEIRO de voltas por ciclo,
 * então a animação fecha em loop sem emenda (o app usa ciclo longo; a exportação usa o tempo corrido).
 *
 * Cada camada é desenhada deslocada de -camera.x * fator (e -camera.y * fatorY), em px de arte; o DrawScope é escalado para
 * que a janela de Mundo.JANELA px de arte cubra o retângulo. As luzes e as partículas de cada plano são desenhadas DENTRO do
 * transform do plano delas (coordenadas da camada), então ficam presas ao mundo e se espalham por ele inteiro; só o que está
 * na janela é desenhado (culling), então o custo não cresce com o tamanho do mundo.
 */

/** As 5 camadas PNG de um ambiente (altura 448; larguras em [CenarioGeom]). */
class CenarioCamadas(
    val longe: ImageBitmap,
    val fundo: ImageBitmap,
    val chao: ImageBitmap,
    val meio: ImageBitmap,
    val frente: ImageBitmap,
)

private const val DOIS_PI = (2 * PI).toFloat()

private fun frac(x: Float): Float = x - floor(x)

private fun hash(i: Int, salt: Int): Float {
    var x = i * 374761393 + salt * 668265263
    x = (x xor (x ushr 13)) * 1274126177
    x = x xor (x ushr 16)
    return (x and 0xFFFFFF) / 16777216f
}

/** Voltas inteiras por ciclo para uma frequência desejada [hz] (mínimo 1). */
private fun voltas(hz: Float, ciclo: Float): Float = max(1, (hz * ciclo).roundToInt()).toFloat()

private fun sen(x: Float): Float = sin(DOIS_PI * x)

/** Segmentos (x0,y0,x1,y1) de 6 runas num quadrado -1..1. */
private val RUNAS: Array<FloatArray> = arrayOf(
    floatArrayOf(0f, -1f, 0f, 1f, 0f, -0.6f, 0.7f, -1f, 0f, -0.1f, 0.7f, -0.5f),
    floatArrayOf(0f, -1f, 0.7f, 0f, 0.7f, 0f, 0f, 1f, 0f, 1f, -0.7f, 0f, -0.7f, 0f, 0f, -1f),
    floatArrayOf(-0.7f, -0.8f, 0.7f, 0.8f, 0.7f, -0.8f, -0.7f, 0.8f, 0f, -1f, 0f, 1f),
    floatArrayOf(0f, -1f, 0.8f, 0.9f, 0.8f, 0.9f, -0.8f, 0.9f, -0.8f, 0.9f, 0f, -1f),
    floatArrayOf(0f, -1f, 0f, 1f, 0f, 0f, -0.8f, -0.9f, 0f, 0f, 0.8f, -0.9f),
    floatArrayOf(-0.8f, -0.8f, 0.8f, -0.8f, -0.8f, 0.8f, 0.8f, 0.8f, 0f, -0.8f, 0f, 0.8f),
)

private fun Color.a(alfa: Float) = copy(alpha = alfa.coerceIn(0f, 1f))

private fun mix(a: Color, b: Color, k: Float): Color = Color(
    a.red + (b.red - a.red) * k, a.green + (b.green - a.green) * k, a.blue + (b.blue - a.blue) * k, 1f,
)


/**
 * Desenha o mundo visto pela [camera] no tamanho do DrawScope (a janela de 320x320 px de arte cobre o retângulo, centrada).
 * [frente] = false: longe, [ganchoFundo], fundo, chão, meio e as partículas de trás; true: [ganchoFrente], a camada da frente
 * e as partículas da frente (para ficar por cima do mascote). [reduzido] = movimento reduzido: tudo parado.
 *
 * Os ganchos ([ganchoFundo], [ganchoFrente]) recebem o DrawScope já em px de arte da JANELA (0..320; use [mundoParaTela]
 * com a câmera para posicionar coisas do mundo) para quem quiser desenhar algo extra entre as camadas.
 *
 * [estacoes] liga a camada sazonal (ver [EstacaoCena]), na ordem: longe, fundo, ESTAÇÃO-fundo, chão, meio, ESTAÇÃO-meio,
 * (dragão, desenhado pelo MascotView entre as duas passagens), ESTAÇÃO-frente, frente.
 */
fun DrawScope.drawMundo(
    def: CenarioDef,
    camadas: CenarioCamadas?,
    periodo: PeriodoDia,
    t: Float,
    ciclo: Float,
    camera: CameraCena,
    frente: Boolean = false,
    reduzido: Boolean = false,
    ganchoFundo: (DrawScope.() -> Unit)? = null,
    ganchoFrente: (DrawScope.() -> Unit)? = null,
    estacoes: EstacaoCena? = null,
) {
    val s = CenarioGeom.escala(size.width, size.height)
    val ox = (size.width - CenarioGeom.ARTE * s) / 2f
    val oy = (size.height - CenarioGeom.ARTE * s) / 2f
    val tinta = CenarioCatalogo.tinta(periodo)
    val filtro = filtroTinta(tinta.multiplica)
    val pre = preDef(def)
    val tt = if (reduzido) ciclo * 0.37f else t
    val luzK = tinta.luzK
    val vivo = VCtx(tt, ciclo, luzK, reduzido, tinta.multiplica)
    val vivoLuz = VCtx(tt, ciclo, luzK, reduzido)

    /** Janela em px de arte (origem no canto da janela), sem deslocamento de camada. */
    fun janela(bloco: DrawScope.() -> Unit) {
        withTransform({ translate(ox, oy); scale(s, s, Offset.Zero) }) { bloco() }
    }
    /** Plano com fator horizontal [fator]: coordenadas da camada. */
    fun plano(fator: Float, bloco: DrawScope.() -> Unit) {
        val dx = -camera.x * fator
        val dy = -camera.y * CenarioGeom.fatorY(fator)
        withTransform({ translate(ox + dx * s, oy + dy * s); scale(s, s, Offset.Zero) }) { bloco() }
    }
    fun DrawScope.img(im: ImageBitmap) =
        drawImage(
            im,
            srcOffset = IntOffset.Zero, srcSize = IntSize(im.width, im.height),
            dstOffset = IntOffset.Zero, dstSize = IntSize(im.width, im.height),
            colorFilter = filtro, filterQuality = FilterQuality.Low,
        )
    // janela visível (em coordenadas da camada de cada plano) + folga, para cortar o que está fora
    fun vis(fator: Float): FloatArray = pre.vis.also { it[0] = camera.x * fator - 40f; it[1] = camera.x * fator + CenarioGeom.ARTE + 40f }

    if (!frente) {
        if (camadas == null) {
            drawRect(Brush.verticalGradient(listOf(def.reservaTopo, def.reservaBase)))
        } else {
            plano(CenarioGeom.F_LONGE) { img(camadas.longe) }
        }
        plano(CenarioGeom.F_LONGE) {
            vivoLonge(def, vivo, vis(CenarioGeom.F_LONGE))
            for (i in pre.luzesLonge.indices) luz(pre.luzesLonge[i], i, tt, ciclo, luzK, reduzido, vivoLuz)
        }
        if (ganchoFundo != null) janela { ganchoFundo() }
        if (camadas != null) plano(CenarioGeom.F_FUNDO) { img(camadas.fundo) }
        plano(CenarioGeom.F_FUNDO) {
            val v = vis(CenarioGeom.F_FUNDO)
            vivoFundo(def, vivo, v)
            for (i in pre.luzesFundo.indices) { val l = pre.luzesFundo[i]; if (l.x in v[0]..v[1]) luz(l, i + 40, tt, ciclo, luzK, reduzido, vivoLuz) }
            for (e in pre.emissoresFundo) particulas(e, tt, ciclo, luzK, reduzido, v)
        }
        if (camadas != null) {
            plano(CenarioGeom.F_CHAO) { img(camadas.chao) }
            plano(CenarioGeom.F_MEIO) { img(camadas.meio) }
        }
        plano(CenarioGeom.F_MEIO) {
            val v = vis(CenarioGeom.F_MEIO)
            for (i in pre.luzesMeio.indices) { val l = pre.luzesMeio[i]; if (l.x + l.raio >= v[0] && l.x - l.raio <= v[1]) luz(l, i + 80, tt, ciclo, luzK, reduzido, vivoLuz) }
            for (e in pre.emissoresMeio) particulas(e, tt, ciclo, luzK, reduzido, v)
            vivoMeio(def, vivo, v)
        }
        estacoes?.meio(this, def.ambiente, camera, tt, ciclo, reduzido, periodo)
    } else {
        estacoes?.frente(this, def.ambiente, camera, tt, ciclo, reduzido, periodo)
        if (ganchoFrente != null) janela { ganchoFrente() }
        if (camadas != null) plano(CenarioGeom.F_FRENTE) { img(camadas.frente) }
        plano(CenarioGeom.F_MEIO) {
            val v = vis(CenarioGeom.F_MEIO)
            for (e in pre.emissoresFrente) particulas(e, tt, ciclo, luzK, reduzido, v)
        }
        janela { vivoFrente(def, vivo) }
    }
}

private val LUZ_GRAD = GradienteUnitario(0.35f, 0.42f, fimPreto = true)

/** Tinta do período como ColorFilter, reaproveitada enquanto a cor não muda (um por quadro, antes). */
private class TintaPar(val cor: Color, val filtro: ColorFilter)
@Volatile private var tintaPar: TintaPar? = null
private fun filtroTinta(c: Color): ColorFilter {
    val p = tintaPar
    if (p != null && p.cor == c) return p.filtro
    return ColorFilter.tint(c, BlendMode.Modulate).also { tintaPar = TintaPar(c, it) }
}

/** Luzes e emissores de um [CenarioDef] já separados por plano (antes: `.filter{}` novo a cada quadro). */
private class PreDef(def: CenarioDef) {
    val luzesLonge = def.luzes.filter { it.plano == Plano.LONGE }.toTypedArray()
    val luzesFundo = def.luzes.filter { it.plano == Plano.FUNDO }.toTypedArray()
    val luzesMeio = def.luzes.filter { it.plano == Plano.MEIO }.toTypedArray()
    val emissoresFundo = def.emissores.filter { !it.frente && it.plano == Plano.FUNDO }.toTypedArray()
    val emissoresMeio = def.emissores.filter { !it.frente && it.plano == Plano.MEIO }.toTypedArray()
    val emissoresFrente = def.emissores.filter { it.frente }.toTypedArray()
    /** Faixa x visível (min, max) do plano em desenho; reescrita a cada chamada de vis() (uso imediato, na thread de desenho). */
    val vis = FloatArray(2)
}

private const val PRE_CAP = 8
private val preDefs = arrayOfNulls<CenarioDef>(PRE_CAP)
private val preDados = arrayOfNulls<PreDef>(PRE_CAP)
private var preProx = 0

/** PreDef do [def] (comparado por identidade; os defs vêm de caches e vivem a sessão toda). Poucas entradas, rodízio. */
@Synchronized
private fun preDef(def: CenarioDef): PreDef {
    for (i in 0 until PRE_CAP) if (preDefs[i] === def) return preDados[i]!!
    val n = PreDef(def)
    preDefs[preProx] = def; preDados[preProx] = n
    preProx = (preProx + 1) % PRE_CAP
    return n
}

/** Brilho aditivo da luz (+ a chama animada para CHAMA). */
private fun DrawScope.luz(l: LuzCenario, idx: Int, t: Float, ciclo: Float, luzK: Float, reduzido: Boolean, vivo: VCtx) {
    val h = hash(idx, 7) + hash((l.x * 10f).toInt(), 3)
    val f = if (reduzido) 0.85f else when (l.tipo) {
        TipoLuz.CHAMA, TipoLuz.CHAMA_COR -> 0.78f + 0.14f * sen(voltas(6.5f, ciclo) * t / ciclo + h) + 0.08f * sen(voltas(11f, ciclo) * t / ciclo + h * 2.3f)
        TipoLuz.PULSO -> 0.8f + 0.2f * sen(voltas(0.35f, ciclo) * t / ciclo + h)
        TipoLuz.BRASA -> 0.74f + 0.16f * sen(voltas(2.3f, ciclo) * t / ciclo + h) + 0.1f * sen(voltas(5.9f, ciclo) * t / ciclo + h * 3.1f)
        TipoLuz.SOL -> 0.93f + 0.07f * sen(voltas(0.15f, ciclo) * t / ciclo + h)
    }
    val a = (l.forca * luzK * f).coerceIn(0f, 1f)
    // brilho aditivo com gradiente unitário em cache por cor (alfa no drawCircle): sem Brush novo por luz por quadro
    discoRadial(LUZ_GRAD, l.x, l.y, l.raio, l.cor, a, BlendMode.Plus)
    if (l.tipo == TipoLuz.CHAMA) {
        chamaViva(vivo, l.x, l.y + 1.5f, 6.5f + l.raio * 0.05f, 4.4f, h * 7f, 0.9f)
    } else if (l.tipo == TipoLuz.CHAMA_COR) {
        chamaViva(vivo, l.x, l.y + 1.5f, 6.5f + l.raio * 0.05f, 4.4f, h * 7f, 0.9f, cor = l.cor, miolo = Color.White)
    }
}

internal fun DrawScope.particulas(e: Emissor, t: Float, ciclo: Float, luzK: Float, reduzido: Boolean, v: FloatArray) {
    val noite = min(1.3f, 0.75f + luzK * 0.3f)
    for (i in 0 until e.n) {
        val h1 = hash(i, e.tipo.ordinal * 31 + 1)
        val h2 = hash(i, e.tipo.ordinal * 31 + 2)
        val h3 = hash(i, e.tipo.ordinal * 31 + 3)
        val k = max(1, (ciclo / (e.periodo * (0.7f + 0.6f * h1))).roundToInt()).toFloat()
        val p = ciclo / k
        val u = frac(t / p + h2)
        val dx = e.x1 - e.x0
        val dy = e.y1 - e.y0
        // corta o que está longe da janela (x aproximado por tipo; os que andam em linha usam o progresso u)
        val bx = when (e.tipo) {
            TipoParticula.RUNA, TipoParticula.BRASA, TipoParticula.FAISCA -> e.x0 + dx * h3
            TipoParticula.NUVEM -> e.x1 - dx * u
            TipoParticula.VENTO, TipoParticula.FOLHA -> e.x0 + dx * u
            else -> e.x0 + dx * h1
        }
        if (bx < v[0] - 30f || bx > v[1] + 30f) continue
        when (e.tipo) {
            TipoParticula.RUNA -> {
                val x = e.x0 + dx * h3 + sen(u * 2f + h1) * 4f
                val y = e.y1 - dy * u
                val env = sin(PI.toFloat() * u)
                val pisca = 0.55f + 0.45f * sen(u * 3f + h2)
                val a = (env * pisca * e.alfa * noite).coerceIn(0f, 1f)
                val r = e.tam * (0.75f + 0.5f * h1)
                val cor = if (i % 2 == 0) e.cor else e.cor2
                val seg = RUNAS[i % RUNAS.size]
                puff(x, y, r * 2.4f, cor, a * 0.24f, plus = true)
                var j = 0
                while (j < seg.size) {
                    val a0 = Offset(x + seg[j] * r * 0.5f, y + seg[j + 1] * r * 0.5f)
                    val a1 = Offset(x + seg[j + 2] * r * 0.5f, y + seg[j + 3] * r * 0.5f)
                    drawLine(cor.a(a * 0.35f), a0, a1, strokeWidth = 2.4f, cap = StrokeCap.Round, blendMode = BlendMode.Plus)
                    drawLine(Color.White.a(a * 0.9f), a0, a1, strokeWidth = 0.9f, cap = StrokeCap.Round)
                    drawLine(cor.a(a), a0, a1, strokeWidth = 0.9f, cap = StrokeCap.Round, blendMode = BlendMode.Plus)
                    j += 4
                }
            }
            TipoParticula.BRILHO -> {
                val x = e.x0 + dx * h1 + sen(u + h2) * 3f
                val y = e.y0 + dy * h3 + sen(u + h1 + 0.25f) * 3f
                val tw = 0.5f + 0.5f * sen(u * 2f + h2)
                val a = (tw * tw * tw * e.alfa * noite).coerceIn(0f, 1f)
                val r = e.tam * (0.6f + 0.8f * h2)
                if (e.tam >= 2.5f) {
                    puff(x, y, r * 1.9f, e.cor, a * 0.6f, plus = true)
                } else {
                    puff(x, y, r * 3f, e.cor, a * 0.4f, plus = true)
                    drawCircle(Color.White.a(a), r * 0.6f, Offset(x, y))
                    if (a > 0.55f) {
                        drawLine(e.cor.a(a), Offset(x - r * 2.2f, y), Offset(x + r * 2.2f, y), strokeWidth = 0.5f)
                        drawLine(e.cor.a(a), Offset(x, y - r * 2.2f), Offset(x, y + r * 2.2f), strokeWidth = 0.5f)
                    }
                }
            }
            TipoParticula.NUVEM -> {
                val larg = 46f + 50f * h1
                val x = e.x1 - dx * u
                val y = e.y0 + dy * h3
                val a = e.alfa * (0.6f + 0.4f * h2)
                val altura = larg * 0.16f
                drawOval(e.cor2.a(a * 0.8f), Offset(x - larg * 0.5f, y), Size(larg, altura))
                drawOval(e.cor.a(a), Offset(x - larg * 0.34f, y - altura * 0.45f), Size(larg * 0.52f, altura * 1.1f))
                drawOval(e.cor.a(a * 0.9f), Offset(x + larg * 0.02f, y - altura * 0.3f), Size(larg * 0.36f, altura * 0.9f))
            }
            TipoParticula.VENTO -> {
                val x = e.x0 + dx * u
                val y = e.y0 + dy * h3 + sen(u * 2f + h1) * 4f
                val len = 18f + 34f * h2
                val a = sin(PI.toFloat() * u) * e.alfa * 0.5f
                drawLine(e.cor.a(a), Offset(x, y), Offset(x + len, y - len * 0.08f), strokeWidth = 0.8f, cap = StrokeCap.Round)
            }
            TipoParticula.FOLHA -> {
                val x = e.x0 + dx * u
                val y = e.y0 + dy * h3 * 0.6f + dy * 0.4f * u + sen(u * 3f + h1) * 8f
                val a = (sin(PI.toFloat() * u) * 0.95f).coerceIn(0f, 1f)
                rotate(degrees = 360f * (u * 2f + h2), pivot = Offset(x, y)) {
                    drawOval((if (i % 2 == 0) e.cor else e.cor2).a(a), Offset(x - 3.2f, y - 1.4f), Size(6.4f, 2.8f))
                    drawLine(Color(0xFF5A3418).a(a * 0.7f), Offset(x - 3f, y), Offset(x + 3f, y), strokeWidth = 0.4f)
                }
            }
            TipoParticula.BRASA, TipoParticula.FAISCA -> {
                val rapido = e.tipo == TipoParticula.FAISCA
                val x = e.x0 + dx * h3 + sen(u * 2f + h1) * (if (rapido) 3f else 5f) * (0.4f + u)
                val y = e.y1 - dy * u
                val a = ((1f - u) * (1f - u) * min(1f, u * 8f) * e.alfa * noite).coerceIn(0f, 1f)
                val r = e.tam * (0.7f + 0.6f * h2) * (1.1f - 0.6f * u)
                val cor = mix(e.cor, e.cor2, u)
                // cor do brilho em 8 degraus: cada cor nova vira um gradiente guardado, e o contínuo estourava o cache
                val corBrilho = mix(e.cor, e.cor2, (u * 8f).roundToInt() / 8f)
                puff(x, y, r * 3.4f, corBrilho, a * 0.45f, plus = true)
                drawCircle(mix(cor, Color.White, 0.5f).a(a), r, Offset(x, y))
            }
            TipoParticula.VAGALUME -> {
                val cx = e.x0 + dx * h1
                val cy = e.y0 + dy * h3
                val x = cx + sen(u + h1) * 16f
                val y = cy + sen(u * 2f + h2) * 9f
                val pisca = 0.5f + 0.5f * sen(u * 3f + h3)
                val a = (pisca * pisca * noite).coerceIn(0f, 1f)
                val cor = if (i % 2 == 0) e.cor else e.cor2
                puff(x, y, e.tam * 5.5f, cor, a * 0.45f, plus = true)
                drawCircle(mix(cor, Color.White, 0.6f).a(a), e.tam * 0.9f, Offset(x, y))
            }
            TipoParticula.VAPOR -> {
                val x = e.x0 + dx * h1 + sen(u * 1.5f + h2) * 5f * u
                val y = e.y1 - dy * u
                val r = (3f + 8.5f * u) * e.tam
                val a = (sin(PI.toFloat() * u) * 0.24f * e.alfa).coerceIn(0f, 1f)
                drawCircle(e.cor.a(a), r, Offset(x, y))
                drawCircle(e.cor.a(a * 0.7f), r * 0.7f, Offset(x + r * 0.4f, y - r * 0.3f))
            }
        }
    }
}
