package br.casal.gastos.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.viewModelScope
import br.casal.gastos.AppContainer
import br.casal.gastos.notifications.NotificationAccess
import br.casal.gastos.ui.containerViewModel
import kotlinx.coroutines.launch

class SettingsViewModel(private val container: AppContainer) : ViewModel() {
    private val prefs = container.prefs
    private val sync = container.sync

    val syncConfigured: Boolean get() = sync.isConfigured

    var personName by mutableStateOf(prefs.personName)
        private set
    var captureEnabled by mutableStateOf(prefs.captureEnabled)
        private set
    var householdCode by mutableStateOf(prefs.householdCode)
        private set
    var busy by mutableStateOf(false)
        private set
    var message by mutableStateOf<String?>(null)
        private set

    fun onPersonName(value: String) {
        personName = value
        if (value.isNotBlank()) prefs.personName = value.trim()
    }

    fun onCaptureEnabled(value: Boolean) {
        captureEnabled = value
        prefs.captureEnabled = value
    }

    fun createHousehold() {
        viewModelScope.launch {
            busy = true
            message = null
            try {
                householdCode = sync.createHousehold()
            } catch (e: Exception) {
                message = "Não foi possível criar a casa. Verifique a internet e tente de novo."
            }
            busy = false
        }
    }

    fun joinHousehold(code: String) {
        viewModelScope.launch {
            busy = true
            message = null
            try {
                if (sync.joinHousehold(code.trim().uppercase())) {
                    householdCode = prefs.householdCode
                } else {
                    message = "Código não encontrado."
                }
            } catch (e: Exception) {
                message = "Não foi possível entrar. Verifique a internet e tente de novo."
            }
            busy = false
        }
    }
}

@Composable
fun SettingsScreen(onOpenMascot: () -> Unit = {}, onOpenRotina: () -> Unit = {}) {
    val vm = containerViewModel { SettingsViewModel(it) }
    val context = LocalContext.current

    var accessEnabled by remember { mutableStateOf(NotificationAccess.isEnabled(context)) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        accessEnabled = NotificationAccess.isEnabled(context)
    }
    var showJoin by remember { mutableStateOf(false) }

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        Text("Ajustes", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.SemiBold)

        SectionCard("Quem usa este celular") {
            OutlinedTextField(
                value = vm.personName,
                onValueChange = vm::onPersonName,
                label = { Text("Seu nome") },
                singleLine = true,
                modifier = Modifier.fillMaxWidth(),
            )
        }

        SectionCard("Mascote") {
            Text("Escolha o mascote que acompanha você no Resumo.")
            OutlinedButton(onClick = onOpenMascot) { Text("Mascote") }
        }

        SectionCard("Minha rotina") {
            Text("Minha rotina — horários de trabalho, lazer, refeições e casa. O cenário do mascote muda junto.")
            OutlinedButton(onClick = onOpenRotina) { Text("Minha rotina") }
        }

        SectionCard("Notificações dos bancos") {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text("Ler notificações dos bancos", Modifier.weight(1f))
                Switch(checked = vm.captureEnabled, onCheckedChange = vm::onCaptureEnabled)
            }
            HorizontalDivider()
            Text(
                if (accessEnabled) "Permissão concedida." else "Permissão de acesso às notificações não concedida.",
                style = MaterialTheme.typography.bodyMedium,
                color = if (accessEnabled) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.error,
            )
            if (!accessEnabled) {
                Button(onClick = { NotificationAccess.openSettings(context) }) { Text("Dar permissão") }
            }
        }

        SectionCard("Casal") {
            if (!vm.syncConfigured) {
                Text("Sincronização desligada: falta configurar o Firebase (veja o README)")
            } else if (vm.householdCode == null) {
                Text("Crie uma casa e passe o código para sua esposa, ou entre com o código que ela criou.")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = vm::createHousehold, enabled = !vm.busy) { Text("Criar casa") }
                    OutlinedButton(onClick = { showJoin = true }, enabled = !vm.busy) { Text("Entrar com código") }
                }
            } else {
                Text("Código da casa:")
                Text(
                    vm.householdCode.orEmpty(),
                    style = MaterialTheme.typography.headlineMedium,
                    fontWeight = FontWeight.Bold,
                    color = MaterialTheme.colorScheme.primary,
                )
                Text(
                    "Digite este código no outro celular para compartilhar os lançamentos.",
                    style = MaterialTheme.typography.bodySmall,
                )
            }
            vm.message?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        }

        SectionCard("Bancos") {
            Text("Os gastos entram pelas notificações dos apps dos bancos e por lançamento manual, sem nenhum custo. Importar extratos OFX/CSV está nos próximos passos.")
        }
    }

    if (showJoin) {
        var code by remember { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { showJoin = false },
            title = { Text("Entrar com código") },
            text = {
                OutlinedTextField(
                    value = code,
                    onValueChange = { code = it.uppercase().take(6) },
                    label = { Text("Código de 6 caracteres") },
                    singleLine = true,
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        vm.joinHousehold(code)
                        showJoin = false
                    },
                    enabled = code.length == 6,
                ) { Text("Entrar") }
            },
            dismissButton = { TextButton(onClick = { showJoin = false }) { Text("Cancelar") } },
        )
    }
}

@Composable
private fun SectionCard(title: String, content: @Composable () -> Unit) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
            content()
        }
    }
}
