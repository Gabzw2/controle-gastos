package br.casal.gastos.treinador

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import br.casal.gastos.R
import br.casal.gastos.ui.MainActivity

/** Notificações do treinador: um canal só, importância padrão, toque abre a tela certa (extra `rota`). */
object Notificacoes {
    const val CANAL = "treinador"

    fun podeNotificar(context: Context): Boolean {
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
        ) return false
        return NotificationManagerCompat.from(context).areNotificationsEnabled()
    }

    private fun garantirCanal(context: Context) {
        val nm = context.getSystemService(NotificationManager::class.java) ?: return
        if (nm.getNotificationChannel(CANAL) != null) return
        val canal = NotificationChannel(CANAL, "Treinador", NotificationManager.IMPORTANCE_DEFAULT).apply {
            description = "Resumo da semana, contas a vencer e lembretes da lista de desejos"
        }
        nm.createNotificationChannel(canal)
    }

    fun cancelar(context: Context, chave: String) = NotificationManagerCompat.from(context).cancel(chave, 0)

    /** A notificação [chave] ainda está na barra? */
    fun visivel(context: Context, chave: String): Boolean =
        context.getSystemService(NotificationManager::class.java)?.activeNotifications?.any { it.tag == chave } == true

    /** Mostra (ou atualiza) a notificação [chave]. Sem permissão não faz nada: tudo segue como fala no app. */
    fun mostrar(context: Context, chave: String, titulo: String, texto: String, rota: String): Boolean {
        if (!podeNotificar(context)) return false
        garantirCanal(context)
        val abrir = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_CLEAR_TOP
            putExtra(MainActivity.EXTRA_ROTA, rota)
        }
        val pi = PendingIntent.getActivity(
            context, chave.hashCode(), abrir, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )
        // tela bloqueada: só o título genérico, sem valores (a versão completa aparece depois de desbloquear)
        val publica = NotificationCompat.Builder(context, CANAL)
            .setSmallIcon(R.drawable.ic_notificacao)
            .setContentTitle("Gastos do Casal")
            .setContentText("Novidade do treinador")
            .setContentIntent(pi)
            .setAutoCancel(true)
            .build()
        val n = NotificationCompat.Builder(context, CANAL)
            .setSmallIcon(R.drawable.ic_notificacao)
            .setVisibility(NotificationCompat.VISIBILITY_PRIVATE)
            .setPublicVersion(publica)
            .setContentTitle(titulo)
            .setContentText(texto.lineSequence().firstOrNull().orEmpty())
            .setStyle(NotificationCompat.BigTextStyle().bigText(texto))
            .setContentIntent(pi)
            .setAutoCancel(true)
            .setOnlyAlertOnce(true)
            .setPriority(NotificationCompat.PRIORITY_DEFAULT)
            .build()
        return try {
            NotificationManagerCompat.from(context).notify(chave, 0, n)
            true
        } catch (e: SecurityException) {
            false
        }
    }
}
