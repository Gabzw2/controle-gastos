package br.casal.gastos.ui.screens

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.flatMapLatest
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import java.time.YearMonth
import java.time.ZoneId

/** Mês selecionado + lançamentos confirmados desse mês. Usado por Resumo e Lançamentos. */
class MonthViewModel(private val repository: TransactionRepository) : ViewModel() {
    private val _month = MutableStateFlow(YearMonth.now())
    val month: StateFlow<YearMonth> = _month

    @OptIn(ExperimentalCoroutinesApi::class)
    val transactions: StateFlow<List<TransactionEntity>> = _month
        .flatMapLatest { m ->
            val zone = ZoneId.systemDefault()
            val from = m.atDay(1).atStartOfDay(zone).toInstant().toEpochMilli()
            val to = m.plusMonths(1).atDay(1).atStartOfDay(zone).toInstant().toEpochMilli() - 1
            repository.observeConfirmed(from, to)
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun shift(deltaMonths: Long) {
        _month.value = _month.value.plusMonths(deltaMonths)
    }

    fun delete(id: String) {
        viewModelScope.launch { repository.delete(id) }
    }
}
