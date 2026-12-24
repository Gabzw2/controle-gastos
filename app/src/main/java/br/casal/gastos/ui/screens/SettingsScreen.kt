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
import androidx.compose.runtime.LaunchedEffect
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
import br.casal.gastos.sync.RemoveResult
import br.casal.gastos.sync.SyncState
import br.casal.gastos.sync.textoSituacao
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

    /** ok / sem conexão / erro / desligado / fora da casa. */
    val syncState: StateFlow<SyncState> get() = sync.state

    val pendentes: StateFlow<Int> get() = sync.pendentes
    val recusados: StateFlow<Int> get() = sync.recusados

    /** Celulares na casa; null = ainda não deu para saber. */
    var celulares by mutableStateOf<Int?>(null)
        private set

    /** Criar ([codigo] nulo) ou entrar, esperando a resposta sobre o que já está no celular. */
    data class PedidoCasa(val codigo: String?)

    var pedidoHistorico by mutableStateOf<PedidoCasa?>(null)
        private set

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

    fun atualizarCelulares() {
        viewModelScope.launch { celulares = sync.celularesNaCasa() }
    }

    fun createHousehold() = prepararCasa(PedidoCasa(null))

    fun joinHousehold(code: String) = prepararCasa(PedidoCasa(code))

    /** Com algo já lançado aqui, pergunta antes se isso vai para a casa. */
    private fun prepararCasa(pedido: PedidoCasa) {
        viewModelScope.launch {
            busy = true
            val tem = try {
                sync.temHistorico()
            } catch (e: Exception) {
                true // na dúvida, pergunta
            }
            if (tem) {
                busy = false
                pedidoHistorico = pedido
            } else {
                executar(pedido, enviarHistorico = true)
            }
        }
    }

    fun cancelarPedido() {
        pedidoHistorico = null
    }

    fun responderHistorico(enviar: Boolean) {
        val pedido = pedidoHistorico ?: return
        pedidoHistorico = null
        viewModelScope.launch { executar(pedido, enviar) }
    }

    private suspend fun executar(pedido: PedidoCasa, enviarHistorico: Boolean) {
        busy = true
        message = null
        val codigo = pedido.codigo
        if (codigo == null) criar(enviarHistorico) else entrar(codigo, enviarHistorico)
    }

    private suspend fun criar(enviarHistorico: Boolean) {
        try {
            sync.createHousehold(enviarHistorico)
        } catch (e: Exception) {
            message = "Não foi possível criar a casa. Verifique a internet e tente de novo."
        } finally {
            householdCode = prefs.householdCode
            inviteCode = convitePrefs()
            busy = false
        }
    }

    fun removeOtherPhone() {
        viewModelScope.launch {
            busy = true
            message = null
            try {
                when (sync.removeOtherPhone()) {
                    RemoveResult.OK -> {
                        celulares = 1
                        message = if (prefs.inviteCode != null) {
                            "Pronto. Digite o código abaixo no celular novo."
                        } else {
                            "O outro celular saiu. Toque em \"Gerar código\" para conectar o novo."
                        }
                    }
                    RemoveResult.SEM_OUTRO -> {
                        celulares = 1
                        message = "Não há outro celular nesta casa."
                    }
                    RemoveResult.RECUSADO -> message =
                        "A nuvem recusou. Publique de novo o docs/firestore.rules no console do Firebase e tente outra vez."
                    RemoveResult.SEM_CONEXAO -> message = "Sem conexão. Para trocar de celular é preciso internet."
                    RemoveResult.ERRO -> message = "Não foi possível remover agora. Tente de novo em instantes."
                }
            } finally {
                inviteCode = convitePrefs()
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

    private suspend fun entrar(code: String, enviarHistorico: Boolean) {
        try {
            when (sync.joinHousehold(code, enviarHistorico)) {
                JoinResult.OK -> Unit
                JoinResult.CODIGO_INVALIDO -> message = "Código inválido: são 10 letras e números."
                JoinResult.NAO_ENCONTRADO -> message = "Código não encontrado."
                JoinResult.EXPIRADO -> message = "Esse código expirou. Peça um novo no outro celular."
                JoinResult.JA_USADO -> message = "Esse código já foi usado. Peça um novo no outro celular."
                JoinResult.RECUSADO -> message =
                    "Não foi possível entrar: o código não vale mais ou a casa já tem dois celulares. Se você trocou " +
                        "de celular, abra no outro Ajustes > Conectar os dois celulares > \"Trocar ou remover o outro " +
                        "celular\" (se não aparecer, atualize o app lá). Ele mostra um código novo."
                JoinResult.SEM_CONEXAO -> message = "Sem conexão. Verifique a internet e tente de novo."
                JoinResult.ERRO -> message = "Não foi possível entrar. Tente de novo em instantes."
                JoinResult.DESLIGADO -> message = "Sincronização desligada neste aparelho."
            }
        } catch (e: Exception) {
            message = "Não foi possível entrar. Verifique a internet e tente de novo."
        } finally {
            householdCode = prefs.householdCode
            inviteCode = convitePrefs()
            busy = false
        }
    }

    fun leaveHousehold() {
        viewModelScope.launch {
            busy = true
            message = null
            try {
                when (sync.leaveHousehold()) {
                    LeaveResult.OK -> celulares = null
                    LeaveResult.SEM_CONEXAO -> message = "Sem conexão. Para sair da casa é preciso internet."
                    LeaveResult.ERRO -> message = "Não foi possível sair da casa. Tente de novo em instantes."
                }
            } catch (e: Exception) {
                message = "Não foi possível sair da casa. Verifique a internet e tente de novo."
            } finally {
                householdCode = prefs.householdCode
                inviteCode = convitePrefs()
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
    val pendentes by vm.pendentes.collectAsState()
    val recusados by vm.recusados.collectAsState()
    var showRemove by rememberSaveable { mutableStateOf(false) }
    val fora = syncState == SyncState.FORA_DA_CASA
    LaunchedEffect(vm.householdCode, syncState == SyncState.OK) { vm.atualizarCelulares() }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { vm.atualizarCelulares() }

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
            } else if (fora) {
                Text(
                    "Este celular não está mais na casa.",
                    fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.error,
                )
                Text(
                    "Pode ser que o outro celular tenha removido este, ou que as regras do Firebase tenham mudado. " +
                        "Nada do que está aqui foi apagado. Você pode entrar de novo com um código ou criar outra casa.",
                )
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = vm::createHousehold, enabled = !vm.busy) { Text("Criar casa") }
                    OutlinedButton(onClick = { showJoin = true }, enabled = !vm.busy) { Text("Entrar com código") }
                }
                TextButton(onClick = { showLeave = true }, enabled = !vm.busy) { Text("Sair da casa") }
            } else {
                Text("Casa conectada.", fontWeight = FontWeight.SemiBold)
                Text(
                    textoSituacao(syncState, pendentes),
                    style = MaterialTheme.typography.bodyMedium,
                    color = if (syncState == SyncState.ERRO) MaterialTheme.colorScheme.error
                    else MaterialTheme.colorScheme.onSurfaceVariant,
                )
                if (recusados > 0) {
                    Text(
                        (if (recusados == 1) "A nuvem recusou 1 lançamento. Ele continua salvo neste aparelho. "
                        else "A nuvem recusou $recusados lançamentos. Eles continuam salvos neste aparelho. ") +
                            "Atualize o app nos dois celulares e publique de novo o docs/firestore.rules no console do Firebase.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.error,
                    )
                }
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
                if (vm.celulares == 1) {
                    Text("Por enquanto só este celular está na casa.", style = MaterialTheme.typography.bodySmall)
                } else {
                    TextButton(onClick = { showRemove = true }, enabled = !vm.busy) {
                        Text("Trocar ou remover o outro celular")
                    }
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
            } else {
                SituacaoLeitor()
            }
            HorizontalDivider()
            SecaoAvisosIgnorados()
        }

        SectionCard("Planejar e lembretes") {
            SecaoTreinadorAjustes(casaConectada = vm.syncConfigured && vm.householdCode != null && !fora, onAbrirTreinador = onOpenTreinador)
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
                        "aparelho. Para voltar é preciso um novo código." + if (fora) "" else " Precisa de internet."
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

    if (showRemove) {
        AlertDialog(
            onDismissRequest = { showRemove = false },
            title = { Text("Trocar o outro celular?") },
            text = {
                Text(
                    "Use quando o outro celular foi trocado, perdido ou reinstalado. Ele deixa de ver e de enviar os " +
                        "lançamentos da casa; o que já está nele continua lá. Depois aparece um código novo para o " +
                        "celular que vai entrar. Precisa de internet."
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        vm.removeOtherPhone()
                        showRemove = false
                    },
                ) { Text("Remover o outro") }
            },
            dismissButton = { TextButton(onClick = { showRemove = false }) { Text("Cancelar") } },
        )
    }

    if (vm.pedidoHistorico != null) {
        AlertDialog(
            onDismissRequest = vm::cancelarPedido,
            title = { Text("Enviar também o que já está neste celular?") },
            text = {
                Text(
                    "\"Enviar tudo\" leva seus lançamentos e planos para a casa, e o casal passa a ver. " +
                        "\"Começar do zero na casa\" não apaga nada: o que já existe fica só neste aparelho."
                )
            },
            confirmButton = { TextButton(onClick = { vm.responderHistorico(true) }) { Text("Enviar tudo") } },
            dismissButton = {
                TextButton(onClick = { vm.responderHistorico(false) }) { Text("Começar do zero na casa") }
            },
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
