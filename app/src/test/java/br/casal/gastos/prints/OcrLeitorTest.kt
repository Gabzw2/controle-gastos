package br.casal.gastos.prints

import android.app.Application
import android.graphics.Bitmap
import android.net.Uri
import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import java.io.IOException

/** Com o decodificador de verdade: medir a imagem não pode falhar só porque nenhum bitmap volta. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], application = Application::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class OcrLeitorTest {
    private val app = RuntimeEnvironment.getApplication()

    @Test
    fun medeUmPrintDeVerdade() {
        val arquivo = File(app.cacheDir, "print.png")
        arquivo.outputStream().use {
            Bitmap.createBitmap(108, 240, Bitmap.Config.ARGB_8888).compress(Bitmap.CompressFormat.PNG, 100, it)
        }
        assertEquals(108 to 240, OcrLeitor(app).dimensoes(Uri.fromFile(arquivo)))
    }

    @Test
    fun arquivoQueNaoEImagemDaErro() {
        val arquivo = File(app.cacheDir, "texto.png").apply { writeText("não sou imagem") }
        assertThrows(IOException::class.java) { OcrLeitor(app).dimensoes(Uri.fromFile(arquivo)) }
    }
}
