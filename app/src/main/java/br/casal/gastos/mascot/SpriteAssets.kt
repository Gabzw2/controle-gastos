package br.casal.gastos.mascot

import android.content.Context
import android.content.res.AssetManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.provider.Settings
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect

/*
 * Parte Android do player: lê os sprites de assets/ e decodifica com BitmapFactory (SEM reescalar: inScaled = false, para
 * 1 px de arte = 1 px do bitmap). Tudo o que é Android fica aqui e atrás de [SpriteFiles]; o resto do player é testável.
 */
class AssetSpriteFiles(private val assets: AssetManager) : SpriteFiles {

    override fun readText(path: String): String? = try {
        assets.open(path).bufferedReader(Charsets.UTF_8).use { it.readText() }
    } catch (e: Exception) {
        null
    }

    override fun loadStrip(path: String, cel: Int, frames: Int, mask: Boolean): SpriteStrip? {
        val opts = BitmapFactory.Options().apply {
            inScaled = false
            inPreferredConfig = Bitmap.Config.ARGB_8888
        }
        val full = try {
            assets.open(path).use { BitmapFactory.decodeStream(it, null, opts) }
        } catch (e: Throwable) {
            // inclui OutOfMemoryError: sem memória para a tira = sem a tira (o clipe falha, o app não cai)
            null
        } ?: return null
        var keepFull = false
        var keepSource = false
        return try {
            if (full.height < cel || full.width < cel) return null
            // quadros de verdade na tira (pode ter menos que o sprite.json diz; nunca mais)
            val n = minOf(frames, full.width / cel).coerceAtLeast(1)
            // máscara do rim: só o alfa (ALPHA_8 = 1 byte por pixel, 4x menos memória)
            val source = if (mask) full.extractAlpha() else full
            val perChunk = SpriteLayout.framesPerChunk(cel)
            val chunks = ArrayList<ImageBitmap>()
            for (ci in 0 until SpriteLayout.chunkCount(n, perChunk)) {
                val first = ci * perChunk
                val count = minOf(perChunk, n - first)
                // createBitmap devolve a PRÓPRIA origem quando a fatia é a imagem toda: então não pode ser reciclada
                val piece = Bitmap.createBitmap(source, first * cel, 0, count * cel, cel)
                if (piece === full) keepFull = true
                if (piece === source) keepSource = true
                // sobe a textura agora (thread de carga) para o primeiro desenho não pagar o upload na principal
                piece.prepareToDraw()
                chunks += piece.asImageBitmap()
            }
            if (source !== full && !keepSource) source.recycle()
            SpriteStrip(chunks, cel, n, perChunk)
        } catch (e: Throwable) {
            null
        } finally {
            if (!keepFull) full.recycle()
        }
    }
}

/** Arquivos do puppet (assets/mascotes/sprites/...): PNGs decodificados em RGBA, sem reescalar. */
class AssetPuppetFiles(private val assets: AssetManager) : PuppetFiles {
    override fun readText(path: String): String? = try {
        assets.open(path).bufferedReader(Charsets.UTF_8).use { it.readText() }
    } catch (e: Exception) {
        null
    }

    override fun loadImage(path: String): ImageBitmap? {
        val opts = BitmapFactory.Options().apply {
            inScaled = false
            inPreferredConfig = Bitmap.Config.ARGB_8888
        }
        return try {
            assets.open(path).use { BitmapFactory.decodeStream(it, null, opts) }
                ?.also { it.prepareToDraw() }?.asImageBitmap()
        } catch (e: Throwable) {
            null
        }
    }
}

/** True quando o usuário desligou as animações do sistema (ANIMATOR_DURATION_SCALE == 0). */
fun isSystemAnimationOff(context: Context): Boolean = runCatching {
    Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f
}.getOrDefault(false)

@Composable
fun rememberReducedMotion(): Boolean {
    val context = LocalContext.current
    var reduced by remember { mutableStateOf(isSystemAnimationOff(context)) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { reduced = isSystemAnimationOff(context) }
    return reduced
}
