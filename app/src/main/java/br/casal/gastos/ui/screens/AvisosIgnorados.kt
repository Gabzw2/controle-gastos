package br.casal.gastos.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import br.casal.gastos.notifications.MotivoIgnorado
import br.casal.gastos.notifications.RegistroIgnorados
import br.casal.gastos.ui.PtBR
import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter

private val HoraFmt = DateTimeFormatter.ofPattern("dd/MM 'às' HH:mm", PtBR)

/** Para os Ajustes: quais avisos de banco não viraram lançamento, e por quê. */
@Composable
fun SecaoAvisosIgnorados(modifier: Modifier = Modifier) {
    val contexto = LocalContext.current
    var aberta by rememberSaveable { mutableStateOf(false) }
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text("Avisos que não entraram", style = MaterialTheme.typography.titleMedium)
        Text(
            "Só o banco, a hora e o motivo, guardados neste celular. O texto do aviso não é guardado.",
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
                    MotivoIgnorado.ERRO -> "deu erro ao ler ou salvar"
                }
                val hora = Instant.ofEpochMilli(a.quandoMillis).atZone(ZoneId.systemDefault()).format(HoraFmt)
                Text("$hora · ${a.banco} · $motivo", style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}
