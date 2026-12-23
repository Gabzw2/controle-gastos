package br.casal.gastos.ui.treinador

import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Info
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ModalBottomSheet
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberModalBottomSheetState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.ui.rememberContainer
import br.casal.gastos.ui.screens.EstadoVazio
import br.casal.gastos.ui.theme.Espaco

/**
 * Check-in diário (10 segundos): "Lançou tudo de hoje?" com a contagem da fila, se foi dia sem gasto e o valor de amanhã;
 * um botão. Depois do PRIMEIRO check-in, no Android 13+, pede a permissão de notificação uma vez, com explicação.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CheckinSheet(vm: TreinadorViewModel, pendentesRevisao: Int, onFechar: () -> Unit, onAbrirRevisao: () -> Unit) {
    val painel by vm.painel.collectAsStateWithLifecycle()
    val mes by vm.mesBruto.collectAsStateWithLifecycle()
    val estado = rememberModalBottomSheetState(skipPartiallyExpanded = true)
    var semGasto by rememberSaveable { mutableStateOf(false) }
    var pedirPermissao by rememberSaveable { mutableStateOf(false) }
    val prefs = rememberContainer().prefs
    val context = LocalContext.current
    val lancador = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { onFechar() }

    if (pedirPermissao) {
        AlertDialog(
            onDismissRequest = { pedirPermissao = false; onFechar() },
            title = { Text("Posso te avisar?") },
            text = {
                Text(
                    "Eu mando o resumo de domingo e lembro das contas um dia antes de vencer. Nada de cobrança: " +
                        "se preferir, tudo continua aparecendo só aqui no app.",
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    pedirPermissao = false
                    if (Build.VERSION.SDK_INT >= 33) lancador.launch(Manifest.permission.POST_NOTIFICATIONS) else onFechar()
                }) { Text("Pode avisar") }
            },
            dismissButton = { TextButton(onClick = { pedirPermissao = false; onFechar() }) { Text("Agora não") } },
        )
        return
    }

    ModalBottomSheet(onDismissRequest = onFechar, sheetState = estado) {
        Column(
            Modifier.fillMaxWidth().padding(horizontal = Espaco.l).padding(bottom = Espaco.xl).navigationBarsPadding(),
            verticalArrangement = Arrangement.spacedBy(Espaco.m),
        ) {
            Text("Lançou tudo de hoje?", style = MaterialTheme.typography.titleLarge)
            if (pendentesRevisao > 0) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        if (pendentesRevisao == 1) "1 lançamento esperando em \"A revisar\"" else "$pendentesRevisao lançamentos esperando em \"A revisar\"",
                        Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium,
                        maxLines = 2, overflow = TextOverflow.Ellipsis,
                    )
                    TextButton(onClick = { onFechar(); onAbrirRevisao() }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Revisar") }
                }
            } else {
                Text("A fila \"A revisar\" está vazia ✨", style = MaterialTheme.typography.bodyMedium)
            }
            Row(
                Modifier.fillMaxWidth().heightIn(min = 48.dp)
                    .toggleable(value = semGasto, role = Role.Switch, onValueChange = { semGasto = it }),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text("Hoje foi dia sem gasto", Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
                Switch(checked = semGasto, onCheckedChange = null)
            }
            painel?.let { p ->
                val amanha = p.podeGastar.amanhaCents
                if (p.podeGastar.estado.name != "SEM_DADOS") {
                    Text(
                        if (amanha > 0) "Amanhã dá ${brl(amanha)} para o dia" else "Amanhã o combinado é o essencial, e tudo bem",
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                if (mes.gastosCents == 0L && p.sequencia.atual == 0) {
                    EstadoVazio(Icons.Filled.Info, "Primeiro check-in", "Um toque por dia já conta: a sequência sobe e o índice também.")
                }
            }
            Button(
                onClick = {
                    vm.registrarCheckin(if (semGasto) true else null)
                    val precisa = Build.VERSION.SDK_INT >= 33 && !prefs.notificacaoPedida &&
                        ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED
                    if (precisa) {
                        prefs.notificacaoPedida = true
                        pedirPermissao = true
                    } else {
                        onFechar()
                    }
                },
                modifier = Modifier.fillMaxWidth().height(52.dp),
                shape = MaterialTheme.shapes.medium,
            ) {
                androidx.compose.material3.Icon(Icons.Filled.Check, contentDescription = null)
                Text("  Tudo certo por hoje")
            }
        }
    }
}
