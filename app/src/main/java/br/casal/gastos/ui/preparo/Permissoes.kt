package br.casal.gastos.ui.preparo

import android.Manifest
import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.notifications.NotificationAccess
import br.casal.gastos.ui.rememberContainer
import br.casal.gastos.ui.theme.Espaco

/**
 * Passo a passo para ler as notificações do banco. No Android 13+ explica o bloqueio "configurações restritas" (app
 * instalado fora da Play Store), que o sistema mostra sem dizer como resolver. Fecha sozinho quando a permissão chega.
 */
@Composable
fun DialogoAcessoBanco(onFechar: () -> Unit) {
    val context = LocalContext.current
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { if (NotificationAccess.isEnabled(context)) onFechar() }
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text("Ler avisos do banco") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
                Text("1. Abra a permissão e ligue a chave do Gastos do Casal.", style = MaterialTheme.typography.bodyMedium)
                Button(
                    onClick = { NotificationAccess.openSettings(context) }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
                    shape = MaterialTheme.shapes.medium,
                ) { Text("Abrir a permissão") }
                if (NotificationAccess.podeSerRestrita) {
                    Text(
                        "2. A chave está cinza ou apareceu \"configurações restritas\"? O Android trava essa permissão em apps " +
                            "instalados fora da Play Store. Para liberar, abra as informações do app, toque nos três pontos (⋮) " +
                            "no alto e em \"Permitir configurações restritas\". Em alguns celulares essa opção fica no fim da tela.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    OutlinedButton(
                        onClick = { NotificationAccess.openAppInfo(context) }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
                        shape = MaterialTheme.shapes.medium,
                    ) { Text("Abrir informações do app") }
                    Text("3. Volte aqui e repita o passo 1.", style = MaterialTheme.typography.bodyMedium)
                }
            }
        },
        confirmButton = { TextButton(onClick = onFechar) { Text("Fechar") } },
    )
}

private tailrec fun Context.activity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.activity()
    else -> null
}

/**
 * Pede para o app mostrar lembretes. Quando o Android já não mostra mais o pedido (recusado antes) ou os avisos foram
 * desligados no sistema, abre a tela de avisos do app. [onResposta] roda depois do pedido (relê o estado).
 */
@Composable
fun rememberPedirAvisos(onResposta: () -> Unit): () -> Unit {
    val context = LocalContext.current
    val prefs = rememberContainer().prefs
    val lancador = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { onResposta() }
    return {
        val activity = context.activity()
        val semPermissao = Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) !=
            android.content.pm.PackageManager.PERMISSION_GRANTED
        val aindaPergunta = !prefs.notificacaoPedida || (
            activity != null &&
                ActivityCompat.shouldShowRequestPermissionRationale(activity, Manifest.permission.POST_NOTIFICATIONS)
            )
        if (semPermissao && aindaPergunta) {
            prefs.notificacaoPedida = true
            lancador.launch(Manifest.permission.POST_NOTIFICATIONS)
        } else {
            NotificationAccess.openAvisosDoApp(context)
        }
    }
}
