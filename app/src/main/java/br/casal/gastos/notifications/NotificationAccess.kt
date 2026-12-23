package br.casal.gastos.notifications

import android.content.ActivityNotFoundException
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.Settings
import androidx.core.app.NotificationManagerCompat

object NotificationAccess {
    fun isEnabled(context: Context): Boolean =
        NotificationManagerCompat.getEnabledListenerPackages(context).contains(context.packageName)

    /** Android 13+ trava essa permissão em app instalado fora da Play Store até liberar "configurações restritas". */
    val podeSerRestrita: Boolean get() = Build.VERSION.SDK_INT >= 33

    /** Abre a chave deste app (Android 11+), senão a lista de apps com acesso, senão os Ajustes gerais. */
    fun openSettings(context: Context) {
        val tentativas = buildList {
            if (Build.VERSION.SDK_INT >= 30) {
                add(
                    Intent(Settings.ACTION_NOTIFICATION_LISTENER_DETAIL_SETTINGS).putExtra(
                        Settings.EXTRA_NOTIFICATION_LISTENER_COMPONENT_NAME,
                        ComponentName(context, BankNotificationListener::class.java).flattenToString(),
                    ),
                )
            }
            add(Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS))
            add(Intent(Settings.ACTION_SETTINGS))
        }
        abrirPrimeira(context, tentativas)
    }

    /** Tela "Informações do app", onde fica "Permitir configurações restritas". */
    fun openAppInfo(context: Context) = abrirPrimeira(
        context,
        listOf(
            Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", context.packageName, null)),
            Intent(Settings.ACTION_SETTINGS),
        ),
    )

    /** Tela dos avisos que ESTE app mostra (lembretes do treinador). */
    fun openAvisosDoApp(context: Context) = abrirPrimeira(
        context,
        listOf(
            Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName),
            Intent(Settings.ACTION_SETTINGS),
        ),
    )

    /** Alguns aparelhos não têm todas as telas: tenta em ordem em vez de fechar o app. */
    private fun abrirPrimeira(context: Context, intents: List<Intent>) {
        for (i in intents) {
            try {
                context.startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                return
            } catch (e: ActivityNotFoundException) {
                continue
            } catch (e: SecurityException) {
                continue
            }
        }
    }
}
