package br.casal.gastos.ui.screens

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material3.Button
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
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.CategoryGuesser
import br.casal.gastos.core.TransactionType
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.mascot.MascotEventBus
import br.casal.gastos.mascot.MascotEvents
import br.casal.gastos.ui.CategoryDropdown
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.containerViewModel
import br.casal.gastos.ui.formatBR
import br.casal.gastos.ui.parseAmountCents
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId
import java.time.ZoneOffset

class EditViewModel(
    private val repository: TransactionRepository,
    private val prefs: UserPrefs,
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

    private var original: TransactionEntity? = null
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
        error = null
        saving = true
        val millis = date.atTime(time).atZone(zone).toInstant().toEpochMilli()
        viewModelScope.launch {
            try {
                gravar(cents, millis)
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

    private suspend fun gravar(cents: Long, millis: Long) {
        run {
            val o = original
            if (o == null) {
                repository.addManual(
                    TransactionEntity(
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
                    ),
                )
            } else {
                repository.update(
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
                if (o.status == TxStatus.PENDING_REVIEW) repository.confirm(o.id)
            }
            // o mascote do Resumo reage ao voltar: ganho -> comemora, gasto alto -> assusta
            MascotEventBus.post(MascotEvents.forTransaction(type == TransactionType.INCOME, cents))
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EditTransactionScreen(transactionId: String?, onClose: () -> Unit) {
    val vm = containerViewModel(key = "edit-${transactionId ?: "new"}") {
        EditViewModel(it.repository, it.prefs, transactionId)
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
