package br.casal.gastos.cenario

import android.app.ActivityManager
import android.content.ComponentCallbacks2
import android.content.Context
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import br.casal.gastos.core.cenario.Ambiente
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

/**
 * Parte Android do cenário: lê assets/cenarios2d/<tema>/<ambiente>/{longe,fundo,chao,meio,frente}.webp (com reserva em .png)
 * com BitmapFactory, sem reescalar (inScaled = false: 1 px de arte = 1 px do bitmap). Tema que não existe cai em
 * [TEMA_PADRAO] ("dragao_negro"). Cache LRU por (tema, ambiente) limitado em BYTES: 1/8 do `memoryClass` do aparelho
 * (e sempre cabe pelo menos 1 cenário, ~8 MB); é esvaziado em onTrimMemory (app em segundo plano) e onLowMemory.
 * Falta de arquivo = null (o desenho cai no degradê de reserva).
 */
object CenarioAssets {
    private val cache = LinkedHashMap<String, CenarioCamadas>(4, 0.75f, true)
    private var bytesCache = 0L
    private var limiteBytes = 24L * 1024 * 1024
    private var registrado = false

    /** Uma leitura por vez: fundo e frente pedem o mesmo cenário juntos e o segundo reaproveita o do primeiro. */
    private val leitura = Mutex()

    /** Tamanho aproximado do cenário na memória (ARGB_8888 das 5 camadas). */
    private fun bytes(c: CenarioCamadas): Long =
        listOf(c.longe, c.fundo, c.chao, c.meio, c.frente).sumOf { it.width.toLong() * it.height * 4L }

    /** Define o limite pelo `memoryClass` e registra o esvaziamento sob pouca memória (uma vez só). */
    private fun preparar(app: Context) {
        synchronized(cache) {
            if (registrado) return
            registrado = true
            val am = app.getSystemService(Context.ACTIVITY_SERVICE) as? ActivityManager
            if (am != null) limiteBytes = am.memoryClass * 1024L * 1024L / 8L
        }
        app.registerComponentCallbacks(object : ComponentCallbacks2 {
            override fun onTrimMemory(level: Int) {
                if (level >= ComponentCallbacks2.TRIM_MEMORY_UI_HIDDEN) limpar()
            }
            override fun onLowMemory() = limpar()
            override fun onConfigurationChanged(newConfig: Configuration) {}
        })
    }

    /** Solta os cenários guardados (os que estão na tela continuam vivos pela referência da composição). */
    fun limpar() {
        synchronized(cache) { cache.clear(); bytesCache = 0L }
    }

    /** Atalho da API antiga: o tema "dragao_negro". */
    suspend fun carregar(context: Context, ambiente: Ambiente): CenarioCamadas? = carregar(context, TEMA_PADRAO, ambiente)

    suspend fun carregar(context: Context, tema: String, ambiente: Ambiente): CenarioCamadas? {
        val t = CenarioCatalogo.resolverTema(tema)
        val chave = "$t/${ambiente.name}"
        guardado(chave)?.let { return it }
        return leitura.withLock { guardado(chave) ?: lerEGuardar(context, t, ambiente, chave) }
    }

    private fun guardado(chave: String): CenarioCamadas? = synchronized(cache) { cache[chave] }

    private suspend fun lerEGuardar(context: Context, t: String, ambiente: Ambiente, chave: String): CenarioCamadas? {
        val app = context.applicationContext
        preparar(app)
        val pasta = CenarioCatalogo.def(t, ambiente).pasta
        // tema sem arte no APK (metadados gerados sem os webp): tenta o padrão
        val novo = withContext(Dispatchers.IO) {
            ler(app, pasta) ?: if (t != TEMA_PADRAO) ler(app, CenarioCatalogo.def(TEMA_PADRAO, ambiente).pasta) else null
        } ?: return null
        synchronized(cache) {
            cache.put(chave, novo)?.let { bytesCache -= bytes(it) }
            bytesCache += bytes(novo)
            // tira os mais antigos até caber no limite (mas sempre fica o mais recente)
            val iter = cache.entries.iterator()
            while (bytesCache > limiteBytes && cache.size > 1 && iter.hasNext()) {
                val e = iter.next()
                if (e.value === novo) continue
                bytesCache -= bytes(e.value)
                iter.remove()
            }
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
                if (bmp != null) {
                    bmp.prepareToDraw() // sobe para a GPU antes do 1º quadro
                    return bmp.asImageBitmap()
                }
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
