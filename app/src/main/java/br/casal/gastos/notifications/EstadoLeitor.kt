package br.casal.gastos.notifications

import android.content.ComponentName
import android.content.Context
import android.service.notification.NotificationListenerService
import android.util.Log
import kotlinx.coroutines.flow.MutableStateFlow

/** Se o Android está mesmo entregando os avisos: ter a permissão não garante que o serviço esteja ligado. */
object EstadoLeitor {
    private const val ARQUIVO = "leitor_avisos"
    private const val QUANDO = "ultimo_millis"
    private const val BANCO = "ultimo_banco"

    val conectado = MutableStateFlow(false)

    private fun prefs(context: Context) = context.applicationContext.getSharedPreferences(ARQUIVO, Context.MODE_PRIVATE)

    /** Só o banco e a hora do último aviso visto, nunca o texto. */
    fun anotarAviso(context: Context, quandoMillis: Long, banco: String) {
        if (quandoMillis < prefs(context).getLong(QUANDO, 0L)) return
        prefs(context).edit().putLong(QUANDO, quandoMillis).putString(BANCO, banco).apply()
    }

    fun ultimoAviso(context: Context): Pair<Long, String>? {
        val banco = prefs(context).getString(BANCO, null) ?: return null
        return prefs(context).getLong(QUANDO, 0L) to banco
    }

    /** Pede ao Android para ligar o leitor de novo (ele às vezes fica parado depois de atualizar o app). */
    fun religar(context: Context) {
        if (conectado.value || !NotificationAccess.isEnabled(context)) return
        try {
            NotificationListenerService.requestRebind(ComponentName(context, BankNotificationListener::class.java))
        } catch (e: Exception) {
            Log.w("EstadoLeitor", "falha ao religar: ${e.javaClass.simpleName}")
        }
    }
}
