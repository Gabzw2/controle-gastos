package br.casal.gastos.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material3.Button
import androidx.compose.material3.Checkbox
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.CategoryGuesser
import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.treinador.GastoRecorrente
import br.casal.gastos.data.NomesLembrados
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.data.treinador.TreinadorRepository
import br.casal.gastos.mascot.MascotEventBus
import br.casal.gastos.mascot.MascotEvents
import br.casal.gastos.ui.CategoryDropdown
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.formatBR
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.treinador.CampoNumero
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.LocalDate
import java.time.LocalTime
import java.time.YearMonth
import java.time.ZoneId
import java.time.ZoneOffset

class EditViewModel(
    private val repository: TransactionRepository,
    private val prefs: UserPrefs,
    private val treinador: TreinadorRepository,
    private val nomes: NomesLembrados,
    private val id: String?,
) : ViewModel() {
    var type by mutableStateOf(TransactionType.EXPENSE)
    var amountText by mutableStateOf("")
    var description by mutableStateOf("")
    var category by mutableStateOf(CategoryGuesser.categories.firstOrNull() ?: "Outros")
        private set
    var categoryTouched by mutableStateOf(false)
        private set
    var person by mutableStateOf(prefs.personName)
    var date by mutableStateOf(LocalDate.now())
    var note by mutableStateOf("")
    var loading by mutableStateOf(id != null)
        private set
    var error by mutableStateOf<String?>(null)
        private set

    /** true enquanto salva (e depois de salvar): bloqueia o segundo toque em Salvar. */
    var saving by mutableStateOf(false)
        private set

    /** "Repete todo mês": o gasto vira (ou continua sendo) uma conta fixa. */
    var recorrente by mutableStateOf(false)
    private var diaDigitado by mutableStateOf<String?>(null)

    /** Dia do mês da conta; enquanto ninguém mexe, acompanha a data do lançamento. */
    var diaRecorrente: String
        get() = diaDigitado ?: date.dayOfMonth.toString()
        set(value) { diaDigitado = value.take(2) }

    /** Conta fixa ativa deste gasto quando a tela abriu (null = não era recorrente). */
    private var contaId: String? = null
    val eraRecorrente: Boolean get() = contaId != null

    private var original: TransactionEntity? = null

    /** Gasto como estava ao abrir (para a conta fixa só receber o que mudou). */
    private var gastoAntes: GastoRecorrente? = null
    private var time: LocalTime = LocalTime.now()
    private val zone = ZoneId.systemDefault()

    init {
        if (id != null) {
            viewModelScope.launch {
                val tx = repository.getById(id)
                if (tx != null) {
                    original = tx
                    type = tx.type
                    amountText = centsToInput(tx.amountCents)
                    description = tx.description
                    category = tx.category
                    categoryTouched = true
                    person = tx.person
                    note = tx.note.orEmpty()
                    val dt = Instant.ofEpochMilli(tx.occurredAtMillis).atZone(zone)
                    date = dt.toLocalDate()
                    time = dt.toLocalTime()
                    if (tx.type == TransactionType.EXPENSE) {
                        gastoAntes = GastoRecorrente(tx.id, tx.description, tx.amountCents, tx.category, YearMonth.from(date))
                        treinador.contaDoGasto(tx.id, tx.description, tx.amountCents)?.takeIf { it.ativa }?.let { c ->
                            contaId = c.id
                            recorrente = true
                            diaDigitado = c.diaVencimento.toString()
                        }
                    }
                }
                loading = false
            }
        }
    }

    fun onTypeChange(newType: TransactionType) {
        type = newType
        suggestCategory()
    }

    fun onDescriptionChange(text: String) {
        description = text
        suggestCategory()
    }

    fun onCategoryChange(value: String) {
        category = value
        categoryTouched = true
    }

    private fun suggestCategory() {
        if (!categoryTouched && description.isNotBlank()) {
            category = CategoryGuesser.guess(description, type)
        }
    }

    fun save(onDone: () -> Unit) {
        if (saving) return
        val cents = parseAmountCents(amountText)
        if (cents == null || cents <= 0) {
            error = "Informe um valor válido, como 45,90 (até R$ 10.000.000,00)"
            return
        }
        if (description.isBlank()) {
            error = "Informe uma descrição"
            return
        }
        val repete = recorrente && type == TransactionType.EXPENSE
        val dia = diaRecorrente.toIntOrNull()?.takeIf { it in 1..31 }
        if (repete && dia == null) {
            error = "Informe o dia do mês, de 1 a 31"
            return
        }
        error = null
        saving = true
        val millis = date.atTime(time).atZone(zone).toInstant().toEpochMilli()
        viewModelScope.launch {
            try {
                val txId = gravar(cents, millis)
                if (txId == null) {
                    saving = false
                    error = "Este lançamento foi apagado enquanto você editava. Nada foi salvo."
                    return@launch
                }
                if (repete && dia != null) {
                    val gasto = GastoRecorrente(txId, description, cents, category, YearMonth.from(date))
                    treinador.marcarRecorrente(contaId, gastoAntes, gasto, dia, YearMonth.now(zone))
                } else {
                    // desmarcou (ou virou ganho): os próximos meses param, o histórico fica
                    contaId?.let { treinador.pausarConta(it) }
                }
                // o mascote do Resumo reage ao voltar: ganho -> comemora, gasto alto -> assusta
                MascotEventBus.post(MascotEvents.forTransaction(type == TransactionType.INCOME, cents))
            } catch (e: kotlinx.coroutines.CancellationException) {
                throw e
            } catch (e: Exception) {
                saving = false
                error = "Não foi possível salvar. Tente de novo."
                return@launch
            }
            // saving continua true: a tela está fechando e um segundo toque não pode duplicar
            onDone()
        }
    }

    /** Grava o lançamento e devolve o id; null se ele foi apagado nesse meio tempo. */
    private suspend fun gravar(cents: Long, millis: Long): String? {
        val o = original
        if (o == null && id != null) return null
        if (o == null) {
            val novo = TransactionEntity(
                amountCents = cents,
                type = type,
                description = description.trim(),
                category = category,
                person = person.trim().ifBlank { "Eu" },
                bankName = null,
                source = TxSource.MANUAL,
                status = TxStatus.CONFIRMED,
                occurredAtMillis = millis,
                note = note.trim().ifBlank { null },
            )
            repository.addManual(novo)
            // se a conta fixa falhar e a pessoa tocar em Salvar de novo, edita este em vez de criar outro
            original = novo
            return novo.id
        }
        val gravou = repository.update(
            o.copy(
                amountCents = cents,
                type = type,
                description = description.trim(),
                category = category,
                person = person.trim().ifBlank { "Eu" },
                occurredAtMillis = millis,
                note = note.trim().ifBlank { null },
            ),
        )
        if (!gravou) return null
        if (o.status == TxStatus.PENDING_REVIEW) repository.confirm(o.id)
        nomes.lembrar(o.nomeOriginal, type, description, category)
        return o.id
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EditTransactionScreen(transactionId: String?, onClose: () -> Unit) {
    val vm = containerViewModel(key = "edit-${transactionId ?: "new"}") {
        EditViewModel(it.repository, it.prefs, it.treinador, it.nomes, transactionId)
    }
    var showDatePicker by rememberSaveable { mutableStateOf(false) }
    val focoValor = remember { FocusRequester() }
    val focusManager = LocalFocusManager.current
    // foco inicial no valor só ao criar (e só uma vez: não reabre o teclado a cada rotação)
    var focoPedido by rememberSaveable { mutableStateOf(false) }
    LaunchedEffect(vm.loading) {
        if (!vm.loading && transactionId == null && !focoPedido) {
            focoPedido = true
            try { focoValor.requestFocus() } catch (_: IllegalStateException) { }
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(if (transactionId == null) "Novo lançamento" else "Editar lançamento") },
                navigationIcon = {
                    IconButton(onClick = onClose) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Voltar")
                    }
                },
            )
        },
    ) { padding ->
        if (vm.loading) {
            Box(Modifier.fillMaxSize().padding(padding), contentAlignment = Alignment.Center) {
                Text("Carregando...")
            }
            return@Scaffold
        }
        Column(
            modifier = Modifier
                .padding(padding)
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
                SegmentedButton(
                    selected = vm.type == TransactionType.EXPENSE,
                    onClick = { vm.onTypeChange(TransactionType.EXPENSE) },
                    shape = SegmentedButtonDefaults.itemShape(index = 0, count = 2),
                ) { Text("Gasto") }
                SegmentedButton(
                    selected = vm.type == TransactionType.INCOME,
                    onClick = { vm.onTypeChange(TransactionType.INCOME) },
                    shape = SegmentedButtonDefaults.itemShape(index = 1, count = 2),
                ) { Text("Ganho") }
            }

            OutlinedTextField(
                value = vm.amountText,
                onValueChange = { text ->
                    vm.amountText = text.filter { it.isDigit() || it == ',' || it == '.' }.take(14)
                },
                label = { Text("Valor") },
                prefix = { Text("R$ ") },
                singleLine = true,
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal, imeAction = ImeAction.Next),
                modifier = Modifier.fillMaxWidth().focusRequester(focoValor),
            )

            OutlinedTextField(
                value = vm.description,
                onValueChange = vm::onDescriptionChange,
                label = { Text("Descrição") },
                singleLine = true,
                keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Sentences, imeAction = ImeAction.Next),
                modifier = Modifier.fillMaxWidth(),
            )

            CategoryDropdown(
                selected = vm.category,
                onSelected = vm::onCategoryChange,
                modifier = Modifier.fillMaxWidth(),
            )

            OutlinedTextField(
                value = vm.person,
                onValueChange = { vm.person = it },
                label = { Text("Pessoa") },
                singleLine = true,
                keyboardOptions = KeyboardOptions(capitalization = KeyboardCapitalization.Words, imeAction = ImeAction.Done),
                keyboardActions = KeyboardActions(onDone = { focusManager.clearFocus() }),
                modifier = Modifier.fillMaxWidth(),
            )

            OutlinedTextField(
                value = vm.date.formatBR(),
                onValueChange = {},
                readOnly = true,
                label = { Text("Data") },
                trailingIcon = {
                    IconButton(onClick = { showDatePicker = true }) {
                        Icon(Icons.Filled.DateRange, contentDescription = "Escolher data")
                    }
                },
                modifier = Modifier.fillMaxWidth(),
            )

            if (vm.type == TransactionType.EXPENSE) {
                CaixaRecorrente(vm)
            } else if (vm.eraRecorrente) {
                Text("Como virou ganho, deixa de repetir todo mês.", style = MaterialTheme.typography.bodySmall)
            }

            OutlinedTextField(
                value = vm.note,
                onValueChange = { vm.note = it },
                label = { Text("Observação (opcional)") },
                minLines = 2,
                modifier = Modifier.fillMaxWidth(),
            )

            vm.error?.let {
                Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodyMedium)
            }

            Button(
                onClick = { vm.save(onClose) },
                enabled = !vm.saving,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text(if (vm.saving) "Salvando..." else "Salvar")
            }
        }
    }

    if (showDatePicker) {
        val pickerState = rememberDatePickerState(
            initialSelectedDateMillis = vm.date.atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli(),
        )
        DatePickerDialog(
            onDismissRequest = { showDatePicker = false },
            confirmButton = {
                TextButton(onClick = {
                    pickerState.selectedDateMillis?.let { ms ->
                        vm.date = Instant.ofEpochMilli(ms).atZone(ZoneOffset.UTC).toLocalDate()
                    }
                    showDatePicker = false
                }) { Text("OK") }
            },
            dismissButton = { TextButton(onClick = { showDatePicker = false }) { Text("Cancelar") } },
        ) {
            DatePicker(state = pickerState)
        }
    }
}

/** "Repete todo mês" + dia. Marcar cria a conta fixa; desmarcar pausa (o que já foi lançado fica). */
@Composable
private fun CaixaRecorrente(vm: EditViewModel) {
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(
            Modifier.fillMaxWidth().heightIn(min = 48.dp)
                .toggleable(value = vm.recorrente, role = Role.Checkbox, onValueChange = { vm.recorrente = it }),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Checkbox(checked = vm.recorrente, onCheckedChange = null)
            Column(Modifier.weight(1f).padding(start = 12.dp)) {
                Text("Repete todo mês", style = MaterialTheme.typography.bodyLarge)
                Text(
                    when {
                        vm.recorrente -> "Eu lembro você antes do dia. Fica em Planejar › Contas fixas."
                        vm.eraRecorrente -> "Ao salvar, os próximos meses param. O que já foi lançado continua."
                        else -> "Aluguel, escola, internet: marque para não esquecer."
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        if (vm.recorrente) CampoNumero(vm.diaRecorrente, { vm.diaRecorrente = it }, "Todo dia (1 a 31)")
    }
}
