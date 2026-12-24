package br.casal.gastos.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.notifications.EstadoLeitor
import br.casal.gastos.notifications.MotivoIgnorado
import br.casal.gastos.notifications.NotificationAccess
import br.casal.gastos.notifications.RegistroIgnorados
import br.casal.gastos.ui.PtBR
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

private val HoraFmt = DateTimeFormatter.ofPattern("dd/MM 'às' HH:mm", PtBR)

/** Para os Ajustes: se o leitor está recebendo avisos agora e qual foi o último. */
@Composable
fun SituacaoLeitor() {
    val contexto = LocalContext.current
    val ligado by EstadoLeitor.conectado.collectAsState()
    var ultimo by remember { mutableStateOf(EstadoLeitor.ultimoAviso(contexto)) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { ultimo = EstadoLeitor.ultimoAviso(contexto) }
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(
            if (ligado) "O leitor está ligado agora." else "O leitor está parado.",
            style = MaterialTheme.typography.bodyMedium,
            color = if (ligado) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.error,
        )
        if (!ligado) {
            Text(
                "Toque em Religar. Se continuar parado, desligue e ligue de novo a permissão deste app.",
                style = MaterialTheme.typography.bodySmall,
            )
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                TextButton(onClick = { EstadoLeitor.religar(contexto) }) { Text("Religar") }
                TextButton(onClick = { NotificationAccess.openSettings(contexto) }) { Text("Abrir a permissão") }
            }
        }
        Text(
            ultimo?.let { (quando, banco) ->
                "Último aviso de banco visto: $banco, " +
                    Instant.ofEpochMilli(quando).atZone(ZoneId.systemDefault()).format(HoraFmt) + "."
            } ?: "Nenhum aviso de banco visto ainda.",
            style = MaterialTheme.typography.bodyMedium,
        )
    }
}

/** Para os Ajustes: quais avisos de banco não viraram lançamento, e por quê. */
@Composable
fun SecaoAvisosIgnorados(modifier: Modifier = Modifier) {
    val contexto = LocalContext.current
    var aberta by rememberSaveable { mutableStateOf(false) }
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("Avisos que não entraram", style = MaterialTheme.typography.titleMedium)
        Text(
            "Só o banco ou app, a hora e o motivo, guardados neste celular. O texto do aviso não é guardado.",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        TextButton(onClick = { aberta = !aberta }) { Text(if (aberta) "Esconder" else "Ver") }
        if (aberta) {
            val lista = remember { RegistroIgnorados.listar(contexto) }
            if (lista.isEmpty()) Text("Nenhum por enquanto.", style = MaterialTheme.typography.bodyMedium)
            lista.forEach { a ->
                val motivo = when (a.motivo) {
                    MotivoIgnorado.NAO_RECONHECIDO -> "não reconheci como gasto ou ganho"
                    MotivoIgnorado.REPETIDO -> "repetido"
                    MotivoIgnorado.SEM_VALOR -> "o banco não mostrou o valor no aviso"
                    MotivoIgnorado.APP_FORA_DA_LISTA -> "Pix de um app que ainda não leio"
                    MotivoIgnorado.ERRO -> "deu erro ao ler ou salvar"
                }
                val hora = Instant.ofEpochMilli(a.quandoMillis).atZone(ZoneId.systemDefault()).format(HoraFmt)
                Text("$hora · ${a.banco} · $motivo", style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}
