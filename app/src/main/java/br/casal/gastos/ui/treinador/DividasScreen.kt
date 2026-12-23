package br.casal.gastos.ui.treinador

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CreditCard
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Insights
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.ExtendedFloatingActionButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.treinador.*
import br.casal.gastos.data.treinador.*
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.formatBR
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import java.time.Instant
import java.time.LocalDate
import java.time.YearMonth
import java.time.ZoneId
import java.time.ZoneOffset
import java.util.UUID

/** Saldo atual de [d] (do painel; sem painel, a mesma conta: base menos os pagamentos depois da base). */
fun saldoAtualDe(d: DividaEntity, resumo: DividaResumo?, movimentos: List<MovimentoEntity>): Long =
    resumo?.saldoAtualCents ?: (
        d.saldoBaseCents - movimentos
            .filter { it.alvoId == d.id && it.alvoTipo.name == "DIVIDA" && it.quandoMillis > d.saldoBaseEmMillis }
            .sumOf { it.valorCents }
        )

/** Dívidas ativas no formato da simulação. */
fun dividasParaPlano(dividas: List<DividaEntity>, painel: Painel?, movimentos: List<MovimentoEntity>): List<DividaPlano> =
    dividas.filter { it.quitadaEmMillis == null }.mapNotNull { d ->
        val saldo = saldoAtualDe(d, painel?.dividas?.firstOrNull { it.id == d.id }, movimentos)
        if (saldo <= 0) null
        else DividaPlano(id = d.id, nome = d.nome, saldoCents = saldo, jurosCentesimosPctMes = d.jurosCentesimosPctMes, parcelaMinCents = d.parcelaMinCents)
    }

@Composable
fun DividasScreen(vm: TreinadorViewModel, onBack: () -> Unit, onAbrirPlano: () -> Unit, focoId: String? = null) {
    val dividas by vm.dividas.collectAsStateWithLifecycle()
    val painel by vm.painel.collectAsStateWithLifecycle()
    val movimentos by vm.movimentos.collectAsStateWithLifecycle()
    val config by vm.config.collectAsStateWithLifecycle()
    // diálogos guardam só o id: continuam abertos ao girar a tela e mostram sempre a versão atual do banco
    var editandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val editando = dividas.firstOrNull { it.id == editandoId }
    var nova by rememberSaveable { mutableStateOf(false) }
    var pagandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val pagando = dividas.firstOrNull { it.id == pagandoId }
    var atualizandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val atualizando = dividas.firstOrNull { it.id == atualizandoId }
    var apagandoId by rememberSaveable { mutableStateOf<String?>(null) }
    val apagando = dividas.firstOrNull { it.id == apagandoId }
    var quitou by rememberSaveable { mutableStateOf<String?>(null) }

    val ativas = dividas.filter { it.quitadaEmMillis == null }.sortedByDescending { d -> painel?.dividas?.firstOrNull { it.id == d.id }?.alvoDoPlano == true }
    val quitadas = dividas.filter { it.quitadaEmMillis != null }

    TelaTreinador(
        "Sair do vermelho", onBack,
        fab = {
            if (dividas.isNotEmpty()) {
                ExtendedFloatingActionButton(
                    onClick = { nova = true },
                    icon = { Icon(Icons.Filled.Add, contentDescription = null) },
                    text = { Text("Nova dívida") },
                    containerColor = MaterialTheme.colorScheme.primary,
                    contentColor = MaterialTheme.colorScheme.onPrimary,
                )
            }
        },
    ) {
        if (dividas.isEmpty()) {
            item(key = "vazio") {
                VazioQueEnsina(
                    Icons.Filled.CreditCard, "Vamos olhar as dívidas juntos",
                    "Cadastre cartão, empréstimo ou cheque especial com o saldo, os juros e a parcela mínima. " +
                        "Eu monto a ordem de pagamento e mostro quando vocês ficam livres.",
                    "Cadastrar a primeira dívida",
                ) { nova = true }
            }
            return@TelaTreinador
        }
        val plano = painel?.plano
        item(key = "plano") {
            CartaoSecao(null, onClick = onAbrirPlano) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                    IconeCirculo(Icons.Filled.Insights, MaterialTheme.colorScheme.onPrimaryContainer, MaterialTheme.colorScheme.primaryContainer)
                    Column(Modifier.weight(1f)) {
                        Text("Plano para quitar", style = MaterialTheme.typography.titleSmall)
                        Text(
                            when {
                                plano == null || ativas.isEmpty() -> "Tudo quitado por aqui 🎉"
                                plano.semOrcamento -> "Defina uma parcela ou um valor extra para montar o plano"
                                !plano.viavel -> "A parcela ainda não cobre os juros. Toque para ver o roteiro"
                                else -> "Livres em ${plano.quitacaoTotal?.let { mesAnoLongo(it) } ?: "-"} · " +
                                    (if (config.estrategia.name == "AVALANCHE") "avalanche" else "bola de neve")
                            },
                            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                            maxLines = 2, overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
        }
        items(ativas.size, key = { ativas[it].id }) { i ->
            val d = ativas[i]
            val r = painel?.dividas?.firstOrNull { it.id == d.id }
            CartaoDivida(
                d, r, saldoAtualDe(d, r, movimentos), destaque = d.id == focoId,
                movimentos = movimentos.filter { it.alvoId == d.id && it.alvoTipo == AlvoTipo.DIVIDA },
                onDesfazer = { vm.desfazerMovimento(it.id) },
                onPagar = { pagandoId = d.id }, onAtualizar = { atualizandoId = d.id }, onEditar = { editandoId = d.id }, onApagar = { apagandoId = d.id },
            )
        }
        if (quitadas.isNotEmpty()) {
            item(key = "quitadas-titulo") {
                Text("Quitadas 🎉", style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(horizontal = Espaco.xs))
            }
            items(quitadas.size, key = { "q-" + quitadas[it].id }) { i ->
                val d = quitadas[i]
                CartaoSecao(d.nome) {
                    Text(
                        "Quitada em " + Instant.ofEpochMilli(d.quitadaEmMillis ?: 0L).atZone(ZoneId.systemDefault()).toLocalDate().formatBR() +
                            " · ${brl(d.saldoInicialCents)} a menos na vida de vocês",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    ListaMovimentos(
                        movimentos.filter { it.alvoId == d.id && it.alvoTipo == AlvoTipo.DIVIDA },
                        onDesfazer = { vm.desfazerMovimento(it.id) },
                    )
                    OutlinedButton(
                        onClick = { atualizandoId = d.id }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
                        shape = MaterialTheme.shapes.medium,
                    ) { Text("Reabrir / Atualizar saldo", maxLines = 1) }
                }
            }
        }
    }

    if (nova || editando != null) {
        FormDivida(
            inicial = editando,
            onSalvar = { vm.salvarDivida(it); nova = false; editandoId = null },
            onFechar = { nova = false; editandoId = null },
        )
    }
    pagando?.let { d ->
        DialogoPagamento(d, onFechar = { pagandoId = null }) { valor, dia, lancar ->
            vm.registrarPagamento(d, valor, dia, lancar) { nome -> quitou = nome }
            pagandoId = null
        }
    }
    atualizando?.let { d ->
        var texto by rememberSaveable(d.id) { mutableStateOf("") }
        DialogoForm(
            if (d.quitadaEmMillis != null) "Reabrir / Atualizar saldo" else "Atualizar saldo", podeSalvar = parseAmountCents(texto) != null,
            onSalvar = { vm.atualizarSaldoDivida(d.id, parseAmountCents(texto) ?: 0L); atualizandoId = null },
            onFechar = { atualizandoId = null },
        ) {
            Text(
                "Confira no app do banco quanto falta hoje (com os juros do mês) e digite aqui. Eu recalculo o plano.",
                style = MaterialTheme.typography.bodyMedium,
            )
            CampoDinheiro(texto, { texto = it }, "Saldo de hoje")
        }
    }
    apagando?.let { d ->
        AlertDialog(
            onDismissRequest = { apagandoId = null },
            title = { Text("Apagar ${d.nome}?") },
            text = { Text("Os pagamentos registrados nela também saem do plano.") },
            confirmButton = { TextButton(onClick = { vm.apagarDivida(d.id); apagandoId = null }) { Text("Apagar") } },
            dismissButton = { TextButton(onClick = { apagandoId = null }) { Text("Cancelar") } },
        )
    }
    quitou?.let { nome ->
        ComemoracaoQuitacao(nome, vm, onFechar = { quitou = null })
    }
}

private val MESES_LONGOS = arrayOf("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")

fun mesAnoLongo(m: YearMonth): String = "${MESES_LONGOS[m.monthValue - 1]}/${m.year}"

/** Vai junto de toda data de quitação calculada sem os juros. */
@Composable
fun AvisoSemJuros() {
    Text(
        "Previsão sem juros",
        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
    )
}

@Composable
private fun CartaoDivida(
    d: DividaEntity,
    r: DividaResumo?,
    saldo: Long,
    destaque: Boolean,
    movimentos: List<MovimentoEntity>,
    onDesfazer: (MovimentoEntity) -> Unit,
    onPagar: () -> Unit,
    onAtualizar: () -> Unit,
    onEditar: () -> Unit,
    onApagar: () -> Unit,
) {
    val g = MaterialTheme.gastos
    val pago = if (d.saldoInicialCents > 0) (1f - saldo.toFloat() / d.saldoInicialCents).coerceIn(0f, 1f) else 0f
    AppCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(d.nome, Modifier.weight(1f), style = MaterialTheme.typography.titleMedium, maxLines = 1, overflow = TextOverflow.Ellipsis)
                if (r?.alvoDoPlano == true || destaque) {
                    Selo("Foco agora", MaterialTheme.colorScheme.primaryContainer, MaterialTheme.colorScheme.onPrimaryContainer)
                }
                IconButton(onClick = onEditar) { Icon(Icons.Filled.Edit, contentDescription = "Editar ${d.nome}") }
                IconButton(onClick = onApagar) { Icon(Icons.Filled.Delete, contentDescription = "Apagar ${d.nome}") }
            }
            Text(brl(saldo), style = MaterialTheme.typography.headlineSmall, maxLines = 1)
            BarraProgresso(pago, g.income, descricao = "${(pago * 100).toInt()}% pago")
            Text(
                "${(pago * 100).toInt()}% pago de ${brl(d.saldoInicialCents)}",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            LinhaValor("Juros", centesimosTexto(d.jurosCentesimosPctMes) + "% ao mês")
            LinhaValor("Parcela mínima", brl(d.parcelaMinCents) + " · dia ${d.diaVencimento}")
            if (r != null && r.pagoNoMesCents > 0) LinhaValor("Pago neste mês", brl(r.pagoNoMesCents), cor = g.income)
            r?.quitacao?.let {
                LinhaValor("Previsão de quitar", mesAnoLongo(it), destaque = true)
                if (d.jurosCentesimosPctMes <= 0) AvisoSemJuros()
            }
            ListaMovimentos(movimentos, onDesfazer)
            Row(horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                Button(onClick = onPagar, modifier = Modifier.weight(1f).heightIn(min = 48.dp), shape = MaterialTheme.shapes.medium) {
                    Text("Registrar pagamento", maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
                OutlinedButton(onClick = onAtualizar, modifier = Modifier.heightIn(min = 48.dp), shape = MaterialTheme.shapes.medium) {
                    Text("Atualizar saldo", maxLines = 1)
                }
            }
        }
    }
}

@Composable
private fun FormDivida(inicial: DividaEntity?, onSalvar: (DividaEntity) -> Unit, onFechar: () -> Unit) {
    var nome by rememberSaveable { mutableStateOf(inicial?.nome ?: "") }
    var saldo by rememberSaveable { mutableStateOf(inicial?.let { centsToInput(it.saldoBaseCents) } ?: "") }
    var juros by rememberSaveable { mutableStateOf(inicial?.let { centesimosTexto(it.jurosCentesimosPctMes) } ?: "") }
    var minimo by rememberSaveable { mutableStateOf(inicial?.let { centsToInput(it.parcelaMinCents) } ?: "") }
    var dia by rememberSaveable { mutableStateOf(inicial?.diaVencimento?.toString() ?: "10") }
    val saldoC = parseAmountCents(saldo)
    val jurosC = parseCentesimos(juros.ifBlank { "0" })
    val minC = parseAmountCents(minimo.ifBlank { "0" })
    val diaN = dia.toIntOrNull()?.takeIf { it in 1..31 }
    val ok = nome.isNotBlank() && (inicial != null || (saldoC != null && saldoC > 0)) && jurosC != null && minC != null && diaN != null
    DialogoForm(
        if (inicial == null) "Nova dívida" else "Editar dívida", ok,
        onSalvar = {
            val agora = System.currentTimeMillis()
            onSalvar(
                if (inicial == null) {
                    DividaEntity(
                        id = UUID.randomUUID().toString(),
                        nome = nome.trim(),
                        saldoInicialCents = saldoC ?: 0L,
                        saldoBaseCents = saldoC ?: 0L,
                        saldoBaseEmMillis = agora,
                        jurosCentesimosPctMes = jurosC ?: 0,
                        parcelaMinCents = minC ?: 0L,
                        diaVencimento = diaN ?: 10,
                        criadaEmMillis = agora,
                        quitadaEmMillis = null,
                        updatedAtMillis = agora,
                        deleted = false,
                        syncPending = true,
                    )
                } else {
                    inicial.copy(
                        nome = nome.trim(),
                        jurosCentesimosPctMes = jurosC ?: inicial.jurosCentesimosPctMes,
                        parcelaMinCents = minC ?: inicial.parcelaMinCents,
                        diaVencimento = diaN ?: inicial.diaVencimento,
                        updatedAtMillis = agora,
                        syncPending = true,
                    )
                },
            )
        },
        onFechar = onFechar,
    ) {
        OutlinedTextField(
            value = nome, onValueChange = { nome = it.take(40) }, label = { Text("Nome (ex.: Cartão Nubank)") },
            singleLine = true, modifier = Modifier.fillMaxWidth(),
            keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences),
        )
        if (inicial == null) CampoDinheiro(saldo, { saldo = it }, "Quanto falta hoje")
        CampoNumero(juros, { juros = it }, "Juros ao mês", sufixo = "%", decimal = true)
        Text(
            "Está na fatura ou no contrato. Sem ele, a previsão não conta os juros.",
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        CampoDinheiro(minimo, { minimo = it }, "Parcela mínima")
        CampoNumero(dia, { dia = it.take(2) }, "Dia do vencimento")
        if (inicial != null) {
            Text("Para corrigir o saldo, use \"Atualizar saldo\" no cartão.", style = MaterialTheme.typography.bodySmall)
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun DialogoPagamento(d: DividaEntity, onFechar: () -> Unit, onConfirmar: (Long, LocalDate, Boolean) -> Unit) {
    var valor by rememberSaveable(d.id) { mutableStateOf(if (d.parcelaMinCents > 0) centsToInput(d.parcelaMinCents) else "") }
    var lancar by rememberSaveable(d.id) { mutableStateOf(true) }
    var dataEpoch by rememberSaveable(d.id) { mutableStateOf(LocalDate.now().toEpochDay()) }
    var escolherData by rememberSaveable { mutableStateOf(false) }
    val v = parseAmountCents(valor)
    DialogoForm(
        "Pagamento: ${d.nome}", podeSalvar = v != null && v > 0,
        onSalvar = { onConfirmar(v ?: 0L, LocalDate.ofEpochDay(dataEpoch), lancar) },
        onFechar = onFechar, textoSalvar = "Registrar",
    ) {
        CampoDinheiro(valor, { valor = it }, "Valor pago")
        OutlinedButton(onClick = { escolherData = true }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
            Icon(Icons.Filled.DateRange, contentDescription = null)
            Text("  " + LocalDate.ofEpochDay(dataEpoch).formatBR())
        }
        if (Plano.pagamentoJaNoSaldo(LocalDate.ofEpochDay(dataEpoch), d.saldoBaseEmMillis, ZoneId.systemDefault())) {
            Text(
                "Este pagamento já está no saldo informado: fica no histórico, mas não desconta de novo.",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Row(
            Modifier.fillMaxWidth().heightIn(min = 48.dp).toggleable(value = lancar, role = Role.Checkbox, onValueChange = { lancar = it }),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Checkbox(checked = lancar, onCheckedChange = null)
            Text("Lançar também como gasto (categoria Dívidas)", style = MaterialTheme.typography.bodyMedium)
        }
    }
    if (escolherData) {
        val estado = rememberDatePickerState(
            initialSelectedDateMillis = LocalDate.ofEpochDay(dataEpoch).atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli(),
        )
        DatePickerDialog(
            onDismissRequest = { escolherData = false },
            confirmButton = {
                TextButton(onClick = {
                    estado.selectedDateMillis?.let { dataEpoch = Instant.ofEpochMilli(it).atZone(ZoneOffset.UTC).toLocalDate().toEpochDay() }
                    escolherData = false
                }) { Text("OK") }
            },
            dismissButton = { TextButton(onClick = { escolherData = false }) { Text("Cancelar") } },
        ) { DatePicker(state = estado) }
    }
}

/** Comemoração ao quitar: nova data do plano e quanto a melhor estratégia economiza em juros. */
@Composable
private fun ComemoracaoQuitacao(nome: String, vm: TreinadorViewModel, onFechar: () -> Unit) {
    val dividas by vm.dividas.collectAsStateWithLifecycle()
    val painel by vm.painel.collectAsStateWithLifecycle()
    val movimentos by vm.movimentos.collectAsStateWithLifecycle()
    val config by vm.config.collectAsStateWithLifecycle()
    val restantes = dividasParaPlano(dividas, painel, movimentos)
    val comparacao = remember(restantes, config.extraDividasCents) {
        if (restantes.isEmpty()) null else Plano.comparar(restantes, config.extraDividasCents, YearMonth.now())
    }
    AlertDialog(
        onDismissRequest = onFechar,
        title = { Text("Quitada! 🎉") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
                Text("Vocês quitaram $nome. Cada parcela paga trouxe vocês até aqui.", style = MaterialTheme.typography.bodyLarge)
                if (comparacao == null) {
                    Text("E não sobrou nenhuma dívida: vocês estão livres!", style = MaterialTheme.typography.bodyMedium)
                } else {
                    val (neve, avalanche) = comparacao
                    val atual = if (config.estrategia.name == "AVALANCHE") avalanche else neve
                    atual.quitacaoTotal?.let {
                        Text("Nova data para ficar livres: ${mesAnoLongo(it)}", style = MaterialTheme.typography.bodyMedium)
                        if (restantes.any { d -> d.jurosCentesimosPctMes <= 0 }) AvisoSemJuros()
                    }
                    val economia = kotlin.math.abs(neve.totalJurosCents - avalanche.totalJurosCents)
                    if (economia > 0) {
                        Text(
                            "Escolhendo a ordem com menos juros, vocês economizam ${brl(economia)}.",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = onFechar) { Text("Que bom!") } },
    )
}
