package br.casal.gastos.notifications

import android.app.Notification
import android.content.ComponentName
import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification
import android.util.Log
import br.casal.gastos.GastosApp
import br.casal.gastos.core.AvisoDePix
import br.casal.gastos.core.BankApps
import br.casal.gastos.core.BankNotification
import br.casal.gastos.core.NameQuality
import br.casal.gastos.core.NotificationParser
import br.casal.gastos.core.RecentNotificationFilter
import br.casal.gastos.core.Repost
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch

class BankNotificationListener : NotificationListenerService() {

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    companion object {
        private const val TAG = "BankNotifListener"

        private val CONVERSAS = setOf(
            Notification.CATEGORY_MESSAGE, Notification.CATEGORY_EMAIL, Notification.CATEGORY_SOCIAL, Notification.CATEGORY_CALL,
        )
        private val APPS_DE_CONVERSA = setOf(
            "com.whatsapp", "com.whatsapp.w4b", "org.telegram.messenger", "com.google.android.apps.messaging",
            "com.samsung.android.messaging", "com.google.android.gm", "com.facebook.orca", "com.instagram.android",
        )

        /** Na varredura inicial só entram notificações recentes (evita ressuscitar lançamentos apagados). */
        private const val SCAN_MAX_AGE_MILLIS = 2 * 60 * 60_000L

        // Memória de reposts da mesma notificação (sbn.key + hash do texto), compartilhada entre
        // instâncias do serviço (o Android recria o serviço ao religar). Só guarda hash, nunca o texto.
        private val recent = RecentNotificationFilter()
    }

    override fun onNotificationPosted(sbn: StatusBarNotification?) {
        process(sbn)
    }

    /** Ao conectar/religar, varre uma vez o que já está na barra (perdido enquanto o serviço estava fora). */
    override fun onListenerConnected() {
        super.onListenerConnected()
        EstadoLeitor.conectado.value = true
        try {
            val atuais = activeNotifications ?: return
            val agora = System.currentTimeMillis()
            for (sbn in atuais) {
                if (agora - sbn.postTime > SCAN_MAX_AGE_MILLIS) continue
                process(sbn)
            }
        } catch (e: Exception) {
            Log.w(TAG, "falha na varredura inicial: ${e.javaClass.simpleName}")
        }
    }

    override fun onListenerDisconnected() {
        EstadoLeitor.conectado.value = false
        try {
            requestRebind(ComponentName(this, BankNotificationListener::class.java))
        } catch (e: Exception) {
            Log.w(TAG, "falha ao pedir rebind: ${e.javaClass.simpleName}")
        }
        super.onListenerDisconnected()
    }

    private fun process(sbn: StatusBarNotification?) {
        if (sbn == null) return
        val container = (applicationContext as? GastosApp)?.container ?: return
        val prefs = container.prefs
        if (!prefs.captureEnabled) return

        val packageName = sbn.packageName ?: return
        val app = applicationContext
        val banco = BankApps.bankNameFor(packageName)
        if (banco == null) {
            anotarAppForaDaLista(sbn, packageName)
            return
        }
        fun ignorado(motivo: MotivoIgnorado) = RegistroIgnorados.anotar(app, Ignorado(sbn.postTime, banco, motivo))

        val notification = sbn.notification ?: return
        if (notification.flags and Notification.FLAG_GROUP_SUMMARY != 0) return

        val extras = notification.extras ?: return
        val title = extras.getCharSequence(Notification.EXTRA_TITLE)?.toString().orEmpty()
        val text = (extras.getCharSequence(Notification.EXTRA_BIG_TEXT)
            ?: extras.getCharSequence(Notification.EXTRA_TEXT))?.toString().orEmpty()
        EstadoLeitor.anotarAviso(app, sbn.postTime, banco)
        if (title.isBlank() && text.isBlank()) {
            ignorado(MotivoIgnorado.SEM_VALOR)
            return
        }

        // Mesma notificação reapostada/atualizada (ou já vista na varredura): descarta antes do parser.
        when (recent.avaliar(sbn.key.orEmpty(), title, text, System.currentTimeMillis(), sbn.postTime)) {
            Repost.MESMO_AVISO -> return
            Repost.REPOSTADO -> {
                ignorado(MotivoIgnorado.REPETIDO)
                return
            }
            Repost.NOVO -> Unit
        }

        val parsed = try {
            NotificationParser.parse(BankNotification(packageName, title, text, sbn.postTime))
        } catch (e: Exception) {
            Log.w(TAG, "falha ao interpretar notificação: ${e.javaClass.simpleName}")
            ignorado(MotivoIgnorado.ERRO)
            return
        }
        if (parsed == null) {
            ignorado(if (AvisoDePix.semValor(title, text)) MotivoIgnorado.SEM_VALOR else MotivoIgnorado.NAO_RECONHECIDO)
            return
        }

        val person = prefs.personName
        scope.launch {
            try {
                val lembrado = container.nomes.buscar(parsed.description, parsed.type)
                container.repository.addFromNotification(
                    TransactionEntity(
                        amountCents = parsed.amountCents,
                        type = parsed.type,
                        description = lembrado?.nome ?: NameQuality.prettify(parsed.description),
                        category = lembrado?.categoria ?: parsed.category,
                        person = person,
                        bankName = parsed.bankName,
                        source = TxSource.NOTIFICATION,
                        status = TxStatus.PENDING_REVIEW,
                        occurredAtMillis = parsed.occurredAtMillis,
                        dedupKey = parsed.dedupKey,
                        nomeOriginal = parsed.description,
                    )
                )
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                // só a classe da exceção: nada de conteúdo da notificação (dado sensível)
                Log.w(TAG, "falha ao salvar lançamento: ${e.javaClass.simpleName}")
                ignorado(MotivoIgnorado.ERRO)
            }
        }
    }

    /**
     * App que não está em [BankApps] mostrou um aviso de Pix com valor: anota só o nome do app, para dar para
     * descobrir um banco que falta na lista. Conversas (WhatsApp, SMS, e-mail) ficam de fora.
     */
    private fun anotarAppForaDaLista(sbn: StatusBarNotification, packageName: String) {
        if (packageName == applicationContext.packageName) return
        val n = sbn.notification ?: return
        if (n.flags and Notification.FLAG_GROUP_SUMMARY != 0) return
        if (n.category in CONVERSAS || packageName in APPS_DE_CONVERSA) return
        val extras = n.extras ?: return
        if (extras.containsKey(Notification.EXTRA_MESSAGES)) return
        val title = extras.getCharSequence(Notification.EXTRA_TITLE)?.toString().orEmpty()
        val text = extras.getCharSequence(Notification.EXTRA_TEXT)?.toString().orEmpty()
        if (!AvisoDePix.temPixComValor(title, text)) return
        val nome = try {
            packageManager.getApplicationLabel(packageManager.getApplicationInfo(packageName, 0)).toString()
        } catch (e: Exception) {
            packageName // Android 11+ pode esconder o nome de outros apps
        }
        RegistroIgnorados.anotar(applicationContext, Ignorado(sbn.postTime, nome, MotivoIgnorado.APP_FORA_DA_LISTA))
    }

    override fun onDestroy() {
        EstadoLeitor.conectado.value = false
        scope.cancel()
        super.onDestroy()
    }
}
