package br.casal.gastos.ui.treinador

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.data.treinador.*
import br.casal.gastos.treinador.Notificacoes
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.preparo.rememberPedirAvisos
import br.casal.gastos.ui.rememberContainer
import br.casal.gastos.ui.theme.Espaco
import kotlinx.coroutines.launch

/**
 * Seção "Treinador" dos Ajustes: renda mensal (sincronizada com o casal), valor de "gasto grande" e lembretes (locais do
 * aparelho), mais o aviso (só quando o Firebase negou o treinador) de que é preciso republicar as regras.
 */
@Composable
fun SecaoTreinadorAjustes(casaConectada: Boolean, onAbrirTreinador: () -> Unit) {
    val container = rememberContainer()
    val prefs = container.prefs
    val escopo = rememberCoroutineScope()
    val fluxoConfig = remember(container) { container.treinador.observeConfig() }
    val config by fluxoConfig.collectAsState(initial = ConfigCasa())
    val regrasDesatualizadas by container.sync.regrasTreinadorDesatualizadas.collectAsState()

    var editarRenda by rememberSaveable { mutableStateOf(false) }
    var editarGrande by rememberSaveable { mutableStateOf(false) }
    var domingo by remember { mutableStateOf(prefs.resumoDomingoAtivo) }
    var contas by remember { mutableStateOf(prefs.lembretesAtivos) }
    var bomDia by remember { mutableStateOf(prefs.bomDiaAtivo) }
    var grande by remember { mutableStateOf(prefs.gastoGrandeCents) }

    val context = LocalContext.current
    var podeAvisar by remember { mutableStateOf(Notificacoes.podeNotificar(context)) }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { podeAvisar = Notificacoes.podeNotificar(context) }
    val pedirAvisos = rememberPedirAvisos { podeAvisar = Notificacoes.podeNotificar(context) }

    Column(verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
        Text(
            "O treinador calcula quanto dá por dia, monta o plano das dívidas e comemora cada passo, no ritmo de vocês.",
            style = MaterialTheme.typography.bodyMedium,
        )
        LinhaValor("Renda mensal da casa", if (config.rendaMensalCents > 0) brl(config.rendaMensalCents) else "não informada")
        LinhaValor("Gasto grande (eu pergunto o motivo)", "a partir de ${brl(grande)}")
        Row(horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
            OutlinedButton(onClick = { editarRenda = true }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Renda") }
            OutlinedButton(onClick = { editarGrande = true }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Gasto grande") }
            OutlinedButton(onClick = onAbrirTreinador, modifier = Modifier.heightIn(min = 48.dp)) { Text("Planejar") }
        }
        HorizontalDivider()
        Text("Lembretes", style = MaterialTheme.typography.titleSmall)
        if (!podeAvisar && (domingo || contas || bomDia)) {
            Text(
                "O Android ainda não deixa o app mostrar avisos, então estes lembretes não chegam.",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error,
            )
            Button(onClick = pedirAvisos, modifier = Modifier.heightIn(min = 48.dp)) { Text("Permitir avisos") }
        }
        Chave("Resumo da semana no domingo", domingo) { domingo = it; prefs.resumoDomingoAtivo = it }
        Chave("Contas um dia antes de vencer", contas) { contas = it; prefs.lembretesAtivos = it }
        Chave("Bom dia com o valor do dia", bomDia) { bomDia = it; prefs.bomDiaAtivo = it }
        Text(
            "Desligados, os avisos continuam aparecendo como fala do mascote no app.",
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        // só quando o Firestore de fato negou o treinador (regras publicadas sem `match /treinador`)
        if (casaConectada && regrasDesatualizadas) {
            HorizontalDivider()
            Text(
                "Metas, dívidas, limites e contas ainda não sincronizam: o Firebase recusou. Para corrigir, publique de novo " +
                    "o arquivo docs/firestore.rules no console do Firebase (Firestore > Regras > Publicar). " +
                    "Até lá, tudo fica salvo neste aparelho.",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error,
            )
        }
    }

    if (editarRenda) {
        var texto by rememberSaveable { mutableStateOf(if (config.rendaMensalCents > 0) centsToInput(config.rendaMensalCents) else "") }
        DialogoForm(
            "Renda mensal da casa", podeSalvar = texto.isBlank() || parseAmountCents(texto) != null,
            onSalvar = {
                val nova = parseAmountCents(texto) ?: 0L
                escopo.launch { runCatching { container.treinador.salvarConfig(config.copy(rendaMensalCents = nova)) } }
                editarRenda = false
            },
            onFechar = { editarRenda = false },
        ) {
            Text("Salários e entradas de todo mês. Vale para os dois celulares.", style = MaterialTheme.typography.bodyMedium)
            CampoDinheiro(texto, { texto = it }, "Renda mensal")
        }
    }
    if (editarGrande) {
        var texto by rememberSaveable { mutableStateOf(centsToInput(grande)) }
        val v = parseAmountCents(texto)
        DialogoForm(
            "Gasto grande", podeSalvar = v != null && v > 0,
            onSalvar = { grande = v ?: grande; prefs.gastoGrandeCents = grande; editarGrande = false },
            onFechar = { editarGrande = false },
        ) {
            Text(
                "Gastos seus a partir deste valor ganham uma pergunta: necessário, planejado ou impulso? Só você vê a resposta.",
                style = MaterialTheme.typography.bodyMedium,
            )
            CampoDinheiro(texto, { texto = it }, "A partir de")
        }
    }
}

@Composable
private fun Chave(texto: String, ligado: Boolean, onMudar: (Boolean) -> Unit) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 48.dp).toggleable(value = ligado, role = Role.Switch, onValueChange = onMudar),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(texto, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
        Switch(checked = ligado, onCheckedChange = null)
    }
}
