package br.casal.gastos.prints

import android.content.ClipData
import android.content.ContentResolver
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.util.Log
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.core.content.IntentCompat
import br.casal.gastos.ui.MainActivity
import kotlin.concurrent.thread

/**
 * Recebe 1 ou várias imagens por "Compartilhar" (SEND / SEND_MULTIPLE, só imagens), copia para o cache, entrega à
 * [PrintsInbox] e abre o app; a navegação leva para a tela "Ler print". Sem interface própria (tema translúcido).
 */
class ReceberPrintActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (savedInstanceState != null) {
            // recriada (rotação) depois de já ter despachado: nada a fazer
            finish()
            return
        }
        val uris = urisDoIntent(intent)
            // só content://: um file:// de outro app poderia apontar para arquivos privados deste app
            .filter { it.scheme == ContentResolver.SCHEME_CONTENT }
            .distinct()
            .take(PrintsInbox.MAX_IMAGENS)
        if (uris.isEmpty()) {
            Toast.makeText(this, "Não recebi nenhuma imagem para ler", Toast.LENGTH_SHORT).show()
            finish()
            return
        }
        val app = applicationContext
        thread(name = "receber-print") {
            val copias = try {
                PrintsInbox.copiarParaCache(app, uris)
            } catch (e: Exception) {
                Log.w(TAG, "falha ao copiar print: ${e.javaClass.simpleName}")
                emptyList()
            }
            runOnUiThread {
                if (copias.isEmpty()) {
                    Toast.makeText(app, "Não consegui abrir essa imagem", Toast.LENGTH_SHORT).show()
                } else {
                    PrintsInbox.receber(copias)
                    val abrir = Intent(app, MainActivity::class.java).addFlags(
                        // NEW_TASK: a activity de compartilhar roda na tarefa do outro app; o app abre na tarefa dele
                        Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP,
                    )
                    try {
                        startActivity(abrir)
                    } catch (e: Exception) {
                        Log.w(TAG, "não abriu o app: ${e.javaClass.simpleName}")
                    }
                }
                finish()
            }
        }
    }

    private fun urisDoIntent(intent: Intent?): List<Uri> {
        if (intent == null) return emptyList()
        val lista = mutableListOf<Uri>()
        when (intent.action) {
            Intent.ACTION_SEND ->
                IntentCompat.getParcelableExtra(intent, Intent.EXTRA_STREAM, Uri::class.java)?.let { lista += it }
            Intent.ACTION_SEND_MULTIPLE ->
                IntentCompat.getParcelableArrayListExtra(intent, Intent.EXTRA_STREAM, Uri::class.java)?.let { lista += it }
        }
        // alguns apps só preenchem o ClipData
        if (lista.isEmpty()) lista += urisDoClip(intent.clipData)
        return lista
    }

    private fun urisDoClip(clip: ClipData?): List<Uri> {
        if (clip == null) return emptyList()
        return (0 until clip.itemCount).mapNotNull { clip.getItemAt(it)?.uri }
    }

    private companion object {
        const val TAG = "ReceberPrint"
    }
}
