package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import java.util.concurrent.ConcurrentHashMap
import kotlin.math.roundToInt

/*
 * Renderizador 2D do mascote em Compose Canvas (SÓ Compose: sem android.*, para compilar também no harness Compose
 * Desktop que valida o desenho em PNG). O que é Android (AssetManager, BitmapFactory) fica atrás de [SpriteFiles].
 *
 * Ordem de desenho (contrato com as auras): chão -> sombra de contato -> aura traseira -> sprite -> rim tingido
 * (BlendMode.Plus) -> aura frontal.
 */

/** Acesso aos arquivos de uma skin. A implementação Android lê assets/ e decodifica com BitmapFactory. */
interface SpriteFiles {
    /** Texto do arquivo, ou null se não existe. */
    fun readText(path: String): String?

    /**
     * Decodifica a tira horizontal [path] (quadros [cel] x [cel] px, [frames] quadros) SEM filtrar nem reescalar, em
     * fatias de no máximo [SpriteLayout.MAX_TEXTURE_PX] px de largura. [mask] = só o alfa importa (máscara do rim).
     * Null se não existe ou falhou. Pode ser pesado: chame fora da thread principal.
     */
    fun loadStrip(path: String, cel: Int, frames: Int, mask: Boolean): SpriteStrip?
}

/** Uma tira de quadros já decodificada, dividida em fatias de textura. */
class SpriteStrip(val chunks: List<ImageBitmap>, val cel: Int, val frames: Int, val perChunk: Int) {
    /** Fatia e deslocamento (px) do quadro [frame] (limitado ao intervalo válido) dentro da tira. */
    fun locate(frame: Int): Pair<ImageBitmap, IntOffset> {
        val f = frame.coerceIn(0, frames - 1)
        val (ci, col) = SpriteLayout.chunkOf(f, perChunk)
        return chunks[ci.coerceIn(0, chunks.size - 1)] to IntOffset(col * cel, 0)
    }
}

/**
 * Os sprites de UMA skin: metadados + tiras carregadas sob demanda ([load], fora da thread principal). Seguro entre
 * threads: o desenho (principal) só consulta o que já terminou de carregar.
 *
 * Memória: fica carregado o idle (sempre), o clipe em uso ([use]) e no máximo [MAX_OTHER_CLIPS] outros, os usados mais
 * recentemente; ao carregar um clipe novo, o mais antigo além disso é solto (só a referência: o GC recolhe os bitmaps).
 */
class SpriteSheet private constructor(val dir: String, val meta: SpriteMeta, private val files: SpriteFiles) {
    private val strips = ConcurrentHashMap<String, SpriteStrip>()
    private val rims = ConcurrentHashMap<String, SpriteStrip>()
    private val attempted = ConcurrentHashMap.newKeySet<String>()

    /** Ordem de uso (do menos para o mais recente) dos clipes carregados; protegida por [lock]. */
    private val usage = LinkedHashSet<String>()
    private val lock = Any()

    @Volatile
    private var current: String = MascotClipNames.IDLE

    @Volatile
    private var idleBox: SpriteBox? = null

    fun strip(clip: String): SpriteStrip? = strips[clip]
    fun rim(clip: String): SpriteStrip? = rims[clip]
    fun isLoaded(clip: String): Boolean = strips.containsKey(clip)

    /** Já tentou carregar (com ou sem sucesso)? Evita pedir de novo um clipe que falhou. */
    fun wasRequested(clip: String): Boolean = clip in attempted

    /** Clipes hoje em memória (diagnóstico e testes). */
    fun loadedClips(): Set<String> = strips.keys.toSet()

    /**
     * Região útil do personagem para o layout: a "caixa" do sprite.json; senão a medida no idle (com folga lateral e a
     * elevação máxima dos pulos); senão a de reserva ([SpriteMeta.fallbackBox]) até o idle carregar.
     */
    val box: SpriteBox get() = meta.caixa ?: idleBox ?: meta.fallbackBox()

    /** Marca [clip] como o clipe em uso/mais recente: ele e o idle não são soltos pelo LRU. Barato; chame por quadro. */
    fun use(clip: String) {
        current = clip
        synchronized(lock) {
            if (clip in usage && usage.last() != clip) {
                usage.remove(clip)
                usage.add(clip)
            }
            evict(keep = clip)
        }
    }

    /** Carrega a tira e o rim do clipe (bloqueante). Devolve true se o sprite do clipe ficou disponível. */
    fun load(clip: String): Boolean {
        val c = meta.clip(clip) ?: return false
        if (!attempted.add(clip)) return isLoaded(clip)
        val s = files.loadStrip(MascotPaths.strip(dir, clip), meta.cel, c.frames, mask = false) ?: return false
        val rim = files.loadStrip(MascotPaths.rim(dir, clip), meta.cel, c.frames, mask = true)
        if (clip == MascotClipNames.IDLE && meta.caixa == null && idleBox == null) idleBox = measureIdleBox(s)
        if (rim != null) rims[clip] = rim
        strips[clip] = s
        synchronized(lock) {
            usage.remove(clip)
            usage.add(clip)
            evict(keep = clip)
        }
        return true
    }

    /** Solta os clipes mais antigos além do limite (idle, o em uso e o recém-carregado nunca saem). Sob [lock]. */
    private fun evict(keep: String) {
        val cur = current
        val oldestFirst = usage.iterator()
        var others = usage.count { n -> n != MascotClipNames.IDLE && n != cur && n != keep }
        while (others > MAX_OTHER_CLIPS && oldestFirst.hasNext()) {
            val name = oldestFirst.next()
            if (name == MascotClipNames.IDLE || name == cur || name == keep) continue
            oldestFirst.remove()
            strips.remove(name)
            rims.remove(name)
            attempted.remove(name) // pode ser pedido de novo
            others--
        }
    }

    /** União da área opaca de todos os quadros do idle, com folga (os outros clipes passam um pouco disso). */
    private fun measureIdleBox(strip: SpriteStrip): SpriteBox? = try {
        val cel = meta.cel
        var x0 = cel; var y0 = cel; var x1 = 0; var y1 = 0
        val buf = IntArray(cel * cel)
        for (f in 0 until strip.frames) {
            val (img, src) = strip.locate(f)
            img.readPixels(buf, src.x, src.y, cel, cel)
            for (y in 0 until cel) {
                val row = y * cel
                for (x in 0 until cel) {
                    if ((buf[row + x] ushr 24) > OPAQUE_ALPHA) {
                        if (x < x0) x0 = x
                        if (x >= x1) x1 = x + 1
                        if (y < y0) y0 = y
                        if (y >= y1) y1 = y + 1
                    }
                }
            }
        }
        if (x1 <= x0 || y1 <= y0) null else padIdleBox(SpriteBox(x0, y0, x1, y1), meta)
    } catch (e: Throwable) {
        null
    }

    companion object {
        /** Quantos clipes além do idle e do em uso ficam em memória. */
        const val MAX_OTHER_CLIPS = 3
        private const val OPAQUE_ALPHA = 8

        /**
         * Folga do idle para os outros clipes (estimativa de reserva: o certo é o sprite.json trazer a "caixa"):
         * lados + 12% da altura do corpo; topo + elevação máxima dos pulos + 15% da altura (braços/asas erguidos).
         */
        internal fun padIdleBox(idle: SpriteBox, meta: SpriteMeta): SpriteBox {
            val side = (meta.alturaPx * 0.12f).toInt().coerceAtLeast(2)
            val top = meta.maxLift.toInt() + (meta.alturaPx * 0.15f).toInt()
            return SpriteBox(
                (idle.x0 - side).coerceAtLeast(0),
                (idle.y0 - top).coerceAtLeast(0),
                (idle.x1 + side).coerceAtMost(meta.cel),
                idle.y1.coerceAtMost(meta.cel),
            )
        }

        /** Abre a skin da pasta [dir]: lê o sprite.json. Null se a pasta não existe ou o JSON é inválido. */
        fun open(dir: String, files: SpriteFiles): SpriteSheet? {
            val text = files.readText(MascotPaths.spriteJson(dir)) ?: return null
            val meta = SpriteMeta.parse(text) ?: return null
            return SpriteSheet(dir, meta, files)
        }
    }
}

/** Cor padrão do rim quando não há aura (dourado suave). */
val DefaultRimColor = Color(0xFFFFD98A)

/** Cache de objetos do desenho (evita alocar a cada quadro). Um por mascote. */
class SpritePainterCache {
    private var rimRgb = 0
    private var rimFilter: ColorFilter? = null
    private var glowFilter: ColorFilter? = null

    /** Camadas da aura em bitmap (veja [AuraRaster]). */
    val aura = AuraRaster()

    /**
     * Filtro que tinge a máscara do rim com [c] OPACO. O alfa da cor vai no `alpha` do drawImage: o alfa do rim oscila a
     * cada passo da aura e um ColorFilter novo por quadro seria alocação à toa; este só muda quando o RGB muda.
     */
    fun rimFilter(c: Color): ColorFilter {
        val rgb = c.toArgb() or OPAQUE
        if (rimFilter == null || rgb != rimRgb) {
            rimRgb = rgb
            rimFilter = ColorFilter.tint(Color(rgb), BlendMode.SrcIn)
        }
        return rimFilter!!
    }

    fun glowFilter(): ColorFilter = glowFilter ?: ColorFilter.tint(Color.White, BlendMode.SrcIn).also { glowFilter = it }

    private companion object {
        const val OPAQUE = 0xFF shl 24
    }
}

/**
 * Desenha UM quadro do mascote com tudo em volta, na ordem do contrato. [clip]/[frame] dizem qual quadro; se a tira do
 * clipe ainda não carregou, desenha [fallbackClip] (o último que estava na tela) no lugar. O sprite sai SEMPRE com
 * [FilterQuality.None] (nitidez de pixel art) e escala inteira; a pose só escala (squash & stretch / espelho) em torno dos
 * pés e sobe/desce: nenhuma rotação.
 *
 * @param liftArtPx elevação dos pés no quadro (px de arte, do sprite.json) para a sombra.
 * @return a geometria usada (feet, escala...) para quem precisa (aura, testes, folha de prévia).
 */
fun DrawScope.drawMascot(
    sheet: SpriteSheet,
    cache: SpritePainterCache,
    clip: String,
    frame: Int,
    pose: MascotPose,
    liftArtPx: Float,
    fx: AuraFx?,
    fallbackClip: String = MascotClipNames.IDLE,
    showShadow: Boolean = true,
    /** Aura em bitmap (padrão); false desenha as 3 camadas direto, quadradinho a quadradinho (referência/medição). */
    cachedAura: Boolean = true,
): SpriteGeometry {
    val meta = sheet.meta
    val g = SpriteLayout.fit(size.width, size.height, meta.cel, meta.peY, meta.alturaPx, sheet.box)
    val feet = Offset(g.feetX, g.feetY)
    val tf = SpriteLayout.transform(g, pose.scaleX, pose.scaleY, pose.flipX, pose.offsetY)
    val a = pose.alpha.coerceIn(0f, 1f)

    // camadas da aura: em bitmap (1 drawImage cada) ou, sem cache, direto (1.000+ drawRect por quadro)
    val auraPp = if (fx != null) auraPixel(fx.compact, g.scale, g.bodyPx) else 1f
    val raster = if (fx != null && cachedAura && !fx.aura.isNone) cache.aura else null
    raster?.prepare(fx!!, feet, g.bodyPx, auraPp, size.width, size.height)

    // 1) chão da aura, 2) sombra de contato
    if (fx != null) {
        if (raster != null) raster.drawGround(this, fx, feet) else drawAuraGround(fx, feet, g.bodyPx, auraPp)
    }
    if (showShadow && a > 0f) drawContactShadow(g, liftArtPx, pose.scaleX, a)
    // 3) aura traseira
    if (fx != null) {
        if (raster != null) raster.drawBack(this, fx, feet) else drawAuraBack(fx, feet, g.bodyPx, auraPp)
    }

    // 4) sprite  5) rim tingido (Plus)
    var useClip = clip
    var strip = sheet.strip(useClip)
    if (strip == null) {
        useClip = fallbackClip
        strip = sheet.strip(useClip)
    }
    if (strip != null && a > 0f) {
        val f = if (useClip == clip) frame else 0
        val (img, src) = strip.locate(f)
        val dstOffset = IntOffset(g.left.roundToInt(), g.top.roundToInt())
        val dstSize = IntSize(g.size.roundToInt(), g.size.roundToInt())
        val srcSize = IntSize(meta.cel, meta.cel)
        withTransform({
            translate(0f, tf.dy)
            scale(tf.sx, tf.sy, feet)
        }) {
            drawImage(img, src, srcSize, dstOffset, dstSize, alpha = a, filterQuality = FilterQuality.None)
            val rimTint = fx?.rimColor?.takeIf { it.alpha > 0f } ?: DefaultRimColor
            sheet.rim(useClip)?.let { r ->
                val (rimImg, rimSrc) = r.locate(f)
                drawImage(
                    rimImg, rimSrc, srcSize, dstOffset, dstSize,
                    // cor opaca no filtro (em cache) e o alfa da cor no drawImage
                    alpha = (rimTint.alpha * a).coerceIn(0f, 1f), colorFilter = cache.rimFilter(rimTint), blendMode = BlendMode.Plus,
                    filterQuality = FilterQuality.None,
                )
            }
            if (pose.glow > 0.01f) {
                drawImage(
                    img, src, srcSize, dstOffset, dstSize,
                    alpha = (pose.glow * a).coerceIn(0f, 1f), colorFilter = cache.glowFilter(), blendMode = BlendMode.Plus,
                    filterQuality = FilterQuality.None,
                )
            }
        }
    }

    // 6) aura frontal
    if (fx != null) {
        if (raster != null) raster.drawFront(this, fx, feet) else drawAuraFront(fx, feet, g.bodyPx, auraPp)
    }
    return g
}

/**
 * Sombra de contato: elipse achatada no chão (linha peY), em dois degraus de alfa com borda dura (combina com pixel
 * art), que encolhe e clareia com a elevação.
 */
fun DrawScope.drawContactShadow(g: SpriteGeometry, liftArtPx: Float, widthScale: Float, alpha: Float) {
    val sh = ShadowSpec.of(g, liftArtPx, widthScale.coerceIn(0.5f, 1.6f))
    if (sh.radiusX < 1f || alpha <= 0f) return
    val cx = g.feetX.roundToInt().toFloat()
    val cy = g.feetY.roundToInt().toFloat()
    val outerA = sh.alpha * 0.55f * alpha
    val innerA = sh.alpha * 0.55f * alpha
    drawOval(Color.Black.copy(alpha = outerA), Offset(cx - sh.radiusX, cy - sh.radiusY), Size(sh.radiusX * 2f, sh.radiusY * 2f))
    val ix = sh.radiusX * 0.62f
    val iy = sh.radiusY * 0.62f
    drawOval(Color.Black.copy(alpha = innerA), Offset(cx - ix, cy - iy), Size(ix * 2f, iy * 2f))
}
