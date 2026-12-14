package br.casal.gastos.cenario

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import br.casal.gastos.core.cenario.Ambiente
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * Parte Android do cenário: lê os PNG de assets/cenarios2d/dragao/<ambiente>/ (longe, fundo, chao, meio, frente) com
 * BitmapFactory, sem reescalar (inScaled = false: 1 px de arte = 1 px do bitmap). Cache LRU de 2 ambientes
 * (5 camadas, ~8 MB por ambiente). Falta de arquivo = null (o desenho cai no degradê de reserva).
 */
object CenarioAssets {
    private const val MAX_CACHE = 2
    private val cache = LinkedHashMap<Ambiente, CenarioCamadas>(4, 0.75f, true)

    suspend fun carregar(context: Context, ambiente: Ambiente): CenarioCamadas? {
        synchronized(cache) { cache[ambiente]?.let { return it } }
        val novo = withContext(Dispatchers.IO) { ler(context.applicationContext, CenarioCatalogo.def(ambiente).pasta) }
            ?: return null
        synchronized(cache) {
            cache[ambiente] = novo
            while (cache.size > MAX_CACHE) cache.remove(cache.keys.first())
        }
        return novo
    }

    private fun ler(context: Context, pasta: String): CenarioCamadas? {
        fun png(nome: String): ImageBitmap? {
            val opts = BitmapFactory.Options().apply {
                inScaled = false
                inPreferredConfig = Bitmap.Config.ARGB_8888
            }
            return try {
                context.assets.open("$pasta/$nome.png").use { BitmapFactory.decodeStream(it, null, opts) }?.asImageBitmap()
            } catch (e: Throwable) {
                null
            }
        }
        val longe = png("longe") ?: return null
        val fundo = png("fundo") ?: return null
        val chao = png("chao") ?: return null
        val meio = png("meio") ?: return null
        val frente = png("frente") ?: return null
        return CenarioCamadas(longe, fundo, chao, meio, frente)
    }
}
