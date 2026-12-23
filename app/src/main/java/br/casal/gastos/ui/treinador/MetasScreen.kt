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
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Savings
import androidx.compose.material.icons.filled.Shield
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ExtendedFloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.treinador.*
import br.casal.gastos.data.treinador.*
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import java.util.UUID

/** Metas e cofrinho: reserva de emergência (alvo sugerido = 3x a média de gastos), metas do casal, depósito, retirada, marcos. */
@Composable
fun MetasScreen(vm: TreinadorViewModel, onBack: () -> Unit) {
    val metas by vm.metas.collectAsStateWithLifecycle()
    val painel by vm.painel.collectAsStateWithLifecycle()
    val medias by vm.medias.collectAsStateWithLifecycle()
    val movimentos by vm.movimentos.collectAsStateWithLifecycle()
    fun movsDe(id: String) = movimentos.filter { it.alvoId == id && it.alvoTipo == AlvoTipo.META }
    fun guardadoDe(id: String) = painel?.metas?.firstOrNull { it.id == id }?.guardadoCents ?: maxOf(0L, movsDe(id).sumOf { it.valorCents })
    var nova by rememberSaveable { mutableStateOf<TipoMeta?>(null) }
    var editandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val editando = metas.firstOrNull { it.id == editandoId }
    var movendoId by rememberSaveable { mutableStateOf<String?>(null) }
    var retirada by rememberSaveable { mutableStateOf(false) }
    val movendo = metas.firstOrNull { it.id == movendoId }
    var apagandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val apagando = metas.firstOrNull { it.id == apagandoId }

    val sugerida = MetasCalc.reservaSugerida(medias.gastoMensalCents)
    val temReserva = metas.any { it.tipo == TipoMeta.RESERVA }

    TelaTreinador(
        "Metas e cofrinho", onBack,
        fab = {
            if (metas.isNotEmpty()) {
                ExtendedFloatingActionButton(
                    onClick = { nova = TipoMeta.META },
                    icon = { Icon(Icons.Filled.Add, contentDescription = null) },
                    text = { Text("Nova meta") },
                    containerColor = MaterialTheme.colorScheme.primary,
                    contentColor = MaterialTheme.colorScheme.onPrimary,
                )
            }
        },
    ) {
        if (!temReserva) {
            item(key = "reserva") {
                VazioQueEnsina(
                    Icons.Filled.Shield, "Comece pela reserva de emergência",
                    if (sugerida > 0) "É o colchão para imprevistos. Uma boa meta é 3 meses de gastos: ${brl(sugerida)}. Pode começar com R$ 10."
                    else "É o colchão para imprevistos: o ideal é guardar 3 meses de gastos. Pode começar com R$ 10.",
                    "Criar a reserva",
                ) { nova = TipoMeta.RESERVA }
            }
        }
        if (metas.isEmpty()) {
            item(key = "vazio") {
                VazioQueEnsina(
                    Icons.Filled.Savings, "Um sonho do casal",
                    "Viagem, reforma, carro: dê um nome, um valor e quanto dá para guardar por mês. Eu comemoro cada 25%.",
                    "Criar uma meta",
                ) { nova = TipoMeta.META }
            }
            return@TelaTreinador
        }
        val ordenadas = metas.sortedBy { if (it.tipo == TipoMeta.RESERVA) 0 else 1 }
        items(ordenadas.size, key = { ordenadas[it].id }) { i ->
            val m = ordenadas[i]
            val prog = painel?.metas?.firstOrNull { it.id == m.id }
            CartaoMeta(
                m, prog, movsDe(m.id), onDesfazer = { vm.desfazerMovimento(it.id) },
                onGuardar = { retirada = false; movendoId = m.id }, onRetirar = { retirada = true; movendoId = m.id },
                onEditar = { editandoId = m.id }, onApagar = { apagandoId = m.id },
            )
        }
    }

    if (nova != null || editando != null) {
        FormMeta(
            tipo = editando?.tipo ?: nova ?: TipoMeta.META, inicial = editando,
            alvoSugerido = sugerida,
            onSalvar = { vm.salvarMeta(it); nova = null; editandoId = null },
            onFechar = { nova = null; editandoId = null },
        )
    }
    movendo?.let { m ->
        var texto by rememberSaveable(m.id, retirada) { mutableStateOf(if (!retirada && m.aporteMensalCents > 0) centsToInput(m.aporteMensalCents) else "") }
        val v = parseAmountCents(texto)
        val guardado = guardadoDe(m.id)
        val dentro = !retirada || (v != null && MetasCalc.retiradaPermitida(guardado, v) == v)
        DialogoForm(
            if (retirada) "Retirar de ${m.nome}" else "Guardar em ${m.nome}", podeSalvar = v != null && v > 0 && dentro,
            onSalvar = { vm.depositar(m, if (retirada) -(v ?: 0L) else (v ?: 0L)); movendoId = null },
            onFechar = { movendoId = null }, textoSalvar = if (retirada) "Retirar" else "Guardar",
        ) {
            if (retirada) Text("Tudo bem usar a reserva: é para isso que ela existe.", style = MaterialTheme.typography.bodyMedium)
            CampoDinheiro(texto, { texto = it }, "Valor")
            if (retirada) {
                Text(
                    if (dentro) "Dá para retirar até ${brl(guardado)}" else "O máximo é ${brl(guardado)}, o que está guardado",
                    style = MaterialTheme.typography.bodySmall,
                    color = if (dentro) MaterialTheme.colorScheme.onSurfaceVariant else MaterialTheme.colorScheme.error,
                )
            }
        }
    }
    apagando?.let { m ->
        AlertDialog(
            onDismissRequest = { apagandoId = null },
            title = { Text("Apagar ${m.nome}?") },
            text = { Text("O histórico de depósitos dela também sai do app. O dinheiro guardado continua onde está.") },
            confirmButton = { TextButton(onClick = { vm.apagarMeta(m.id); apagandoId = null }) { Text("Apagar") } },
            dismissButton = { TextButton(onClick = { apagandoId = null }) { Text("Cancelar") } },
        )
    }
}

@Composable
private fun CartaoMeta(
    m: MetaEntity,
    p: MetaProgresso?,
    movimentos: List<MovimentoEntity>,
    onDesfazer: (MovimentoEntity) -> Unit,
    onGuardar: () -> Unit,
    onRetirar: () -> Unit,
    onEditar: () -> Unit,
    onApagar: () -> Unit,
) {
    val g = MaterialTheme.gastos
    val guardado = p?.guardadoCents ?: 0L
    val pctV = p?.pct ?: 0
    AppCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                IconeCirculo(
                    if (m.tipo == TipoMeta.RESERVA) Icons.Filled.Shield else Icons.Filled.Savings,
                    MaterialTheme.colorScheme.onPrimaryContainer, MaterialTheme.colorScheme.primaryContainer,
                )
                Text(
                    m.nome, Modifier.weight(1f).padding(start = Espaco.m), style = MaterialTheme.typography.titleMedium,
                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
                IconButton(onClick = onEditar) { Icon(Icons.Filled.Edit, contentDescription = "Editar ${m.nome}") }
                IconButton(onClick = onApagar) { Icon(Icons.Filled.Delete, contentDescription = "Apagar ${m.nome}") }
            }
            Row(verticalAlignment = Alignment.Bottom) {
                Text(brl(guardado), style = MaterialTheme.typography.headlineSmall, maxLines = 1)
                Text(
                    "  de ${brl(m.alvoCents)}", style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1,
                )
            }
            BarraProgresso(
                pctV / 100f, g.income, altura = 12.dp, marcas = listOf(0.25f, 0.5f, 0.75f),
                descricao = "$pctV% guardado",
            )
            Text(
                when {
                    pctV >= 100 -> "Meta completa! 🎯"
                    p?.mesesPrevistos != null -> "$pctV% · faltam ${brl(p.faltaCents)} · uns ${p.mesesPrevistos} ${if (p.mesesPrevistos == 1) "mês" else "meses"} guardando ${brl(m.aporteMensalCents)}"
                    else -> "$pctV% · faltam ${brl(p?.faltaCents ?: m.alvoCents)}"
                },
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            if (p != null && p.marco >= 25) {
                Selo("Marco de ${p.marco}% 🏅", MaterialTheme.colorScheme.primaryContainer, MaterialTheme.colorScheme.onPrimaryContainer)
            }
            ListaMovimentos(movimentos, onDesfazer)
            Row(horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                Button(onClick = onGuardar, modifier = Modifier.weight(1f).heightIn(min = 48.dp), shape = MaterialTheme.shapes.medium) {
                    Text("Guardar", maxLines = 1)
                }
                OutlinedButton(
                    onClick = onRetirar, enabled = guardado > 0,
                    modifier = Modifier.weight(1f).heightIn(min = 48.dp), shape = MaterialTheme.shapes.medium,
                ) { Text("Retirar", maxLines = 1) }
            }
        }
    }
}

@Composable
private fun FormMeta(tipo: TipoMeta, inicial: MetaEntity?, alvoSugerido: Long, onSalvar: (MetaEntity) -> Unit, onFechar: () -> Unit) {
    val reserva = tipo == TipoMeta.RESERVA
    var nome by rememberSaveable { mutableStateOf(inicial?.nome ?: if (reserva) "Reserva de emergência" else "") }
    var alvo by rememberSaveable {
        mutableStateOf(inicial?.let { centsToInput(it.alvoCents) } ?: if (reserva && alvoSugerido > 0) centsToInput(alvoSugerido) else "")
    }
    var aporte by rememberSaveable { mutableStateOf(inicial?.let { if (it.aporteMensalCents > 0) centsToInput(it.aporteMensalCents) else "" } ?: "") }
    val alvoC = parseAmountCents(alvo)
    val aporteC = parseAmountCents(aporte.ifBlank { "0" })
    DialogoForm(
        if (inicial == null) (if (reserva) "Reserva de emergência" else "Nova meta") else "Editar meta",
        podeSalvar = nome.isNotBlank() && alvoC != null && alvoC > 0 && aporteC != null,
        onSalvar = {
            val agora = System.currentTimeMillis()
            onSalvar(
                inicial?.copy(
                    nome = nome.trim(), alvoCents = alvoC ?: inicial.alvoCents, aporteMensalCents = aporteC ?: 0L,
                    updatedAtMillis = agora, syncPending = true,
                ) ?: MetaEntity(
                    id = UUID.randomUUID().toString(),
                    nome = nome.trim(),
                    tipo = tipo,
                    alvoCents = alvoC ?: 0L,
                    aporteMensalCents = aporteC ?: 0L,
                    prazoEpochDay = null,
                    criadaEmMillis = agora,
                    concluidaEmMillis = null,
                    updatedAtMillis = agora,
                    deleted = false,
                    syncPending = true,
                ),
            )
        },
        onFechar = onFechar,
    ) {
        OutlinedTextField(
            value = nome, onValueChange = { nome = it.take(40) }, label = { Text("Nome") }, singleLine = true,
            modifier = Modifier.fillMaxWidth(), keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences),
        )
        CampoDinheiro(alvo, { alvo = it }, if (reserva) "Quanto guardar no total" else "Valor da meta")
        if (reserva && alvoSugerido > 0) {
            Text("Sugestão: 3 meses de gastos = ${brl(alvoSugerido)}", style = MaterialTheme.typography.bodySmall)
        }
        CampoDinheiro(aporte, { aporte = it }, "Quanto guardar por mês")
        Text(
            "O valor por mês entra no \"pode gastar\" como reservado, até vocês guardarem.",
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}
