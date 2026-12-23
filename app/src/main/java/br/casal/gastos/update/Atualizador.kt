package br.casal.gastos.update

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.provider.Settings
import android.util.Log
import androidx.core.content.FileProvider
import java.io.File
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL
import kotlin.coroutines.coroutineContext
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext
import org.json.JSONObject

/** Versão publicada no GitHub Releases (tag "v<versionCode>", com um .apk anexado). */
data class NovaVersao(val versionCode: Int, val nome: String, val urlApk: String, val tamanhoBytes: Long, val notas: String)

sealed interface Verificacao {
    data class Disponivel(val versao: NovaVersao) : Verificacao
    data object EmDia : Verificacao
    /** Repositório privado ou sem Releases: o GitHub responde 404 sem login. */
    data object Indisponivel : Verificacao
    data object SemConexao : Verificacao
    /** O GitHub limitou as consultas sem login (403/429): adianta esperar. */
    data object Limitado : Verificacao
}

/**
 * Atualização do app sem loja: o CI publica cada versão como Release no GitHub (grátis) e o app baixa o APK de lá.
 * O Android só instala por cima se o APK novo tiver a MESMA assinatura do instalado (chave fixa nos segredos do CI)
 * e versionCode maior (o CI usa o número da execução).
 */
object Atualizador {
    /** Dono/repositório onde as Releases são publicadas. Precisa ser público para o app baixar sem login. */
    const val REPO = "Gabzw2/controle-gastos"

    private const val TAG = "Atualizador"
    private const val PREFS = "atualizador"
    private const val CHAVE_ULTIMA_VERIFICACAO = "ultimaVerificacao"
    private const val CHAVE_ADIADA = "versaoAdiada"
    private const val PASTA = "atualizacao" // a mesma de res/xml/atualizacao_paths.xml
    private const val INTERVALO_AUTOMATICO_MS = 6L * 60 * 60 * 1000 // no máximo 4 consultas por dia (limite da API: 60/h)

    fun versaoInstalada(context: Context): Int {
        val pm = context.packageManager
        val info = if (Build.VERSION.SDK_INT >= 33) {
            pm.getPackageInfo(context.packageName, PackageManager.PackageInfoFlags.of(0))
        } else {
            @Suppress("DEPRECATION")
            pm.getPackageInfo(context.packageName, 0)
        }
        return if (Build.VERSION.SDK_INT >= 28) info.longVersionCode.toInt()
        else @Suppress("DEPRECATION") info.versionCode
    }

    fun nomeVersaoInstalada(context: Context): String = try {
        @Suppress("DEPRECATION")
        context.packageManager.getPackageInfo(context.packageName, 0).versionName ?: "?"
    } catch (e: Exception) {
        "?"
    }

    /** Apaga do cache os APKs que já foram instalados (ou são mais velhos que o app). */
    suspend fun apagarApksInstalados(context: Context): Unit = withContext(Dispatchers.IO) {
        val instalada = versaoInstalada(context)
        File(context.cacheDir, PASTA).listFiles()?.forEach { if (apkJaInstalado(it.name, instalada)) it.delete() }
    }

    /** Verificação automática ao abrir: respeita o intervalo e a versão que a pessoa mandou "Depois". */
    suspend fun verificarSeHora(context: Context): NovaVersao? {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val agora = System.currentTimeMillis()
        if (agora - prefs.getLong(CHAVE_ULTIMA_VERIFICACAO, 0L) < INTERVALO_AUTOMATICO_MS) return null
        val r = verificar(context)
        if (r != Verificacao.SemConexao) prefs.edit().putLong(CHAVE_ULTIMA_VERIFICACAO, agora).apply()
        val v = (r as? Verificacao.Disponivel)?.versao ?: return null
        return v.takeIf { it.versionCode > prefs.getInt(CHAVE_ADIADA, 0) }
    }

    /** "Depois": não pergunta de novo por essa versão na verificação automática (o botão dos Ajustes continua). */
    fun adiar(context: Context, versao: NovaVersao) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putInt(CHAVE_ADIADA, versao.versionCode).apply()
    }

    suspend fun verificar(context: Context): Verificacao = withContext(Dispatchers.IO) {
        var con: HttpURLConnection? = null
        try {
            con = URL("https://api.github.com/repos/$REPO/releases/latest").openConnection() as HttpURLConnection
            con.connectTimeout = 10_000
            con.readTimeout = 15_000
            con.setRequestProperty("Accept", "application/vnd.github+json")
            con.setRequestProperty("User-Agent", "gastos-casal-app")
            val codigo = con.responseCode
            if (codigo == 404) return@withContext Verificacao.Indisponivel
            if (limiteDoGitHub(codigo)) {
                Log.w(TAG, "limite do GitHub: $codigo")
                // guarda o horário para a verificação automática não insistir; o botão dos Ajustes continua valendo
                context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
                    .putLong(CHAVE_ULTIMA_VERIFICACAO, System.currentTimeMillis()).apply()
                return@withContext Verificacao.Limitado
            }
            if (codigo != 200) {
                Log.w(TAG, "resposta $codigo")
                return@withContext Verificacao.SemConexao
            }
            val json = JSONObject(con.inputStream.bufferedReader().use { it.readText() })
            val tag = json.optString("tag_name")
            val versionCode = tag.removePrefix("v").toIntOrNull() ?: return@withContext Verificacao.EmDia
            val assets = json.optJSONArray("assets") ?: return@withContext Verificacao.EmDia
            var url: String? = null
            var tamanho = 0L
            for (i in 0 until assets.length()) {
                val a = assets.getJSONObject(i)
                if (a.optString("name").endsWith(".apk")) {
                    url = a.optString("browser_download_url")
                    tamanho = a.optLong("size")
                    break
                }
            }
            if (url.isNullOrEmpty() || versionCode <= versaoInstalada(context)) return@withContext Verificacao.EmDia
            Verificacao.Disponivel(
                NovaVersao(
                    versionCode = versionCode,
                    nome = json.optString("name").ifBlank { tag },
                    urlApk = url,
                    tamanhoBytes = tamanho,
                    notas = json.optString("body").take(1500),
                )
            )
        } catch (e: IOException) {
            Log.w(TAG, "sem conexão: ${e.javaClass.simpleName}")
            Verificacao.SemConexao
        } catch (e: Exception) {
            Log.w(TAG, "falha ao verificar: ${e.javaClass.simpleName}")
            Verificacao.SemConexao
        } finally {
            con?.disconnect()
        }
    }

    /** Baixa o APK para o cache do app. [progresso] recebe 0..1 (ou -1 se o tamanho é desconhecido). */
    suspend fun baixar(context: Context, versao: NovaVersao, progresso: (Float) -> Unit): File = withContext(Dispatchers.IO) {
        val pasta = File(context.cacheDir, PASTA).apply { mkdirs() }
        pasta.listFiles()?.forEach { it.delete() } // só guarda o APK da vez
        val destino = File(pasta, "gastos-casal-v${versao.versionCode}.apk")
        val parcial = File(pasta, destino.name + ".parcial")
        // o GitHub redireciona para outro host https; o HttpURLConnection segue redirecionamento https -> https
        val con = URL(versao.urlApk).openConnection() as HttpURLConnection
        try {
            con.connectTimeout = 15_000
            con.readTimeout = 30_000
            con.instanceFollowRedirects = true
            con.setRequestProperty("User-Agent", "gastos-casal-app")
            if (con.responseCode != 200) throw IOException("HTTP ${con.responseCode}")
            val total = con.contentLengthLong.takeIf { it > 0 } ?: versao.tamanhoBytes
            con.inputStream.use { entrada ->
                parcial.outputStream().use { saida ->
                    val buf = ByteArray(64 * 1024)
                    var lido = 0L
                    var ultimo = -1
                    while (true) {
                        coroutineContext.ensureActive()
                        val n = entrada.read(buf)
                        if (n < 0) break
                        saida.write(buf, 0, n)
                        lido += n
                        if (total > 0) {
                            val pct = (lido * 100 / total).toInt()
                            if (pct != ultimo) {
                                ultimo = pct
                                progresso(lido.toFloat() / total)
                            }
                        } else {
                            progresso(-1f)
                        }
                    }
                }
            }
            if (!parcial.renameTo(destino)) throw IOException("não renomeou")
            destino
        } finally {
            con.disconnect()
            parcial.delete()
        }
    }

    /** Android 8+: o app precisa da permissão "instalar apps desconhecidos" (a pessoa liga uma vez). */
    fun podeInstalar(context: Context): Boolean = context.packageManager.canRequestPackageInstalls()

    fun abrirPermissaoInstalar(context: Context) {
        val intent = Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:${context.packageName}"))
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        try {
            context.startActivity(intent)
        } catch (e: ActivityNotFoundException) {
            context.startActivity(Intent(Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        }
    }

    /** Abre o instalador do Android com o APK baixado (ele confirma com a pessoa e mantém os dados do app). */
    fun instalar(context: Context, apk: File) {
        val uri = FileProvider.getUriForFile(context, "${context.packageName}.atualizacao", apk)
        val intent = Intent(Intent.ACTION_VIEW)
            .setDataAndType(uri, "application/vnd.android.package-archive")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
        context.startActivity(intent)
    }
}
