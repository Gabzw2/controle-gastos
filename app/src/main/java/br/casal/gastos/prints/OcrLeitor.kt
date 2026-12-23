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

    /**
     * Lê uma imagem. Print de rolagem (mais de [ALTURA_MAX] px) é lido em faixas, com as caixas no lugar certo.
     * Lado maior acima de [LADO_MAX] px é reduzido na decodificação (inSampleSize) e as caixas voltam à escala da
     * imagem inteira. Falta de memória vira [PrintIlegivel] ("não consegui ler este print").
     */
    suspend fun ler(uri: Uri): List<LinhaOcr> = withContext(Dispatchers.IO) {
        try {
            val (largura, altura) = dimensoes(uri)
            when {
                altura > ALTURA_MAX && largura > 0 -> lerEmFaixas(uri, largura, altura)
                maxOf(largura, altura) > LADO_MAX -> lerReduzida(uri, amostra(maxOf(largura, altura)))
                else -> linhasDe(cliente().process(InputImage.fromFilePath(context, uri)).await(), 0)
            }
        } catch (e: OutOfMemoryError) {
            throw PrintIlegivel()
        }
    }

    /** Menor potência de 2 que deixa [lado] em até [LADO_MAX] px. */
    private fun amostra(lado: Int): Int {
        var s = 1
        while (lado / s > LADO_MAX) s *= 2
        return s
    }

    private suspend fun lerReduzida(uri: Uri, amostra: Int): List<LinhaOcr> {
        val opcoes = BitmapFactory.Options().apply { inSampleSize = amostra }
        val bitmap = context.contentResolver.openInputStream(uri)?.use { BitmapFactory.decodeStream(it, null, opcoes) }
            ?: throw IOException("imagem não decodifica")
        return try {
            linhasDe(cliente().process(InputImage.fromBitmap(bitmap, 0)).await(), 0).map { escalar(it, amostra, 0) }
        } finally {
            bitmap.recycle()
        }
    }

    /** Caixa decodificada com [amostra] de volta à escala da imagem inteira, deslocada [topo] px. */
    private fun escalar(l: LinhaOcr, amostra: Int, topo: Int): LinhaOcr =
        l.copy(esq = l.esq * amostra, dir = l.dir * amostra, topo = l.topo * amostra + topo, base = l.base * amostra + topo)

    internal fun dimensoes(uri: Uri): Pair<Int, Int> {
        val opcoes = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        val entrada = context.contentResolver.openInputStream(uri) ?: throw IOException("imagem não abre")
        // só mede: aqui o decodeStream devolve sempre null; o que vale são outWidth/outHeight
        entrada.use { BitmapFactory.decodeStream(it, null, opcoes) }
        if (opcoes.outWidth <= 0 || opcoes.outHeight <= 0) throw IOException("imagem não decodifica")
        return opcoes.outWidth to opcoes.outHeight
    }

    private suspend fun lerEmFaixas(uri: Uri, largura: Int, altura: Int): List<LinhaOcr> {
        val entrada = context.contentResolver.openInputStream(uri) ?: throw IOException("imagem não abre")
        return entrada.use { stream ->
            val decodificador = novoDecodificador(stream) ?: throw IOException("imagem não decodifica")
            // faixa larga demais (tablet, print de PC): reduz a largura na decodificação
            val fator = amostra(largura)
            val opcoes = BitmapFactory.Options().apply { inSampleSize = fator }
            try {
                val linhas = mutableListOf<LinhaOcr>()
                var topo = 0
                while (topo < altura) {
                    val base = minOf(altura, topo + FAIXA)
                    val primeira = topo == 0
                    val ultima = base == altura
                    val bitmap: Bitmap = decodificador.decodeRegion(Rect(0, topo, largura, base), opcoes)
                        ?: throw IOException("faixa não decodifica")
                    try {
                        val texto = cliente().process(InputImage.fromBitmap(bitmap, 0)).await()
                        // cada faixa "é dona" do meio da sobra: a linha na emenda entra uma vez só
                        val donaDe = if (primeira) 0 else SOBRA / 2
                        val donaAte = if (ultima) Int.MAX_VALUE else (base - topo) - SOBRA / 2
                        linhasDe(texto, 0).map { escalar(it, fator, 0) }.filter { l ->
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
        /** Lado maior acima disso é reduzido na decodificação (ML Kit não precisa de mais para texto de tela). */
        const val LADO_MAX = 2500
        const val ALTURA_MAX = 4096
        const val FAIXA = 2400
        const val SOBRA = 200
    }
}

/** O print não pôde ser lido (memória insuficiente para a imagem). */
class PrintIlegivel : IOException("não consegui ler este print")
