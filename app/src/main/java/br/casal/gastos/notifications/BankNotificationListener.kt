package br.casal.gastos.notifications

import android.app.Notification
import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification
import br.casal.gastos.GastosApp
import br.casal.gastos.core.BankApps
import br.casal.gastos.core.BankNotification
import br.casal.gastos.core.NameQuality
import br.casal.gastos.core.NotificationParser
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch

class BankNotificationListener : NotificationListenerService() {

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    override fun onNotificationPosted(sbn: StatusBarNotification?) {
        if (sbn == null) return
        val container = (applicationContext as? GastosApp)?.container ?: return
        val prefs = container.prefs
        if (!prefs.captureEnabled) return

        val packageName = sbn.packageName ?: return
        if (BankApps.bankNameFor(packageName) == null) return

        val notification = sbn.notification ?: return
        if (notification.flags and Notification.FLAG_GROUP_SUMMARY != 0) return

        val extras = notification.extras ?: return
        val title = extras.getCharSequence(Notification.EXTRA_TITLE)?.toString().orEmpty()
        val text = (extras.getCharSequence(Notification.EXTRA_BIG_TEXT)
            ?: extras.getCharSequence(Notification.EXTRA_TEXT))?.toString().orEmpty()
        if (title.isBlank() && text.isBlank()) return

        val parsed = try {
            NotificationParser.parse(BankNotification(packageName, title, text, sbn.postTime))
        } catch (e: Exception) {
            null
        } ?: return

        val person = prefs.personName
        scope.launch {
            try {
                val raw = parsed.description
                val alias = try {
                    container.names.find(raw)?.takeIf { it.type == null || it.type == parsed.type }
                } catch (e: Exception) {
                    null
                }
                val description = alias?.displayName ?: NameQuality.prettify(raw)
                val category = alias?.category ?: parsed.category
                val needsName = alias == null && NameQuality.isStrange(raw)
                container.repository.addFromNotification(
                    TransactionEntity(
                        amountCents = parsed.amountCents,
                        type = parsed.type,
                        description = description,
                        category = category,
                        person = person,
                        bankName = parsed.bankName,
                        source = TxSource.NOTIFICATION,
                        status = TxStatus.PENDING_REVIEW,
                        occurredAtMillis = parsed.occurredAtMillis,
                        dedupKey = parsed.dedupKey,
                        rawName = raw,
                        needsName = needsName,
                    )
                )
            } catch (e: Exception) {
                // não registrar conteúdo da notificação (dado sensível)
            }
        }
    }

    override fun onDestroy() {
        scope.cancel()
        super.onDestroy()
    }
}
