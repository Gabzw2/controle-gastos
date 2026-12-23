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

/* Parte Android do puppet: leitura de assets/ e BitmapFactory (sem reescalar). Atrás de [PuppetFiles], o resto é testável. */

/** Arquivos do puppet (assets/mascotes/sprites/...): imagens decodificadas em RGBA, sem reescalar. */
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
