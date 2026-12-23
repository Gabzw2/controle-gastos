package br.casal.gastos.ui.preparo

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Event
import androidx.compose.material.icons.filled.NotificationsActive
import androidx.compose.material.icons.filled.People
import androidx.compose.material.icons.filled.Person
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import br.casal.gastos.core.PassoPreparo
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.treinador.IconeCirculo

private class TextoPasso(val icone: ImageVector, val titulo: String, val texto: String, val acao: String = "Ligar")

private fun textoDe(p: PassoPreparo) = when (p) {
    PassoPreparo.LER_BANCO -> TextoPasso(Icons.Filled.NotificationsActive, "Ler avisos do banco", "Seus gastos entram sozinhos no app")
    PassoPreparo.AVISOS -> TextoPasso(Icons.Filled.Event, "Receber lembretes", "Aviso um dia antes de cada conta vencer")
    PassoPreparo.CASAL -> TextoPasso(Icons.Filled.People, "Conectar os dois celulares", "Vocês veem os mesmos gastos")
    PassoPreparo.NOME -> TextoPasso(Icons.Filled.Person, "Seu nome", "Para saber quem gastou o quê", "Dizer")
}

/** "Falta ligar": o que o app faz mas ainda está desligado. Cada linha abre o passo; o X dispensa só ela. */
@Composable
fun CartaoPreparo(
    passos: List<PassoPreparo>,
    onAbrir: (PassoPreparo) -> Unit,
    onDispensar: (PassoPreparo) -> Unit,
    modifier: Modifier = Modifier,
) {
    AppCard(modifier.fillMaxWidth()) {
        Column(Modifier.padding(top = Espaco.l, bottom = Espaco.s)) {
            Text(
                "Falta ligar", style = MaterialTheme.typography.titleMedium,
                modifier = Modifier.padding(horizontal = Espaco.l),
            )
            passos.forEach { p ->
                val t = textoDe(p)
                Row(Modifier.fillMaxWidth().padding(end = Espaco.xs), verticalAlignment = Alignment.CenterVertically) {
                    Row(
                        Modifier.weight(1f).clickable(role = Role.Button) { onAbrir(p) }
                            .heightIn(min = 64.dp).padding(start = Espaco.l, top = Espaco.s, bottom = Espaco.s),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(Espaco.m),
                    ) {
                        IconeCirculo(t.icone, MaterialTheme.colorScheme.onPrimaryContainer, MaterialTheme.colorScheme.primaryContainer)
                        Column(Modifier.weight(1f)) {
                            Text(t.titulo, style = MaterialTheme.typography.titleSmall)
                            Text(t.texto, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        Text(t.acao, style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                    }
                    IconButton(onClick = { onDispensar(p) }) {
                        Icon(
                            Icons.Filled.Close, contentDescription = "Agora não: ${t.titulo}",
                            tint = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.size(18.dp),
                        )
                    }
                }
            }
        }
    }
}
