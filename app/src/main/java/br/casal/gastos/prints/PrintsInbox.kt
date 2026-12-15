package br.casal.gastos.prints

import android.content.ContentResolver
import android.content.Context
import android.net.Uri
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.getAndUpdate
import kotlinx.coroutines.flow.update
import java.io.File
import java.io.IOException

/**
 * Imagens recebidas por "Compartilhar", já copiadas para cacheDir/prints_in/ (a permissão do URI de outro app
 * morre junto com a activity que recebeu). A navegação abre a tela "Ler print" quando [pendentes] fica não vazia.
 * Só em memória: nada disso sobe para a nuvem, e as cópias são apagadas quando a tela de leitura fecha.
 */
object PrintsInbox {
    const val MAX_IMAGENS = 10
    private const val PASTA = "prints_in"
    /** Uma captura de tela fica bem abaixo disso; acima, não é print (vídeo renomeado, foto RAW...). */
    private const val MAX_BYTES = 40L * 1024 * 1024
    private const val VIDA_MAX_MILLIS = 24L * 60 * 60 * 1000

    private val _pendentes = MutableStateFlow<List<Uri>>(emptyList())
    val pendentes: StateFlow<List<Uri>> = _pendentes.asStateFlow()

    fun receber(uris: List<Uri>) {
        if (uris.isEmpty()) return
        _pendentes.update { (it + uris).distinct().takeLast(MAX_IMAGENS) }
    }

    /** Devolve e esvazia. */
    fun consumir(): List<Uri> = _pendentes.getAndUpdate { emptyList() }

    fun pasta(context: Context): File = File(context.cacheDir, PASTA)

    /** true se o URI é uma cópia nossa em cacheDir/prints_in/ (pode ser apagada ao sair). */
    fun ehCopia(context: Context, uri: Uri): Boolean {
        if (uri.scheme != ContentResolver.SCHEME_FILE) return false
        val caminho = uri.path ?: return false
        val arquivo = File(caminho)
        return arquivo.parentFile?.canonicalPath == pasta(context).canonicalPath
    }

    /**
     * Copia cada imagem para cacheDir/prints_in/ e devolve os URIs das cópias (file://). Bloqueia: chamar fora da
     * thread principal. Imagens que não abrem ou passam do limite são puladas.
     */
    fun copiarParaCache(context: Context, uris: List<Uri>): List<Uri> {
        val dir = pasta(context)
        if (!dir.exists() && !dir.mkdirs()) return emptyList()
        limparAntigas(context)
        val resolver = context.contentResolver
        val agora = System.currentTimeMillis()
        val copias = mutableListOf<Uri>()
        for ((i, uri) in uris.take(MAX_IMAGENS).withIndex()) {
            val tipo = runCatching { resolver.getType(uri) }.getOrNull()
            if (tipo != null && !tipo.startsWith("image/")) continue
            val destino = File(dir, "print_${agora}_$i")
            try {
                val ok = resolver.openInputStream(uri)?.use { entrada ->
                    destino.outputStream().use { saida ->
                        val buf = ByteArray(64 * 1024)
                        var total = 0L
                        while (true) {
                            val n = entrada.read(buf)
                            if (n < 0) break
                            total += n
                            if (total > MAX_BYTES) return@use false
                            saida.write(buf, 0, n)
                        }
                        total > 0
                    }
                } ?: false
                if (ok) copias += Uri.fromFile(destino) else destino.delete()
            } catch (e: IOException) {
                destino.delete()
            } catch (e: SecurityException) {
                destino.delete()
            }
        }
        return copias
    }

    /** Apaga as cópias dadas (só as que estão em cacheDir/prints_in/). */
    fun apagar(context: Context, uris: Collection<Uri>) {
        for (u in uris) if (ehCopia(context, u)) u.path?.let { File(it).delete() }
    }

    /** Cópias esquecidas (app fechado no meio) com mais de um dia, que ninguém está esperando ler. */
    fun limparAntigas(context: Context) {
        val limite = System.currentTimeMillis() - VIDA_MAX_MILLIS
        val esperando = _pendentes.value.mapNotNull { it.path }.toSet()
        pasta(context).listFiles()?.forEach { f ->
            if (f.lastModified() < limite && f.path !in esperando) f.delete()
        }
    }
}
