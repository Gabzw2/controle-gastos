package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageShader
import androidx.compose.ui.graphics.Shader
import androidx.compose.ui.graphics.Paint
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.TileMode
import androidx.compose.ui.graphics.VertexMode
import androidx.compose.ui.graphics.Vertices
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.drawIntoCanvas
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import br.casal.gastos.cenario.LuzCena
import br.casal.gastos.cenario.drawSombraProjetada
import kotlin.math.max
import kotlin.math.roundToInt

/*
 * Desenho do "2.5D Sprite Puppet" em Compose Canvas (SÓ Compose, sem android.*, para rodar também no harness JVM).
 *
 * A ilustração vai inteira por UMA malha (drawVertices + ImageShader, filtro bilinear: é arte ilustrada, não pixel art)
 * deformada por [PuppetRig]. Os olhos (<skin>_olhos.webp) e o rim (<skin>_rim.webp) usam a MESMA malha, então grudam na
 * deformação. Ordem (contrato com a aura):
 *   chão da aura -> sombra -> aura traseira -> efeitos de trás -> corpo -> pálpebra/olhos -> rim (Plus) -> clarão
 *   -> aura frontal -> efeitos da frente.
 * Nunca há rotação do personagem; virar = espelho (flip).
 */

/**
 * Desenho da malha direto no canvas nativo do Android, com arrays reaproveitados (sem criar Vertices/listas por quadro).
 * Fica fora deste arquivo (ver PuppetMeshNativo.kt) porque usa android.*; o harness JVM não instala e cai no Compose.
 * Mesmo resultado do `Canvas.drawVertices` do Compose no Android (que converte as listas nesses mesmos arrays e ignora o blendMode).
 */
interface MeshNativo {
    /** Devolve false se não deu para desenhar (canvas não nativo): quem chama cai no caminho Compose. */
    fun desenhar(canvas: androidx.compose.ui.graphics.Canvas, pos: FloatArray, tex: FloatArray, cores: IntArray, idx: ShortArray, paint: Paint): Boolean
}

/** Instalado pelo MascotView no Android; null no harness JVM. */
@Volatile
var puppetMeshNativo: MeshNativo? = null

/** Gradiente unitário da sombra de contato (raio 1 em 0,0; o alfa vem do drawCircle): evita criar Brush a cada quadro. */
private val SOMBRA_BRUSH: Brush = Brush.radialGradient(
    0f to Color.Black, 0.55f to Color.Black.copy(alpha = 0.7f), 1f to Color.Transparent, center = Offset.Zero, radius = 1f,
)

/** Objetos de desenho de UM puppet (paints, shaders, listas da malha). Reaproveitados a cada quadro. */
class PuppetPainter(val sprite: PuppetSprite) {
    val rig = PuppetRig(sprite.meta, sprite.rig)
    val fx = PuppetFxCtx(rig, puppetAccent(sprite.eyeColor))

    /** Cache da aura em bitmap e filtros do rim/clarão (os mesmos do player de pixel art). */
    val cache = SpritePainterCache()

    internal val pos = FloatArray(rig.vertexCount * 2)
    internal val eyePos = FloatArray(rig.eyeVertexCount * 2)

    private val bodyShader = ImageShader(sprite.body, TileMode.Clamp, TileMode.Clamp)
    private val rimShader = sprite.rim?.let { ImageShader(it, TileMode.Clamp, TileMode.Clamp) }
    private val eyesShader = sprite.eyes?.let { ImageShader(it, TileMode.Clamp, TileMode.Clamp) }

    internal val body = paint(bodyShader)
    internal val rimPaint = rimShader?.let { paint(it).apply { blendMode = BlendMode.Plus } }
    internal val eyesPaint = eyesShader?.let { paint(it) }
    internal val eyesGlowPaint = eyesShader?.let { paint(it).apply { blendMode = BlendMode.Plus } }
    internal val lidPaint = eyesShader?.let { paint(it).apply { colorFilter = ColorFilter.tint(sprite.lidColor.copy(alpha = 1f), BlendMode.SrcIn) } }

    internal val texList: List<Offset> = List(rig.vertexCount) { Offset(rig.tex[it * 2], rig.tex[it * 2 + 1]) }
    internal val idxList: List<Int> = rig.indices.toList()
    internal val whites: List<Color> = List(rig.vertexCount) { Color.White }
    internal val eyeTexList: List<Offset> = List(rig.eyeVertexCount) { Offset(rig.eyeTex[it * 2], rig.eyeTex[it * 2 + 1]) }
    internal val eyeIdxList: List<Int> = rig.eyeIndices.toList()
    internal val eyeWhites: List<Color> = List(rig.eyeVertexCount) { Color.White }

    // arrays da malha para o desenho nativo (alocados uma vez; as posições são reescritas a cada quadro em pos/eyePos)
    internal val coresBrancas = IntArray(rig.vertexCount) { -1 }
    internal val idxShort = ShortArray(rig.indices.size) { rig.indices[it].toShort() }
    internal val eyeCoresBrancas = IntArray(rig.eyeVertexCount) { -1 }
    internal val eyeIdxShort = ShortArray(rig.eyeIndices.size) { rig.eyeIndices[it].toShort() }

    // buffers do desenho dos olhos (reaproveitados)
    internal val tmp2 = FloatArray(2)
    internal val pathLinha = Path()
    internal val centroOlhos: Pair<Float, Float>? = rig.eyeCenter()

    /** Tinta multiplicativa da luz do cenário (null = sem cenário). Só o sprite e os olhos; a aura não. */
    internal var tintFilter: ColorFilter? = null
    private var tintColor: Color? = null

    internal fun setLuz(luz: LuzCena?) {
        val c = luz?.tintaMultiplicativa
        if (c != tintColor) {
            tintColor = c
            tintFilter = c?.let { ColorFilter.tint(it, BlendMode.Modulate) }
            lidFilter = ColorFilter.tint(if (c == null) lidBase else lidBase.mul(c), BlendMode.SrcIn)
        }
    }
    private val lidBase = sprite.lidColor.copy(alpha = 1f)
    /** Pálpebra na cor da pele, já multiplicada pela tinta da luz (combina com o corpo tingido). */
    internal var lidFilter: ColorFilter = ColorFilter.tint(lidBase, BlendMode.SrcIn)

    /** Falso se drawVertices falhou neste aparelho: cai no desenho sem deformação (drawImage). */
    internal var meshOk = true

    private fun paint(shader: Shader) = Paint().apply {
        this.shader = shader
        isAntiAlias = true
        filterQuality = FilterQuality.High
    }
}

/** Soma do que o app faz por cima do puppet (pop, toque, espelho, fade, clarão) vem do [MascotPose]; a pose do corpo, do [PuppetPose]. */
fun DrawScope.drawPuppet(
    painter: PuppetPainter,
    pose: PuppetPose,
    state: String,
    stateTime: Float,
    clock: Float,
    talk: Float,
    mascotPose: MascotPose,
    aura: AuraFx?,
    reducedMotion: Boolean = false,
    compact: Boolean = false,
    showShadow: Boolean = true,
    /** Aura em bitmap (padrão); false desenha as 3 camadas direto (referência/medição). */
    cachedAura: Boolean = true,
    /** Posição fixa dentro de um cenário (pés no chão dele); null = encaixa o personagem na área inteira. */
    placement: PuppetPlacement? = null,
    /** Luz do cenário (null = sem cenário): tinge só o sprite e os olhos, soma o rim do ambiente e projeta sombra no piso. */
    luz: LuzCena? = null,
): PuppetGeometry {
    val meta = painter.sprite.meta
    val g = PuppetLayout.fit(size.width, size.height, meta, placement)
    g.flip = if (pose.flipDriven) pose.flipDisp else if (mascotPose.flipX) -1f else 1f
    g.gsx = mascotPose.scaleX * pose.turn
    g.gsy = mascotPose.scaleY
    g.gdy = -mascotPose.offsetY * meta.tam * g.scale
    val a = mascotPose.alpha.coerceIn(0f, 1f)
    val feet = Offset(g.feetX, g.feetY)

    // 1) camadas da aura que ficam ANTES do personagem (chão e traseira), com sombra de contato entre elas
    val auraPp = if (aura != null) auraPixel(aura.compact, g.bodyPx / 110f, g.bodyPx) else 1f
    val raster = if (aura != null && cachedAura && !aura.aura.isNone) painter.cache.aura else null
    raster?.prepare(aura!!, feet, g.bodyPx, auraPp, size.width, size.height)
    if (aura != null) {
        if (raster != null) raster.drawGround(this, aura, feet) else drawAuraGround(aura, feet, g.bodyPx, auraPp)
    }
    if (showShadow && a > 0f) drawPuppetShadow(g, pose.lift, mascotPose.scaleX, a)
    if (luz != null && a > 0f) {
        // a sombra no piso encolhe e clareia com a altura (voo/pulo), como a de contato
        val k = 1f / (1f + max(0f, pose.lift) / max(1f, meta.altura.toFloat()) * 2.4f)
        drawSombraProjetada(feet, g.bodyPx * 0.85f * (0.65f + 0.35f * k), luz.comAlfa(a * k * k))
    }
    if (aura != null) {
        if (raster != null) raster.drawBack(this, aura, feet) else drawAuraBack(aura, feet, g.bodyPx, auraPp)
    }

    // efeitos de trás
    val fxc = painter.fx
    fxc.g = g; fxc.pose = pose; fxc.name = state; fxc.t = stateTime; fxc.clock = clock
    fxc.talk = if (talk >= 0f) talk else PuppetStates.syntheticTalk(stateTime)
    fxc.reducedMotion = reducedMotion; fxc.compact = compact
    if (a > 0.02f) with(PuppetFx) { back(fxc) }

    // 2) corpo, pálpebra/olhos, rim e clarão
    if (a > 0f) {
        painter.rig.buildPositions(pose, g, painter.pos)
        painter.setLuz(luz)
        drawPuppetBody(painter, g, a)
        drawPuppetEyes(painter, pose, g, a)
        val rimColor = aura?.rimColor?.takeIf { it.alpha > 0f } ?: DefaultRimColor
        drawPuppetRim(painter, rimColor, a)
        // soma ao rim da aura; 0,7 para os dois contornos juntos não estourarem em cenários claros
        if (luz != null && luz.corRim.alpha > 0f) drawPuppetRim(painter, luz.corRim, a * 0.7f)
        if (mascotPose.glow > 0.01f) drawPuppetGlow(painter, (mascotPose.glow * a).coerceIn(0f, 1f))
    }

    // 3) aura frontal e efeitos da frente
    if (aura != null) {
        if (raster != null) raster.drawFront(this, aura, feet) else drawAuraFront(aura, feet, g.bodyPx, auraPp)
    }
    if (a > 0.02f) with(PuppetFx) { front(fxc) }
    return g
}

/** Sombra de contato suave (elipse achatada com gradiente radial): encolhe e clareia com a elevação (px de arte). */
fun DrawScope.drawPuppetShadow(g: PuppetGeometry, liftArt: Float, widthScale: Float, alpha: Float) {
    val lift = max(0f, liftArt) / max(1f, g.meta.altura.toFloat())
    val k = 1f / (1f + lift * 2.4f)
    val rx = 0.30f * g.meta.caixa.width * g.scale * k * widthScale.coerceIn(0.5f, 1.6f)
    if (rx < 1f || alpha <= 0f) return
    val c = Offset(g.feetX, g.feetY)
    val a = 0.55f * k * k * alpha
    // gradiente unitário em escala (elipse achatada): o alfa `a` vai no próprio drawCircle, igual ao gradiente antigo
    withTransform({ translate(c.x, c.y); scale(rx, rx * 0.24f, pivot = Offset.Zero) }) {
        drawCircle(SOMBRA_BRUSH, radius = 1f, center = Offset.Zero, alpha = a)
    }
}

private fun Color.mul(o: Color) = Color(red * o.red, green * o.green, blue * o.blue, 1f)

private fun LuzCena.comAlfa(a: Float) = if (a >= 1f) this else copy(intensidadeSombra = intensidadeSombra * a)

/** Malha do corpo (olhos = false) ou dos olhos (true). Nativo: arrays reaproveitados; senão a API do Compose (harness JVM). */
private fun DrawScope.drawMesh(painter: PuppetPainter, olhos: Boolean, paint: Paint) {
    val positions = if (olhos) painter.eyePos else painter.pos
    val nativo = puppetMeshNativo
    if (nativo != null) {
        var ok = true
        drawIntoCanvas { c ->
            ok = if (olhos) nativo.desenhar(c, positions, painter.rig.eyeTex, painter.eyeCoresBrancas, painter.eyeIdxShort, paint)
            else nativo.desenhar(c, positions, painter.rig.tex, painter.coresBrancas, painter.idxShort, paint)
        }
        if (ok) return
    }
    val pl = ArrayList<Offset>(positions.size / 2)
    var i = 0
    while (i < positions.size) { pl.add(Offset(positions[i], positions[i + 1])); i += 2 }
    val v = if (olhos) Vertices(VertexMode.Triangles, pl, painter.eyeTexList, painter.eyeWhites, painter.eyeIdxList)
    else Vertices(VertexMode.Triangles, pl, painter.texList, painter.whites, painter.idxList)
    drawIntoCanvas { it.drawVertices(v, BlendMode.Modulate, paint) }
}

private fun DrawScope.drawPuppetBody(painter: PuppetPainter, g: PuppetGeometry, a: Float) {
    painter.body.alpha = a
    painter.body.colorFilter = painter.tintFilter
    if (painter.meshOk) {
        try {
            drawMesh(painter, false, painter.body)
            return
        } catch (e: Throwable) {
            painter.meshOk = false
        }
    }
    // reserva: sem deformação (escala + espelho em torno dos pés)
    val meta = painter.sprite.meta
    val size = (meta.tam * g.scale).roundToInt()
    withTransform({
        translate(0f, g.gdy)
        scale(g.flip * g.gsx, g.gsy, Offset(g.feetX, g.feetY))
    }) {
        drawImage(
            painter.sprite.body, IntOffset.Zero, IntSize(meta.tam, meta.tam),
            IntOffset((g.feetX - meta.centroX * g.scale).roundToInt(), (g.feetY - meta.peY * g.scale).roundToInt()), IntSize(size, size),
            alpha = a, filterQuality = FilterQuality.High,
        )
    }
}

/** Pálpebra (preenchimento da cor ao redor + recorte dos olhos encolhido em Y), arregalar e brilho pulsante dos olhos. */
private fun DrawScope.drawPuppetEyes(painter: PuppetPainter, pose: PuppetPose, g: PuppetGeometry, a: Float) {
    val rig = painter.rig
    val eyesPaint = painter.eyesPaint ?: return
    val lid = painter.lidPaint ?: return
    val glowPaint = painter.eyesGlowPaint ?: return
    if (!rig.hasEyes || !painter.meshOk) return
    val closed = pose.eyeClosed.coerceIn(0f, 1f)
    val wide = pose.eyeWide.coerceIn(0f, 1f)
    val grow = 0.16f * wide
    val vis = 1f - closed
    val o = painter.sprite.meta.olhos ?: return
    eyesPaint.colorFilter = painter.tintFilter
    lid.colorFilter = painter.lidFilter

    if (closed > 0.02f) {
        // 1) cobre o olho com a cor da pele (máscara dos olhos tingida)...
        rig.buildEyePositions(pose, g, 0f, 0f, painter.eyePos)
        lid.alpha = (closed * 6f).coerceAtMost(1f) * a
        drawMesh(painter, true, lid)
        // 2) ...e põe por cima o olho com altura reduzida (pálpebra descendo); fechado de vez vira uma linha
        if (closed < 0.97f) {
            rig.buildEyePositions(pose, g, closed, 0f, painter.eyePos)
            eyesPaint.alpha = a * (1f - ((closed - 0.8f) / 0.17f).coerceIn(0f, 1f))
            drawMesh(painter, true, eyesPaint)
        }
        val line = ((closed - 0.7f) / 0.25f).coerceIn(0f, 1f)
        if (line > 0f) {
            val ew = (o.x1 - o.x0).toFloat()
            val ey = o.y0 + (o.y1 - o.y0) * 0.62f
            val t = painter.tmp2
            val p = painter.pathLinha
            p.reset()
            for (i in 0..4) {
                val u = i / 4f
                val ax = o.x0 + ew * (0.06f + 0.88f * u)
                val ay = ey + (o.y1 - o.y0) * 0.16f * (4f * u * (1f - u))
                rig.mapPoint(ax, ay, pose, g, t)
                if (i == 0) p.moveTo(t[0], t[1]) else p.lineTo(t[0], t[1])
            }
            val dark = painter.sprite.lidColor
            val ink = Color(dark.red * 0.28f, dark.green * 0.28f, dark.blue * 0.30f)
            drawPath(p, ink.copy(alpha = a * line), style = Stroke((o.y1 - o.y0) * 0.15f * g.scale, cap = StrokeCap.Round, join = StrokeJoin.Round))
        }
    } else if (grow > 0.01f) {
        rig.buildEyePositions(pose, g, 0f, grow, painter.eyePos)
        eyesPaint.alpha = a
        drawMesh(painter, true, eyesPaint)
    }

    // brilho pulsante (Plus): o próprio recorte dos olhos somado + um halo suave da cor do olho
    val glow = pose.eyeGlow.coerceIn(0f, 1f) * vis
    if (glow > 0.02f) {
        rig.buildEyePositions(pose, g, closed, grow, painter.eyePos)
        glowPaint.alpha = (0.75f * glow * a).coerceIn(0f, 1f)
        drawMesh(painter, true, glowPaint)
        val ec = painter.centroOlhos
        if (ec != null) {
            val t = painter.tmp2
            rig.mapPoint(ec.first, ec.second, pose, g, t)
            val r = (0.055f + 0.05f * glow) * painter.sprite.meta.altura * g.scale
            val col = painter.fx.accent
            drawCircle(
                Brush.radialGradient(listOf(col.copy(alpha = 0.55f * glow * a), col.copy(alpha = 0.18f * glow * a), Color.Transparent), Offset(t[0], t[1]), r),
                radius = r, center = Offset(t[0], t[1]), blendMode = BlendMode.Plus,
            )
        }
    }
}

/**
 * Luz de contorno: desenha <skin>_rim.webp (a mesma malha, então acompanha a deformação) tingida com [color] e somada
 * (BlendMode.Plus). O alfa da cor é a intensidade. Chame depois do corpo ([drawPuppet] já faz isso com `fx.rimColor`).
 */
fun DrawScope.drawPuppetRim(painter: PuppetPainter, color: Color, alpha: Float = 1f) {
    val p = painter.rimPaint ?: return
    if (!painter.meshOk || color.alpha <= 0f) return
    p.colorFilter = painter.cache.rimFilter(color)
    p.alpha = (color.alpha * alpha).coerceIn(0f, 1f)
    drawMesh(painter, false, p)
}

private fun DrawScope.drawPuppetGlow(painter: PuppetPainter, alpha: Float) {
    if (!painter.meshOk) return
    val p = painter.body
    p.colorFilter = painter.cache.glowFilter()
    p.blendMode = BlendMode.Plus
    p.alpha = alpha
    drawMesh(painter, false, p)
    p.colorFilter = null
    p.blendMode = BlendMode.SrcOver
}

/** Elevação dos pés em px de TELA para a aura (pulo da pose + subida do [MascotPose]). */
fun puppetLiftPx(pose: PuppetPose, mascotPose: MascotPose, scale: Float, tam: Int): Float =
    max(0f, pose.lift * scale * mascotPose.scaleY + mascotPose.offsetY * tam * scale)
