package br.casal.gastos.ui.treinador

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.HourglassTop
import androidx.compose.material.icons.filled.ShoppingCart
import androidx.compose.material3.Button
import androidx.compose.material3.ExtendedFloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.data.treinador.*
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import kotlinx.coroutines.delay

/** "Quero comprar": a lista de espera de 24 h. Passado o prazo, o treinador pergunta se ainda quer. */
@Composable
fun DesejosScreen(vm: TreinadorViewModel, onBack: () -> Unit) {
    val desejos by vm.desejos.collectAsStateWithLifecycle()
    val poupado by vm.poupadoNoMes.collectAsStateWithLifecycle()
    var novo by rememberSaveable { mutableStateOf(false) }
    val context = LocalContext.current
    val agora by produceState(System.currentTimeMillis()) {
        while (true) { delay(60_000); value = System.currentTimeMillis() }
    }

    val esperando = desejos.filter { it.estado == EstadoDesejo.ESPERANDO }.sortedBy { it.lembrarEmMillis }
    val decididos = desejos.filter { it.estado != EstadoDesejo.ESPERANDO }.sortedByDescending { it.decididoEmMillis ?: 0L }.take(20)

    TelaTreinador(
        "Quero comprar", onBack,
        fab = {
            ExtendedFloatingActionButton(
                onClick = { novo = true },
                icon = { Icon(Icons.Filled.Add, contentDescription = null) },
                text = { Text("Quero comprar") },
                containerColor = MaterialTheme.colorScheme.primary,
                contentColor = MaterialTheme.colorScheme.onPrimary,
            )
        },
    ) {
        if (poupado > 0) {
            item(key = "poupado") {
                CartaoSecao(null) {
                    Text("Esperar valeu: vocês se pouparam de ${brl(poupado)} este mês 🌱", style = MaterialTheme.typography.titleSmall)
                }
            }
        }
        if (esperando.isEmpty() && decididos.isEmpty()) {
            item(key = "vazio") {
                VazioQueEnsina(
                    Icons.Filled.ShoppingCart, "Deu vontade? Anota aqui",
                    "Coloque o que quer comprar e espere 24 h. Eu te lembro amanhã e você decide com calma: comprar, esperar mais ou desistir.",
                    "Anotar uma vontade",
                ) { novo = true }
            }
            return@TelaTreinador
        }
        if (esperando.isNotEmpty()) {
            item(key = "esperando-titulo") {
                Text("Esperando", style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(horizontal = Espaco.xs))
            }
            items(esperando.size, key = { esperando[it].id }) { i ->
                val d = esperando[i]
                CartaoDesejo(
                    d, agora,
                    onComprar = { vm.decidirDesejo(d.id, EstadoDesejo.COMPROU) },
                    onEsperar = { vm.esperarMais(context, d.id) },
                    onDesistir = { vm.decidirDesejo(d.id, EstadoDesejo.DESISTIU) },
                )
            }
        }
        if (decididos.isNotEmpty()) {
            item(key = "decididos-titulo") {
                Text("Já decididos", style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(horizontal = Espaco.xs))
            }
            items(decididos.size, key = { "d-" + decididos[it].id }) { i ->
                val d = decididos[i]
                AppCard(Modifier.fillMaxWidth()) {
                    Row(Modifier.fillMaxWidth().padding(Espaco.l), verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(d.nome, style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            Text(
                                if (d.estado == EstadoDesejo.DESISTIU) "Desistiu: ficou no bolso 🌱" else "Comprou com calma ✓",
                                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        Text(brl(d.valorCents), style = MaterialTheme.typography.titleSmall, maxLines = 1)
                    }
                }
            }
        }
    }

    if (novo) {
        var nome by rememberSaveable { mutableStateOf("") }
        var valor by rememberSaveable { mutableStateOf("") }
        val v = parseAmountCents(valor)
        DialogoForm(
            "Quero comprar", podeSalvar = nome.isNotBlank() && v != null && v > 0,
            onSalvar = { vm.novoDesejo(context, nome, v ?: 0L); novo = false },
            onFechar = { novo = false }, textoSalvar = "Esperar 24 h",
        ) {
            OutlinedTextField(
                value = nome, onValueChange = { nome = it.take(40) }, label = { Text("O que é") }, singleLine = true,
                modifier = Modifier.fillMaxWidth(), keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences),
            )
            CampoDinheiro(valor, { valor = it }, "Quanto custa")
            Text("Amanhã eu pergunto se ainda faz sentido. Sem pressa.", style = MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
private fun CartaoDesejo(d: DesejoEntity, agora: Long, onComprar: () -> Unit, onEsperar: () -> Unit, onDesistir: () -> Unit) {
    val pronto = d.lembrarEmMillis <= agora
    val g = MaterialTheme.gastos
    AppCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                IconeCirculo(
                    if (pronto) Icons.Filled.ShoppingCart else Icons.Filled.HourglassTop,
                    MaterialTheme.colorScheme.onPrimaryContainer, MaterialTheme.colorScheme.primaryContainer,
                )
                Column(Modifier.weight(1f)) {
                    Text(d.nome, style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    val horas = ((d.lembrarEmMillis - agora) / 3_600_000L).coerceAtLeast(0)
                    Text(
                        if (pronto) "As 24 h passaram. Ainda quer?" else if (horas >= 1) "Faltam ${horas}h para decidir" else "Falta menos de 1 h",
                        style = MaterialTheme.typography.bodySmall, color = if (pronto) g.income else MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                Text(brl(d.valorCents), style = MaterialTheme.typography.titleSmall, maxLines = 1)
            }
            if (pronto) {
                Row(horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                    Button(onClick = onComprar, modifier = Modifier.weight(1f).heightIn(min = 48.dp), shape = MaterialTheme.shapes.medium) {
                        Text("Comprar", maxLines = 1)
                    }
                    OutlinedButton(onClick = onEsperar, modifier = Modifier.weight(1f).heightIn(min = 48.dp), shape = MaterialTheme.shapes.medium) {
                        Text("Esperar", maxLines = 1)
                    }
                    TextButton(onClick = onDesistir, modifier = Modifier.heightIn(min = 48.dp)) { Text("Desisti", maxLines = 1) }
                }
            } else {
                Row(horizontalArrangement = Arrangement.End, modifier = Modifier.fillMaxWidth()) {
                    TextButton(onClick = onDesistir, modifier = Modifier.heightIn(min = 48.dp)) { Text("Já desisti", maxLines = 1) }
                }
            }
        }
    }
}
