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
 * Parte Android do cenário: lê assets/cenarios2d/<tema>/<ambiente>/{longe,fundo,chao,meio,frente}.webp (com reserva em .png)
 * com BitmapFactory, sem reescalar (inScaled = false: 1 px de arte = 1 px do bitmap). Tema que não existe cai em
 * [TEMA_PADRAO] ("dragao_negro"). Cache LRU por (tema, ambiente) com [MAX_CACHE] entradas (5 camadas, ~8 MB cada).
 * Falta de arquivo = null (o desenho cai no degradê de reserva).
 */
object CenarioAssets {
    private const val MAX_CACHE = 3
    private val cache = LinkedHashMap<String, CenarioCamadas>(4, 0.75f, true)

    /** Atalho da API antiga: o tema "dragao_negro". */
    suspend fun carregar(context: Context, ambiente: Ambiente): CenarioCamadas? = carregar(context, TEMA_PADRAO, ambiente)

    suspend fun carregar(context: Context, tema: String, ambiente: Ambiente): CenarioCamadas? {
        val t = CenarioCatalogo.resolverTema(tema)
        val chave = "$t/${ambiente.name}"
        synchronized(cache) { cache[chave]?.let { return it } }
        val app = context.applicationContext
        val pasta = CenarioCatalogo.def(t, ambiente).pasta
        // tema sem arte no APK (metadados gerados sem os webp): tenta o padrão
        val novo = withContext(Dispatchers.IO) {
            ler(app, pasta) ?: if (t != TEMA_PADRAO) ler(app, CenarioCatalogo.def(TEMA_PADRAO, ambiente).pasta) else null
        } ?: return null
        synchronized(cache) {
            cache[chave] = novo
            while (cache.size > MAX_CACHE) cache.remove(cache.keys.first())
        }
        return novo
    }

    private fun ler(context: Context, pasta: String): CenarioCamadas? {
        fun camada(nome: String): ImageBitmap? {
            val opts = BitmapFactory.Options().apply {
                inScaled = false
                inPreferredConfig = Bitmap.Config.ARGB_8888
            }
            for (ext in EXTENSOES) {
                val bmp = try {
                    context.assets.open("$pasta/$nome.$ext").use { BitmapFactory.decodeStream(it, null, opts) }
                } catch (e: Throwable) {
                    null
                }
                if (bmp != null) return bmp.asImageBitmap()
            }
            return null
        }
        val longe = camada("longe") ?: return null
        val fundo = camada("fundo") ?: return null
        val chao = camada("chao") ?: return null
        val meio = camada("meio") ?: return null
        val frente = camada("frente") ?: return null
        return CenarioCamadas(longe, fundo, chao, meio, frente)
    }

    private val EXTENSOES = listOf("webp", "png")
}
