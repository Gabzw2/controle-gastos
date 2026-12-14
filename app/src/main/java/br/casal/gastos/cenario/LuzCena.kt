package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.withTransform
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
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
 *   rim (negro_rim.png) com BlendMode.Plus tingido por luz.corRim // alfa = força; já pulsa com a luz do ambiente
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
fun luzCena(ambiente: Ambiente, periodo: PeriodoDia, t: Float, ciclo: Float = CENARIO_CICLO_S, reduzido: Boolean = false): LuzCena {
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
            val br = Brush.radialGradient(
                0f to c.copy(alpha = luz.intensidadeSombra),
                0.55f to c.copy(alpha = luz.intensidadeSombra * 0.62f),
                0.85f to c.copy(alpha = luz.intensidadeSombra * 0.18f),
                1f to c.copy(alpha = 0f),
                center = Offset.Zero, radius = 1f,
            )
            drawCircle(br, 1f, Offset.Zero)
        }
        // contato: núcleo mais escuro e curto junto às patas
        withTransform({ scale(larguraCorpo * 0.42f, larguraCorpo * 0.30f, Offset.Zero) }) {
            val br = Brush.radialGradient(
                0f to Color.Black.copy(alpha = min(0.85f, luz.intensidadeSombra * 1.35f)),
                0.7f to Color.Black.copy(alpha = luz.intensidadeSombra * 0.35f),
                1f to Color.Black.copy(alpha = 0f),
                center = Offset.Zero, radius = 1f,
            )
            drawCircle(br, 1f, Offset.Zero, blendMode = BlendMode.SrcOver)
        }
    }
}
