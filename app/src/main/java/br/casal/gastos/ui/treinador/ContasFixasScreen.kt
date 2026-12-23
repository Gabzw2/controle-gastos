package br.casal.gastos.ui.treinador

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Event
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Checkbox
import androidx.compose.material3.ExtendedFloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.treinador.ContaPaga
import br.casal.gastos.data.treinador.*
import br.casal.gastos.ui.CategoryDropdown
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import java.time.LocalDate
import java.time.YearMonth
import java.util.UUID

/** Vencimento de [dia] em [mes]; dia que o mês não tem (31 em fevereiro) cai no último dia. */
fun vencimentoEm(mes: YearMonth, dia: Int): LocalDate = mes.atDay(dia.coerceIn(1, mes.lengthOfMonth()))

/** Contas fixas: entram no "pode gastar" como reservado até serem marcadas como pagas no mês, e viram lembrete de vencimento. */
@Composable
fun ContasFixasScreen(vm: TreinadorViewModel, onBack: () -> Unit) {
    val contas by vm.contas.collectAsStateWithLifecycle()
    var nova by rememberSaveable { mutableStateOf(false) }
    var editandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val editando = contas.firstOrNull { it.id == editandoId }
    var pagandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val pagando = contas.firstOrNull { it.id == pagandoId }
    var mesTrocado by rememberSaveable { mutableStateOf(false) }
    var desmarcandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val desmarcando = contas.firstOrNull { it.id == desmarcandoId }
    val hoje = LocalDate.now()
    val mes = YearMonth.from(hoje)
    fun paga(c: ContaFixaEntity) = ContaPaga.quitada(c.pagaMes, mes)
    // a deste mês já está paga e a do mês que vem está chegando
    fun proximoAPagar(c: ContaFixaEntity): YearMonth? {
        val prox = mes.plusMonths(1)
        val perto = java.time.temporal.ChronoUnit.DAYS.between(hoje, vencimentoEm(prox, c.diaVencimento)) <= ContaPaga.JANELA_VIRADA_DIAS
        return prox.takeIf { c.ativa && perto && paga(c) && !ContaPaga.quitada(c.pagaMes, prox) }
    }

    TelaTreinador(
        "Contas fixas", onBack,
        fab = {
            if (contas.isNotEmpty()) {
                ExtendedFloatingActionButton(
                    onClick = { nova = true },
                    icon = { Icon(Icons.Filled.Add, contentDescription = null) },
                    text = { Text("Nova conta") },
                    containerColor = MaterialTheme.colorScheme.primary,
                    contentColor = MaterialTheme.colorScheme.onPrimary,
                )
            }
        },
    ) {
        if (contas.isEmpty()) {
            item(key = "vazio") {
                VazioQueEnsina(
                    Icons.Filled.Event, "Contas que chegam todo mês",
                    "Aluguel, luz, internet, escola. Com elas aqui, o \"pode gastar\" já separa o dinheiro e eu lembro um dia antes de vencer.",
                    "Cadastrar a primeira conta",
                ) { nova = true }
            }
            return@TelaTreinador
        }
        val ativas = contas.filter { it.ativa }
        val aPagar = ativas.filter { !paga(it) }.sumOf { it.valorCents }
        item(key = "total") {
            CartaoSecao(null) {
                LinhaValor("Falta pagar neste mês", brl(aPagar), destaque = true)
                LinhaValor("Total das contas ativas", brl(ativas.sumOf { it.valorCents }))
            }
        }
        val ordenadas = contas.sortedWith(compareBy<ContaFixaEntity> { !it.ativa }.thenBy { paga(it) }.thenBy { it.diaVencimento })
        items(ordenadas.size, key = { ordenadas[it].id }) { i ->
            val c = ordenadas[i]
            LinhaConta(c, paga = paga(c), vencimento = vencimentoEm(mes, c.diaVencimento), proximo = proximoAPagar(c),
                onPaga = { marcar ->
                    when {
                        marcar -> pagandoId = c.id
                        ContaPaga.txIdDe(c.pagaMes) != null -> desmarcandoId = c.id
                        else -> vm.marcarContaPaga(c.id, false)
                    }
                },
                onPagarProximo = { pagandoId = c.id }, onEditar = { editandoId = c.id })
        }
    }

    pagando?.let { c ->
        val escolha = ContaPaga.mesParaPagar(hoje, c.diaVencimento, c.pagaMes)
        val referente = escolha.outro?.takeIf { mesTrocado } ?: escolha.mes
        DialogoContaPaga(
            c.nome, c.valorCents,
            onEscolher = { modo -> vm.marcarContaPaga(c.id, true, modo, referente) },
            onFechar = { pagandoId = null; mesTrocado = false },
            referente = referente.takeIf { it != mes || escolha.outro != null },
            outroMes = escolha.outro?.let { if (mesTrocado) escolha.mes else it },
            onTrocarMes = { mesTrocado = !mesTrocado },
        )
    }
    desmarcando?.let { c ->
        fun desmarcar(apagar: Boolean) {
            vm.marcarContaPaga(c.id, false, apagarGasto = apagar)
            desmarcandoId = null
        }
        AlertDialog(
            onDismissRequest = { desmarcandoId = null },
            title = { Text("Desmarcar ${c.nome}") },
            text = { Text("Apagar também o gasto lançado?") },
            confirmButton = { TextButton(onClick = { desmarcar(true) }) { Text("Apagar") } },
            dismissButton = { TextButton(onClick = { desmarcar(false) }) { Text("Manter") } },
        )
    }
    if (nova || editando != null) {
        FormConta(
            inicial = editando,
            onSalvar = { vm.salvarConta(it); nova = false; editandoId = null },
            onApagar = editando?.let { e -> { vm.apagarConta(e.id); editandoId = null } },
            onFechar = { nova = false; editandoId = null },
        )
    }
}

@Composable
private fun LinhaConta(
    c: ContaFixaEntity,
    paga: Boolean,
    vencimento: LocalDate,
    proximo: YearMonth?,
    onPaga: (Boolean) -> Unit,
    onPagarProximo: () -> Unit,
    onEditar: () -> Unit,
) {
    val g = MaterialTheme.gastos
    val hoje = LocalDate.now()
    val dias = java.time.temporal.ChronoUnit.DAYS.between(hoje, vencimento)
    AppCard(Modifier.fillMaxWidth()) {
        Row(
            Modifier.fillMaxWidth().padding(start = Espaco.s, end = Espaco.xs, top = Espaco.s, bottom = Espaco.s),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Row(
                Modifier.weight(1f).heightIn(min = 56.dp)
                    .toggleable(value = paga, enabled = c.ativa, role = Role.Checkbox, onValueChange = onPaga),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Checkbox(checked = paga, onCheckedChange = null, enabled = c.ativa)
                Column(Modifier.weight(1f).padding(start = Espaco.s)) {
                    Text(c.nome, style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    Text(
                        when {
                            !c.ativa -> "Pausada"
                            paga && !ContaPaga.pagaEm(c.pagaMes, YearMonth.from(hoje)) ->
                                "Paga até ${ContaPaga.mesDe(c.pagaMes)?.let { mesAnoLongo(YearMonth.parse(it)) }} ✓"
                            paga -> "Paga neste mês ✓"
                            dias == 0L -> "Vence hoje"
                            dias == 1L -> "Vence amanhã"
                            dias < 0L -> "Venceu dia ${vencimento.dayOfMonth}: já pagou? É só marcar"
                            else -> "Vence dia ${vencimento.dayOfMonth} · ${c.categoria}"
                        },
                        style = MaterialTheme.typography.bodySmall,
                        color = if (paga) g.income else MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1, overflow = TextOverflow.Ellipsis,
                    )
                }
                Text(brl(c.valorCents), style = MaterialTheme.typography.titleSmall, maxLines = 1)
            }
            IconButton(onClick = onEditar) { Icon(Icons.Filled.Edit, contentDescription = "Editar ${c.nome}") }
        }
        if (proximo != null) {
            TextButton(onClick = onPagarProximo, modifier = Modifier.padding(start = Espaco.s)) {
                Text("Já paguei a de ${mesAnoLongo(proximo)}")
            }
        }
    }
}

@Composable
private fun FormConta(inicial: ContaFixaEntity?, onSalvar: (ContaFixaEntity) -> Unit, onApagar: (() -> Unit)?, onFechar: () -> Unit) {
    var nome by rememberSaveable { mutableStateOf(inicial?.nome ?: "") }
    var valor by rememberSaveable { mutableStateOf(inicial?.let { centsToInput(it.valorCents) } ?: "") }
    var dia by rememberSaveable { mutableStateOf(inicial?.diaVencimento?.toString() ?: "10") }
    var categoria by rememberSaveable { mutableStateOf(inicial?.categoria ?: "Moradia") }
    var ativa by rememberSaveable { mutableStateOf(inicial?.ativa ?: true) }
    val v = parseAmountCents(valor)
    val d = dia.toIntOrNull()?.takeIf { it in 1..31 }
    DialogoForm(
        if (inicial == null) "Nova conta fixa" else "Editar conta",
        podeSalvar = nome.isNotBlank() && v != null && v > 0 && d != null,
        onSalvar = {
            val agora = System.currentTimeMillis()
            onSalvar(
                inicial?.copy(
                    nome = nome.trim(), valorCents = v ?: inicial.valorCents, diaVencimento = d ?: inicial.diaVencimento,
                    categoria = categoria, ativa = ativa, updatedAtMillis = agora, syncPending = true,
                ) ?: ContaFixaEntity(
                    id = UUID.randomUUID().toString(),
                    nome = nome.trim(),
                    valorCents = v ?: 0L,
                    diaVencimento = d ?: 10,
                    categoria = categoria,
                    ativa = ativa,
                    pagaMes = null,
                    updatedAtMillis = agora,
                    deleted = false,
                    syncPending = true,
                ),
            )
        },
        onFechar = onFechar,
        extra = if (onApagar != null) ({ TextButton(onClick = onApagar) { Text("Apagar") } }) else null,
    ) {
        OutlinedTextField(
            value = nome, onValueChange = { nome = it.take(40) }, label = { Text("Nome (ex.: Luz)") }, singleLine = true,
            modifier = Modifier.fillMaxWidth(), keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences),
        )
        CampoDinheiro(valor, { valor = it }, "Valor (aproximado serve)")
        CampoNumero(dia, { dia = it.take(2) }, "Dia do vencimento")
        CategoryDropdown(categoria, { categoria = it }, Modifier.fillMaxWidth())
        Row(
            Modifier.fillMaxWidth().heightIn(min = 48.dp).toggleable(value = ativa, role = Role.Switch, onValueChange = { ativa = it }),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text("Ativa", Modifier.weight(1f))
            Switch(checked = ativa, onCheckedChange = null)
        }
    }
}

/**
 * "Já paguei": o pagamento precisa aparecer nas contas do mês uma vez só. "Lançar como gasto" cria o lançamento
 * vinculado; "Já foi lançado" só marca; "Só marcar" conta o valor como pago no mês (sem lançamento).
 */
@Composable
fun DialogoContaPaga(
    nome: String,
    valorCents: Long,
    onEscolher: (ModoContaPaga) -> Unit,
    onFechar: () -> Unit,
    referente: YearMonth? = null,
    outroMes: YearMonth? = null,
    onTrocarMes: () -> Unit = {},
) {
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text("$nome paga") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
                Text(
                    "Os ${brl(valorCents)} já estão nos lançamentos? Se não, eu lanço como gasto para o mês fechar certinho.",
                    style = MaterialTheme.typography.bodyMedium,
                )
                if (referente != null) {
                    Text("Conta de ${mesAnoLongo(referente)}", style = MaterialTheme.typography.titleSmall)
                    if (referente < YearMonth.now()) {
                        Text(
                            "Se o dinheiro saiu agora, use \"Lançar como gasto\" para entrar nas contas deste mês.",
                            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
                if (outroMes != null) {
                    TextButton(onClick = onTrocarMes, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                        Text("É a de ${mesAnoLongo(outroMes)}")
                    }
                }
                TextButton(onClick = { onEscolher(ModoContaPaga.LANCAR_GASTO); onFechar() }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                    Text("Lançar como gasto")
                }
                TextButton(onClick = { onEscolher(ModoContaPaga.JA_LANCADO); onFechar() }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                    Text("Já foi lançado")
                }
            }
        },
        confirmButton = {
            TextButton(onClick = { onEscolher(ModoContaPaga.SO_MARCAR); onFechar() }) { Text("Só marcar") }
        },
        dismissButton = { TextButton(onClick = onFechar) { Text("Cancelar") } },
    )
}
