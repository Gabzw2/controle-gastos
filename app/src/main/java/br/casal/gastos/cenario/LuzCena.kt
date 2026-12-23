package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.withTransform
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sqrt

/*
 * Ligação luz do cenário -> dragão (dados puros + uma função de desenho; Compose comum, roda no harness JVM).
 *
 * O integrador (MascotView/PuppetDraw) usa assim, para o ambiente/período/tempo em curso:
 *   val luz = luzCena(ambiente, periodo, t)                       // t = mesmo tempo do drawCenario (s)
 *   drawSombraProjetada(feet, larguraCorpoPx, luz)                // ANTES do sprite (depois do chão da aura)
 *   sprite com ColorFilter.tint(luz.tintaMultiplicativa, BlendMode.Modulate)   // luz do ambiente + noite escura
 *   rim (negro_rim.webp) com BlendMode.Plus tingido por luz.corRim // alfa = força; já pulsa com a luz do ambiente
 *   (opcional) rebote: gradiente de baixo p/ cima com luz.corRebote nos pés, BlendMode.Plus.
 */

/**
 * Luz principal de um ambiente num instante.
 * - [tintaMultiplicativa]: cor (alfa 1) que MULTIPLICA o sprite (branco = sem mudança). Já inclui o período do dia
 *   (noite escurece e esfria o dragão junto com o cenário).
 * - [corRim]: cor da luz de contorno; o alfa é a força (0..1) e oscila com a luz (vela/fogo tremendo).
 * - [direcaoLuz]: vetor unitário NO PLANO DO CHÃO, em eixos de tela (x direita, y para BAIXO = para o observador), apontando
 *   do foco de luz para o dragão. A sombra cai nessa direção. Ex.: (0.3, 0.95) = luz vinda de trás e da esquerda.
 * - [lado]: -1 luz vem da esquerda, +1 da direita, 0 de trás/de cima (para o rim lateral).
 * - [intensidadeSombra]: opacidade máxima (0..1) da sombra projetada; [alongamento]: comprimento em larguras de corpo;
 *   [corSombra]: tom da sombra (nunca preto puro: leva um pouco da cor do ambiente).
 * - [corRebote]: luz que o chão devolve embaixo do dragão (alfa = força), para tingir as patas.
 */
data class LuzCena(
    val tintaMultiplicativa: Color,
    val corRim: Color,
    val direcaoLuz: Offset,
    val lado: Float,
    val intensidadeSombra: Float,
    val alongamento: Float,
    val corSombra: Color,
    val corRebote: Color,
)

/** Perfil estático de luz de um ambiente (antes de período e tremulação). */
internal data class PerfilLuz(
    val tinta: Color,
    val rim: Color,
    val rimForca: Float,
    val dir: Offset,
    val lado: Float,
    val sombra: Float,
    val longa: Float,
    val corSombra: Color,
    val rebote: Color,
    /** Quanto a luz principal treme (0 = estável como a janela, 1 = fogo). */
    val tremor: Float,
    /** Quanto a sombra é "do sol" (some à noite) em vez de fogo/cristal (fica). */
    val solar: Float,
)

object LuzCenaCatalogo {
    private fun norm(x: Float, y: Float): Offset {
        val n = sqrt(x * x + y * y).coerceAtLeast(1e-4f)
        return Offset(x / n, y / n)
    }

    internal fun perfil(a: Ambiente): PerfilLuz = when (a) {
        // janela gótica atrás (luar frio) + cristais ciano: luz de trás, sombra curta e macia para a frente
        Ambiente.TRABALHO -> PerfilLuz(
            tinta = Color(0xFFDDE8FF), rim = Color(0xFF8FE6FF), rimForca = 0.55f, dir = norm(-0.22f, 0.97f), lado = 0.3f,
            sombra = 0.42f, longa = 0.95f, corSombra = Color(0xFF0A1030), rebote = Color(0xFF4FC8F0).copy(alpha = 0.22f),
            tremor = 0.25f, solar = 0.2f,
        )
        // sol baixo atrás e à esquerda do dragão: sombra longa e quente para a frente, rim dourado forte
        Ambiente.LAZER -> PerfilLuz(
            tinta = Color(0xFFFFE6D2), rim = Color(0xFFFFB46A), rimForca = 0.75f, dir = norm(0.38f, 0.92f), lado = -0.5f,
            sombra = 0.52f, longa = 1.9f, corSombra = Color(0xFF3A1038), rebote = Color(0xFFFF9A50).copy(alpha = 0.18f),
            tremor = 0.08f, solar = 1f,
        )
        // braseiro à direita: luz lateral quente, sombra comprida para a esquerda; cristais ciano como contraluz fraca
        Ambiente.CASA -> PerfilLuz(
            tinta = Color(0xFFFFE4D2), rim = Color(0xFFFFA050), rimForca = 0.70f, dir = norm(-0.93f, 0.36f), lado = 1f,
            sombra = 0.48f, longa = 1.6f, corSombra = Color(0xFF08202A), rebote = Color(0xFFFF8A30).copy(alpha = 0.20f),
            tremor = 0.7f, solar = 0f,
        )
        // lareira atrás: sombra para a frente, luz âmbar que treme muito
        Ambiente.COMER -> PerfilLuz(
            tinta = Color(0xFFFFDDBE), rim = Color(0xFFFFA860), rimForca = 0.80f, dir = norm(0.14f, 0.99f), lado = -0.2f,
            sombra = 0.50f, longa = 1.45f, corSombra = Color(0xFF200C06), rebote = Color(0xFFFF8A30).copy(alpha = 0.24f),
            tremor = 1f, solar = 0f,
        )
    }

    /** Escurecimento/esfriamento do dragão por período (um pouco menos que o cenário, para o sprite não sumir). */
    internal fun periodoTinta(p: PeriodoDia): Color = when (p) {
        PeriodoDia.MANHA -> Color(0xFFFFF6E8)
        PeriodoDia.TARDE -> Color(0xFFFFE6C8)
        PeriodoDia.NOITE -> Color(0xFF8C9CE0)
    }

    /** Quanto sobra da sombra solar por período (a lua é fraca). */
    internal fun solarPeriodo(p: PeriodoDia): Float = when (p) {
        PeriodoDia.MANHA -> 0.9f
        PeriodoDia.TARDE -> 1f
        PeriodoDia.NOITE -> 0.45f
    }
}

private fun mixBranco(c: Color, k: Float): Color = Color(1f + (c.red - 1f) * k, 1f + (c.green - 1f) * k, 1f + (c.blue - 1f) * k, 1f)

private fun mul(a: Color, b: Color): Color = Color(a.red * b.red, a.green * b.green, a.blue * b.blue, 1f)

/**
 * Luz do ambiente no instante [t] (s). [ciclo] como em [drawCenario]. [reduzido]: movimento reduzido (sem tremor).
 * Pura e barata: pode ser chamada a cada quadro.
 */
fun luzCena(
    ambiente: Ambiente, periodo: PeriodoDia, t: Float, ciclo: Float = CENARIO_CICLO_S, reduzido: Boolean = false,
    /** Onde o dragão está no mundo: com isto a luz varia com as fontes do ambiente (janela, sol, braseiro, lareira, tochas). */
    pos: PosicaoNoMundo? = null,
    /** Tema da skin ("<especie>_<skin>"): as fontes de luz vêm do cenário dele. Desconhecido = piloto. */
    tema: String = TEMA_PADRAO,
): LuzCena {
    val base = luzCenaBase(ambiente, periodo, t, ciclo, reduzido)
    return if (pos == null) base else luzCenaNoMundo(base, ambiente, periodo, t, ciclo, reduzido, pos, tema)
}

/** Posição do dragão para a luz: [x] dos pés no mundo, [altitude] (px de mundo, 0 = no chão) e [camX] (câmera, para as fontes das camadas lentas). */
data class PosicaoNoMundo(val x: Float, val altitude: Float = 0f, val camX: Float = 0f)

/** Como [luzCena] sem posição: perfil fixo do ambiente (usado quando não há câmera/mundo e como base do cálculo por posição). */
fun luzCenaBase(ambiente: Ambiente, periodo: PeriodoDia, t: Float, ciclo: Float = CENARIO_CICLO_S, reduzido: Boolean = false): LuzCena {
    val pf = LuzCenaCatalogo.perfil(ambiente)
    val ctx = VCtx(if (reduzido) ciclo * 0.37f else t, ciclo, CenarioCatalogo.tinta(periodo).luzK, reduzido)
    val tr = if (reduzido) 0.5f else ctx.org(11f + ambiente.ordinal * 3f, 2.6f)
    // tinta: cor do ambiente x período; o fogo "empurra" um pouco para o quente quando a chama sobe
    val quente = (tr - 0.5f) * 0.10f * pf.tremor
    // o ambiente tinge só um pouco (o ciano do dragão não pode virar verde); o período (noite) pesa mais
    val base = mul(mixBranco(pf.tinta, 0.5f), mixBranco(LuzCenaCatalogo.periodoTinta(periodo), if (periodo == PeriodoDia.NOITE) 0.85f else 0.5f))
    val tinta = Color(
        (base.red + quente).coerceIn(0f, 1f), base.green, (base.blue - quente * 0.8f).coerceIn(0f, 1f), 1f,
    )
    val noite = periodo == PeriodoDia.NOITE
    val solar = 1f - pf.solar * (1f - LuzCenaCatalogo.solarPeriodo(periodo))
    // rim: base + tremor da fonte; à noite as luzes artificiais (fogo/cristal) ficam mais fortes que o sol
    val luzK = CenarioCatalogo.tinta(periodo).luzK
    val fonte = if (pf.solar > 0.5f) solar else min(1.25f, 0.8f + 0.3f * luzK)
    val rimA = (pf.rimForca * fonte * (1f + (tr - 0.5f) * 0.7f * pf.tremor + (tr - 0.5f) * 0.2f)).coerceIn(0f, 0.95f)
    val sombra = (pf.sombra * (if (pf.solar > 0.5f) solar else if (noite) 0.75f else 0.9f) * (1f + (tr - 0.5f) * 0.35f * pf.tremor)).coerceIn(0f, 0.9f)
    // a direção também balança um pouco com a chama (sombra que "respira")
    val wob = (tr - 0.5f) * 0.12f * pf.tremor
    val d0 = Offset(pf.dir.x + wob, pf.dir.y)
    val dn = max(1e-4f, sqrt(d0.x * d0.x + d0.y * d0.y))
    return LuzCena(
        tintaMultiplicativa = tinta,
        corRim = pf.rim.copy(alpha = rimA),
        direcaoLuz = Offset(d0.x / dn, d0.y / dn),
        lado = pf.lado,
        intensidadeSombra = sombra,
        alongamento = pf.longa * (if (pf.solar > 0.5f) (0.75f + 0.25f * solar) else 1f) * (1f + (tr - 0.5f) * 0.2f * pf.tremor),
        corSombra = pf.corSombra,
        corRebote = pf.rebote.copy(alpha = (pf.rebote.alpha * (0.75f + 0.5f * tr * pf.tremor + 0.25f * (1f - pf.tremor))).coerceIn(0f, 0.6f)),
    )
}

private val SOMBRA_CORPO = GradienteUnitario(floatArrayOf(0f, 0.55f, 0.85f, 1f), floatArrayOf(1f, 0.62f, 0.18f, 0f))
private val SOMBRA_CONTATO = CacheBrush()

/** Achatamento do chão (altura/largura da elipse em perspectiva), o mesmo da aura. */
private const val CHAO_ACHATADO = 0.32f

/**
 * Sombra projetada no piso, na direção da luz principal: elipse alongada em [LuzCena.direcaoLuz] (no plano do chão,
 * depois achatada pela perspectiva), com contato forte junto às patas e caindo suave até a ponta.
 * [feet] = ponto do chão sob o dragão (px de tela); [larguraCorpo] = largura do corpo em px (≈ 0,95 x altura do corpo
 * para o dragão negro). Desenhe ANTES do sprite. Não usa nada além de Compose comum.
 */
fun DrawScope.drawSombraProjetada(feet: Offset, larguraCorpo: Float, luz: LuzCena) {
    if (luz.intensidadeSombra < 0.01f || larguraCorpo < 4f) return
    val d = luz.direcaoLuz
    val comp = larguraCorpo * 0.5f * (0.9f + luz.alongamento)         // semi-eixo ao longo da luz (px de chão)
    val larg = larguraCorpo * 0.5f * 0.82f                           // semi-eixo perpendicular
    val ang = Math.toDegrees(atan2(d.y.toDouble(), d.x.toDouble())).toFloat()
    val off = comp * 0.42f // o centro da sombra se afasta dos pés (o contato fica nas patas)
    val c = luz.corSombra
    withTransform({
        translate(feet.x, feet.y)
        scale(1f, CHAO_ACHATADO, Offset.Zero)
        rotate(ang, Offset.Zero)
    }) {
        // corpo da sombra: elipse com gradiente radial esticado (centro escuro, borda macia)
        withTransform({ translate(off, 0f); scale(comp, larg, Offset.Zero) }) {
            // gradiente unitário em cache (a intensidade vai no alfa do drawCircle: mesmo resultado, sem Brush novo por quadro)
            drawCircle(SOMBRA_CORPO.brush(c), 1f, Offset.Zero, alpha = luz.intensidadeSombra)
        }
        // contato: núcleo mais escuro e curto junto às patas
        withTransform({ scale(larguraCorpo * 0.42f, larguraCorpo * 0.30f, Offset.Zero) }) {
            val meio = Color.Black.copy(alpha = min(0.85f, luz.intensidadeSombra * 1.35f))
            val borda = Color.Black.copy(alpha = luz.intensidadeSombra * 0.35f)
            val br = SOMBRA_CONTATO.obter(meio.value.toLong(), borda.value.toLong()) {
                Brush.radialGradient(0f to meio, 0.7f to borda, 1f to Color.Black.copy(alpha = 0f), center = Offset.Zero, radius = 1f)
            }
            drawCircle(br, 1f, Offset.Zero, blendMode = BlendMode.SrcOver)
        }
    }
}


private fun lerpC(a: Color, b: Color, k: Float): Color = Color(
    a.red + (b.red - a.red) * k, a.green + (b.green - a.green) * k, a.blue + (b.blue - a.blue) * k, a.alpha + (b.alpha - a.alpha) * k,
)

private fun suave(x: Float): Float { val k = x.coerceIn(0f, 1f); return k * k * (3f - 2f * k) }

/**
 * Luz dependente da posição: soma a influência de cada [FonteLuz] do ambiente (queda suave até o raio dela, mais forte
 * perto) e deriva daí: a tinta e o rim (cor média das fontes, rim mais forte e do LADO da fonte mais próxima), a direção da
 * sombra (da fonte para o dragão no plano do chão; a profundidade da fonte puxa a sombra para o observador) e o
 * comprimento (fonte rasante = sombra longa; fonte atrás = curta). Longe de qualquer fonte volta ao perfil do ambiente.
 * Voar afasta o dragão das fontes do chão (e o sol, mais alto, perde menos).
 */
private class DefMemo(val tema: String, val ambiente: Ambiente, val def: CenarioDef)
@Volatile private var defMemo: DefMemo? = null

/** [CenarioCatalogo.def] com memória do último (tema, ambiente): roda a cada quadro e a busca monta uma String de chave. */
private fun defDoTema(tema: String, ambiente: Ambiente): CenarioDef {
    val m = defMemo
    if (m != null && m.ambiente == ambiente && m.tema == tema) return m.def
    return CenarioCatalogo.def(tema, ambiente).also { defMemo = DefMemo(tema, ambiente, it) }
}

private fun luzCenaNoMundo(base: LuzCena, ambiente: Ambiente, periodo: PeriodoDia, t: Float, ciclo: Float, reduzido: Boolean, pos: PosicaoNoMundo, tema: String): LuzCena {
    val def = defDoTema(tema, ambiente)
    val ctx = VCtx(if (reduzido) ciclo * 0.37f else t, ciclo, CenarioCatalogo.tinta(periodo).luzK, reduzido)
    val noite = periodo == PeriodoDia.NOITE
    val solarK = LuzCenaCatalogo.solarPeriodo(periodo)
    var wSum = 0f
    var r = 0f; var g = 0f; var b = 0f
    var dxSum = 0f; var dzSum = 0f; var ladoSum = 0f; var rasanteSum = 0f
    val fontes = def.fontes
    for (i in fontes.indices) {
        val f = fontes[i]
        val fx = f.xMundo(pos.camX)
        val dx = pos.x - fx
        // distância 3D aproximada: horizontal, profundidade (fonte na parede) e a altura do dragão
        val alt = pos.altitude * (if (f.solar) 0.25f else 0.7f)
        val d = sqrt(dx * dx + f.prof * f.prof * 0.35f + alt * alt)
        val queda = suave(1f - d / f.raio)
        if (queda <= 0f) continue
        val tr = if (reduzido) 0.5f else ctx.org(5f + i * 1.7f, 2.2f)
        var w = f.forca * queda * queda * (1f + (tr - 0.5f) * 0.7f * f.tremor)
        w *= if (f.solar) solarK else if (noite) 1.15f else 1f
        if (w <= 1e-3f) continue
        wSum += w
        r += f.cor.red * w; g += f.cor.green * w; b += f.cor.blue * w
        val dh = sqrt(dx * dx + f.prof * f.prof).coerceAtLeast(1f)
        dxSum += dx / dh * w; dzSum += f.prof / dh * w
        ladoSum += -(dx / 110f).coerceIn(-1f, 1f) * w
        rasanteSum += (abs(dx) / dh) * w
    }
    if (wSum < 1e-3f) return base
    val k = (wSum * 1.4f).coerceIn(0f, 1f)          // quanto manda a posição (resto = perfil do ambiente)
    val forca = wSum.coerceIn(0f, 1.2f)
    val cor = Color(r / wSum, g / wSum, b / wSum, 1f)
    // tinta: puxa um pouco para a cor das fontes (o ciano do dragão não pode sumir)
    val bt = base.tintaMultiplicativa
    val tingida = Color(
        (bt.red * (0.9f + 0.12f * cor.red)).coerceIn(0f, 1f), (bt.green * (0.9f + 0.12f * cor.green)).coerceIn(0f, 1f),
        (bt.blue * (0.9f + 0.12f * cor.blue)).coerceIn(0f, 1f), 1f,
    )
    val tinta = lerpC(bt, tingida, k)
    val rimCor = lerpC(base.corRim.copy(alpha = 1f), cor, 0.75f * k)
    val rimA = (base.corRim.alpha * (0.45f + 0.9f * forca)).coerceIn(0.1f, 0.95f)
    val dir0 = Offset(dxSum / wSum, dzSum / wSum)
    val dir = Offset(base.direcaoLuz.x + (dir0.x - base.direcaoLuz.x) * k, base.direcaoLuz.y + (dir0.y - base.direcaoLuz.y) * k)
    val dn = sqrt(dir.x * dir.x + dir.y * dir.y).coerceAtLeast(1e-4f)
    val lado = (base.lado + (ladoSum / wSum - base.lado) * k).coerceIn(-1f, 1f)
    val comp = base.alongamento * (0.55f + 1.0f * (rasanteSum / wSum)) * k + base.alongamento * (1f - k)
    val sombra = (base.intensidadeSombra * (0.55f + 0.75f * forca)).coerceIn(0f, 0.9f)
    return LuzCena(
        tintaMultiplicativa = tinta,
        corRim = rimCor.copy(alpha = rimA),
        direcaoLuz = Offset(dir.x / dn, (dir.y / dn).coerceAtLeast(0.2f)).let { o -> val n = sqrt(o.x * o.x + o.y * o.y); Offset(o.x / n, o.y / n) },
        lado = lado,
        intensidadeSombra = sombra,
        alongamento = comp.coerceIn(0.5f, 3f),
        corSombra = base.corSombra,
        corRebote = lerpC(base.corRebote, cor.copy(alpha = base.corRebote.alpha), 0.5f * k),
    )
}
