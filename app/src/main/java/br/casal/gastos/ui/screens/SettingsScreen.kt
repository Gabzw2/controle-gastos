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
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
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
import br.casal.gastos.sync.Codigos
import br.casal.gastos.sync.JoinResult
import br.casal.gastos.sync.LeaveResult
import br.casal.gastos.sync.SyncState
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.preparo.DialogoAcessoBanco
import br.casal.gastos.ui.treinador.SecaoTreinadorAjustes
import br.casal.gastos.update.SecaoAtualizacao
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

class SettingsViewModel(private val container: AppContainer) : ViewModel() {
    private val prefs = container.prefs
    private val sync = container.sync

    val syncConfigured: Boolean get() = sync.isConfigured

    /** ok / sem conexão / erro / desligado. */
    val syncState: StateFlow<SyncState> get() = sync.state

    var personName by mutableStateOf(prefs.personName)
        private set
    var captureEnabled by mutableStateOf(prefs.captureEnabled)
        private set
    var householdCode by mutableStateOf(prefs.householdCode)
        private set

    /** Convite ainda válido (10 caracteres, 24 h, uso único) ou null. */
    var inviteCode by mutableStateOf(convitePrefs())
        private set
    var busy by mutableStateOf(false)
        private set
    var message by mutableStateOf<String?>(null)
        private set

    private fun convitePrefs(): String? {
        val c = prefs.inviteCode ?: return null
        return if (Codigos.expirou(prefs.inviteExpiresAtMillis, System.currentTimeMillis())) null else c
    }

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
                sync.createHousehold()
                householdCode = prefs.householdCode
                inviteCode = convitePrefs()
            } catch (e: Exception) {
                message = "Não foi possível criar a casa. Verifique a internet e tente de novo."
            } finally {
                busy = false
            }
        }
    }

    fun newInvite() {
        viewModelScope.launch {
            busy = true
            message = null
            try {
                sync.generateInvite()
                inviteCode = convitePrefs()
            } catch (e: Exception) {
                message = "Não foi possível gerar o código. Verifique a internet e tente de novo."
            } finally {
                busy = false
            }
        }
    }

    fun joinHousehold(code: String) {
        viewModelScope.launch {
            busy = true
            message = null
            try {
                when (sync.joinHousehold(code)) {
                    JoinResult.OK -> {
                        householdCode = prefs.householdCode
                        inviteCode = convitePrefs()
                    }
                    JoinResult.CODIGO_INVALIDO -> message = "Código inválido: são 10 letras e números."
                    JoinResult.NAO_ENCONTRADO -> message = "Código não encontrado."
                    JoinResult.EXPIRADO -> message = "Esse código expirou. Peça um novo no outro celular."
                    JoinResult.JA_USADO -> message = "Esse código já foi usado. Peça um novo no outro celular."
                    JoinResult.RECUSADO -> message = "Não foi possível entrar: o código não vale mais ou a casa já está completa."
                    JoinResult.SEM_CONEXAO -> message = "Sem conexão. Verifique a internet e tente de novo."
                    JoinResult.ERRO -> message = "Não foi possível entrar. Tente de novo em instantes."
                    JoinResult.DESLIGADO -> message = "Sincronização desligada neste aparelho."
                }
            } catch (e: Exception) {
                message = "Não foi possível entrar. Verifique a internet e tente de novo."
            } finally {
                busy = false
            }
        }
    }

    fun leaveHousehold() {
        viewModelScope.launch {
            busy = true
            message = null
            try {
                when (sync.leaveHousehold()) {
                    LeaveResult.OK -> {
                        householdCode = prefs.householdCode
                        inviteCode = convitePrefs()
                    }
                    LeaveResult.SEM_CONEXAO -> message = "Sem conexão. Para sair da casa é preciso internet."
                    LeaveResult.ERRO -> message = "Não foi possível sair da casa. Tente de novo em instantes."
                }
            } catch (e: Exception) {
                message = "Não foi possível sair da casa. Verifique a internet e tente de novo."
            } finally {
                busy = false
            }
        }
    }
}

@Composable
fun SettingsScreen(onOpenMascot: () -> Unit = {}, onOpenRotina: () -> Unit = {}, onOpenTreinador: () -> Unit = {}) {
    val vm = containerViewModel { SettingsViewModel(it) }
    val context = LocalContext.current

    var accessEnabled by remember { mutableStateOf(NotificationAccess.isEnabled(context)) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        accessEnabled = NotificationAccess.isEnabled(context)
    }
    var showJoin by rememberSaveable { mutableStateOf(false) }
    var showLeave by rememberSaveable { mutableStateOf(false) }
    var explicarAcesso by rememberSaveable { mutableStateOf(false) }
    if (explicarAcesso) DialogoAcessoBanco(onFechar = { explicarAcesso = false; accessEnabled = NotificationAccess.isEnabled(context) })
    val syncState by vm.syncState.collectAsState()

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

        SectionCard("Conectar os dois celulares") {
            if (!vm.syncConfigured) {
                Text("Sincronização desligada: falta configurar o Firebase (veja o README)")
            } else if (vm.householdCode == null) {
                Text("Num celular, toque em \"Criar casa\". No outro, em \"Entrar com código\" e digite o código que apareceu.")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = vm::createHousehold, enabled = !vm.busy) { Text("Criar casa") }
                    OutlinedButton(onClick = { showJoin = true }, enabled = !vm.busy) { Text("Entrar com código") }
                }
            } else {
                Text("Casa conectada.", fontWeight = FontWeight.SemiBold)
                Text(
                    when (syncState) {
                        SyncState.OK -> "Sincronizado."
                        SyncState.CONECTANDO -> "Conectando..."
                        SyncState.SEM_CONEXAO -> "Sem conexão: o que você lançar fica salvo e sobe quando a internet voltar."
                        SyncState.ERRO -> "Erro ao sincronizar. O app tenta de novo sozinho."
                        SyncState.DESLIGADO -> "Sincronização desligada."
                    },
                    style = MaterialTheme.typography.bodyMedium,
                    color = if (syncState == SyncState.ERRO) MaterialTheme.colorScheme.error
                    else MaterialTheme.colorScheme.onSurfaceVariant,
                )
                HorizontalDivider()
                val convite = vm.inviteCode
                if (convite != null) {
                    Text("Código para o outro celular:")
                    Text(
                        Codigos.formatarConvite(convite),
                        style = MaterialTheme.typography.headlineMedium,
                        fontWeight = FontWeight.Bold,
                        color = MaterialTheme.colorScheme.primary,
                    )
                    Text(
                        "Vale por 24 horas e só funciona uma vez. Digite no outro celular em \"Entrar com código\".",
                        style = MaterialTheme.typography.bodySmall,
                    )
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = vm::newInvite, enabled = !vm.busy) {
                        Text(if (convite == null) "Gerar código" else "Gerar novo código")
                    }
                    TextButton(onClick = { showLeave = true }, enabled = !vm.busy) { Text("Sair da casa") }
                }
            }
            vm.message?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        }

        SectionCard("Ler avisos do banco") {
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
                Button(onClick = { explicarAcesso = true }) { Text("Dar permissão") }
            }
        }

        SectionCard("Planejar e lembretes") {
            SecaoTreinadorAjustes(casaConectada = vm.syncConfigured && vm.householdCode != null, onAbrirTreinador = onOpenTreinador)
        }

        SectionCard("Mascote") {
            Text("Escolha o mascote que acompanha você no Resumo.")
            OutlinedButton(onClick = onOpenMascot) { Text("Mascote") }
        }

        SectionCard("Minha rotina") {
            Text("Minha rotina — horários de trabalho, lazer, refeições e casa. O cenário do mascote muda junto.")
            OutlinedButton(onClick = onOpenRotina) { Text("Minha rotina") }
        }

        SectionCard("Bancos") {
            Text("Os gastos entram pelas notificações dos apps dos bancos e por lançamento manual, sem nenhum custo. Importar extratos OFX/CSV está nos próximos passos.")
        }

        SectionCard("Atualizações") {
            SecaoAtualizacao()
        }
    }

    if (showJoin) {
        var code by rememberSaveable { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { showJoin = false },
            title = { Text("Entrar com código") },
            text = {
                OutlinedTextField(
                    value = code,
                    onValueChange = { code = it.uppercase().filter { c -> c.isLetterOrDigit() || c == '-' }.take(11) },
                    label = { Text("Código de 10 caracteres") },
                    singleLine = true,
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        vm.joinHousehold(code)
                        showJoin = false
                    },
                    enabled = Codigos.normalizarConvite(code) != null,
                ) { Text("Entrar") }
            },
            dismissButton = { TextButton(onClick = { showJoin = false }) { Text("Cancelar") } },
        )
    }

    if (showLeave) {
        AlertDialog(
            onDismissRequest = { showLeave = false },
            title = { Text("Sair da casa?") },
            text = {
                Text(
                    "Este celular deixa de sincronizar com o casal. Os lançamentos que já estão aqui continuam no " +
                        "aparelho. Para voltar é preciso um novo código. Precisa de internet."
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        vm.leaveHousehold()
                        showLeave = false
                    },
                ) { Text("Sair da casa") }
            },
            dismissButton = { TextButton(onClick = { showLeave = false }) { Text("Cancelar") } },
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
