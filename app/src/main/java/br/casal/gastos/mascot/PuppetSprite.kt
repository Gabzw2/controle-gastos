package br.casal.gastos.mascot

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import kotlin.math.max
import kotlin.math.min

/*
 * "2.5D Sprite Puppet": metadados e carga da ilustração única de uma skin (assets/mascotes/sprites/<esp>/<skin>.*).
 * Compose puro (sem android.*): a leitura de arquivos fica atrás de [PuppetFiles] (a de Android está em SpriteAssets.kt).
 *
 * Arquivos de uma skin:
 *  - <skin>.webp       (sem perda) 320x320 RGBA, olhando para a DIREITA em 3/4, pés na linha peY;
 *  - <skin>_rim.webp   máscara branca da luz de contorno (alfa = intensidade);
 *  - <skin>_olhos.webp só os pixels dos olhos (alfa 0 no resto);
 *  - <skin>.json       {"versao":3,"tam":320,"peY":300,"caixa":[..],"olhos":[..]|null,"cabecaY":y,"provisorio":bool}
 */

/** Metadados do <skin>.json. Tudo em px de arte (quadro [tam] x [tam]). */
class PuppetMeta(
    val tam: Int,
    val peY: Int,
    /** Região opaca da ilustração. */
    val caixa: SpriteBox,
    /** Caixa dos olhos (null = skin sem olhos recortados: sem piscar nem brilho). */
    val olhos: SpriteBox?,
    /** Linha abaixo da qual é corpo/tronco; acima é cabeça/topo (follow-through). */
    val cabecaY: Int,
    val provisorio: Boolean,
) {
    /** Altura do personagem (pés até o topo da caixa), px de arte. */
    val altura: Int get() = max(1, peY - caixa.y0)

    /** Altura do tronco (pés até cabecaY). */
    val alturaTronco: Int get() = (peY - cabecaY).coerceIn(1, altura)

    /** Centro horizontal da caixa (eixo da deformação e do espelho). */
    val centroX: Float get() = (caixa.x0 + caixa.x1) / 2f

    companion object {
        const val DEFAULT_TAM = 320

        fun parse(json: String): PuppetMeta? {
            val root = try { MiniJson.parse(json) } catch (e: IllegalArgumentException) { return null } as? Map<*, *> ?: return null
            val tam = (root["tam"] as? Number)?.toInt() ?: DEFAULT_TAM
            if (tam < 16 || tam > 4096) return null
            val peY = ((root["peY"] as? Number)?.toInt() ?: (tam * 15 / 16)).coerceIn(1, tam)
            val caixa = box(root["caixa"], tam) ?: return null
            val olhos = box(root["olhos"], tam)
            val cabeca = ((root["cabecaY"] as? Number)?.toInt() ?: (caixa.y0 + (peY - caixa.y0) * 2 / 5))
                .coerceIn(caixa.y0, peY - 1)
            val prov = (root["provisorio"] as? Boolean) ?: false
            return PuppetMeta(tam, peY, caixa, olhos, cabeca, prov)
        }

        private fun box(v: Any?, tam: Int): SpriteBox? {
            val l = (v as? List<*>)?.mapNotNull { (it as? Number)?.toInt() } ?: return null
            if (l.size != 4) return null
            val b = SpriteBox(l[0].coerceIn(0, tam), l[1].coerceIn(0, tam), l[2].coerceIn(0, tam), l[3].coerceIn(0, tam))
            return if (b.width > 0 && b.height > 0) b else null
        }
    }
}

/** Caminhos dos arquivos do puppet (lógica pura). */
object PuppetPaths {
    const val ROOT = "mascotes/sprites"

    fun json(species: String, skin: String) = "$ROOT/$species/$skin.json"
    fun body(species: String, skin: String) = "$ROOT/$species/$skin.webp"
    fun rim(species: String, skin: String) = "$ROOT/$species/${skin}_rim.webp"
    fun eyes(species: String, skin: String) = "$ROOT/$species/${skin}_olhos.webp"
    fun rig(species: String, skin: String) = "$ROOT/$species/${skin}_rig.json"

    /**
     * (espécie, skin) a partir da pasta ("mascotes/sprites/<especie>/<skin>"): os dois últimos segmentos.
     * Null se não houver dois segmentos.
     */
    fun speciesAndSkin(dir: String?): Pair<String, String>? {
        val parts = dir?.trim('/')?.split('/')?.filter { it.isNotBlank() } ?: return null
        if (parts.size < 2) return null
        return parts[parts.size - 2] to parts[parts.size - 1]
    }
}

/** Acesso aos arquivos do puppet. Bloqueante: chame fora da thread principal. */
interface PuppetFiles {
    /** Texto do arquivo, ou null se não existe. */
    fun readText(path: String): String?

    /** Decodifica a imagem em RGBA 8 bits SEM reescalar; null se não existe ou falhou. */
    fun loadImage(path: String): ImageBitmap?
}

/** A ilustração de uma skin pronta para desenhar: imagens + cores amostradas dela (pálpebra, brilho dos olhos). */
class PuppetSprite(
    val species: String,
    val skin: String,
    val meta: PuppetMeta,
    val body: ImageBitmap,
    val rim: ImageBitmap?,
    val eyes: ImageBitmap?,
    /** Cor da pele ao redor dos olhos (preenchimento da pálpebra). */
    val lidColor: Color,
    /** Cor viva dos olhos (brilho, efeitos temáticos). */
    val eyeColor: Color,
    /** Rig de ossos e pesos (<skin>_rig.json); null = skin sem rig (deformação antiga por altura). */
    val rig: PuppetSkin? = null,
) {
    companion object {
        /** Carrega a skin; null se o json não existe/é inválido ou a imagem principal falha. Bloqueante. */
        fun load(files: PuppetFiles, species: String, skin: String): PuppetSprite? {
            val text = files.readText(PuppetPaths.json(species, skin)) ?: return null
            val meta = PuppetMeta.parse(text) ?: return null
            val body = files.loadImage(PuppetPaths.body(species, skin)) ?: return null
            if (body.width < meta.tam || body.height < meta.tam) return null
            val rim = files.loadImage(PuppetPaths.rim(species, skin))
            val eyes = if (meta.olhos != null) files.loadImage(PuppetPaths.eyes(species, skin)) else null
            val (lid, eyeCol) = runCatching { sampleColors(meta, body, eyes) }
                .getOrDefault(Color(0xFF3A3A48) to Color(0xFF8FE8FF))
            val rig = files.readText(PuppetPaths.rig(species, skin))?.let { PuppetSkin.parse(it, species) }
            return PuppetSprite(species, skin, meta, body, rim, eyes, lid, eyeCol, rig)
        }

        /**
         * Amostra o anel de pele em volta dos olhos (a cor da pálpebra) e a cor média viva dos olhos. Só pixels bem
         * opacos; o anel exclui a própria máscara dos olhos.
         */
        internal fun sampleColors(meta: PuppetMeta, body: ImageBitmap, eyes: ImageBitmap?): Pair<Color, Color> {
            val o = meta.olhos ?: return Color(0xFF3A3A48) to Color(0xFF8FE8FF)
            val tam = meta.tam
            val pad = 6
            val x0 = max(0, o.x0 - pad); val y0 = max(0, o.y0 - pad)
            val x1 = min(tam, o.x1 + pad); val y1 = min(tam, o.y1 + pad)
            val w = x1 - x0; val h = y1 - y0
            val bodyPx = IntArray(w * h)
            body.readPixels(bodyPx, x0, y0, w, h)
            val eyePx = IntArray(w * h)
            eyes?.readPixels(eyePx, x0, y0, w, h)
            var sr = 0L; var sg = 0L; var sb = 0L; var n = 0
            var er = 0L; var eg = 0L; var eb = 0L; var ew = 0L
            for (y in 0 until h) for (x in 0 until w) {
                val i = y * w + x
                val ea = eyePx[i] ushr 24
                val c = bodyPx[i]
                val a = c ushr 24
                if (ea > 24) {
                    val ec = eyePx[i]
                    val r = (ec shr 16) and 255; val g = (ec shr 8) and 255; val b = ec and 255
                    // só o que é brilhante/saturado conta como "cor do olho" (descarta contorno escuro e pupila)
                    val mx = max(r, max(g, b)); val mn = min(r, min(g, b))
                    if (mx > 140 && mx - mn > 50) { er += r * ea; eg += g * ea; eb += b * ea; ew += ea }
                } else if (a > 200) {
                    val ax = x + x0; val ay = y + y0
                    val inside = ax >= o.x0 - 1 && ax < o.x1 + 1 && ay >= o.y0 - 1 && ay < o.y1 + 1
                    if (!inside) {
                        sr += (c shr 16) and 255; sg += (c shr 8) and 255; sb += c and 255; n++
                    }
                }
            }
            val lid = if (n > 0) Color((sr / n).toInt(), (sg / n).toInt(), (sb / n).toInt()) else Color(0xFF3A3A48)
            val eye = if (ew > 0) Color((er / ew).toInt(), (eg / ew).toInt(), (eb / ew).toInt()) else Color(0xFF8FE8FF)
            return lid to eye
        }
    }
}
