package br.casal.gastos.prints

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.BitmapRegionDecoder
import android.graphics.Rect
import android.net.Uri
import android.os.Build
import br.casal.gastos.core.prints.LinhaOcr
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.Text
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.TextRecognizer
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.tasks.await
import kotlinx.coroutines.withContext
import java.io.Closeable
import java.io.IOException

/**
 * OCR no aparelho (ML Kit, modelo latino empacotado: funciona sem internet e sem Play Services).
 * Devolve cada linha de texto com a caixa em pixels da imagem inteira. O texto lido nunca vai para log.
 */
class OcrLeitor(context: Context) : Closeable {
    private val context = context.applicationContext
    private var reconhecedor: TextRecognizer? = null

    private fun cliente(): TextRecognizer =
        reconhecedor ?: TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS).also { reconhecedor = it }

    /** Lê uma imagem. Print de rolagem (mais de [ALTURA_MAX] px) é lido em faixas, com as caixas no lugar certo. */
    suspend fun ler(uri: Uri): List<LinhaOcr> = withContext(Dispatchers.IO) {
        val (largura, altura) = dimensoes(uri)
        if (altura > ALTURA_MAX && largura > 0) {
            lerEmFaixas(uri, largura, altura)
        } else {
            val imagem = InputImage.fromFilePath(context, uri)
            linhasDe(cliente().process(imagem).await(), 0)
        }
    }

    private fun dimensoes(uri: Uri): Pair<Int, Int> {
        val opcoes = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, opcoes) }
            ?: throw IOException("imagem não abre")
        return opcoes.outWidth to opcoes.outHeight
    }

    private suspend fun lerEmFaixas(uri: Uri, largura: Int, altura: Int): List<LinhaOcr> {
        val entrada = context.contentResolver.openInputStream(uri) ?: throw IOException("imagem não abre")
        return entrada.use { stream ->
            val decodificador = novoDecodificador(stream) ?: throw IOException("imagem não decodifica")
            try {
                val linhas = mutableListOf<LinhaOcr>()
                var topo = 0
                while (topo < altura) {
                    val base = minOf(altura, topo + FAIXA)
                    val primeira = topo == 0
                    val ultima = base == altura
                    val bitmap: Bitmap = decodificador.decodeRegion(Rect(0, topo, largura, base), null)
                        ?: throw IOException("faixa não decodifica")
                    try {
                        val texto = cliente().process(InputImage.fromBitmap(bitmap, 0)).await()
                        // cada faixa "é dona" do meio da sobra: a linha na emenda entra uma vez só
                        val donaDe = if (primeira) 0 else SOBRA / 2
                        val donaAte = if (ultima) Int.MAX_VALUE else (base - topo) - SOBRA / 2
                        linhasDe(texto, 0).filter { l ->
                            val centro = (l.topo + l.base) / 2
                            centro >= donaDe && centro < donaAte
                        }.mapTo(linhas) { it.copy(topo = it.topo + topo, base = it.base + topo) }
                    } finally {
                        bitmap.recycle()
                    }
                    if (ultima) break
                    topo = base - SOBRA
                }
                linhas
            } finally {
                decodificador.recycle()
            }
        }
    }

    @Suppress("DEPRECATION")
    private fun novoDecodificador(stream: java.io.InputStream): BitmapRegionDecoder? =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            BitmapRegionDecoder.newInstance(stream)
        } else {
            BitmapRegionDecoder.newInstance(stream, false)
        }

    private fun linhasDe(texto: Text, deslocamentoY: Int): List<LinhaOcr> =
        texto.textBlocks.flatMap { bloco ->
            bloco.lines.mapNotNull { linha ->
                val caixa = linha.boundingBox ?: return@mapNotNull null
                LinhaOcr(linha.text, caixa.left, caixa.top + deslocamentoY, caixa.right, caixa.bottom + deslocamentoY)
            }
        }

    override fun close() {
        reconhecedor?.close()
        reconhecedor = null
    }

    companion object {
        const val ALTURA_MAX = 4096
        const val FAIXA = 2400
        const val SOBRA = 200
    }
}
