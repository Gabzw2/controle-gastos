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
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import java.time.YearMonth
import java.time.ZoneId

/** Lançamentos confirmados de [mes]. */
data class MesCarregado(val mes: YearMonth, val itens: List<TransactionEntity>)

/** Mês selecionado + lançamentos confirmados desse mês. Usado por Resumo e Lançamentos. */
class MonthViewModel(private val repository: TransactionRepository) : ViewModel() {
    private val _month = MutableStateFlow(YearMonth.now())
    val month: StateFlow<YearMonth> = _month

    /** Lançamentos do mês JÁ CARREGADOS, junto com o mês a que pertencem; null até a 1ª leitura do banco. */
    @OptIn(ExperimentalCoroutinesApi::class)
    val carregado: StateFlow<MesCarregado?> = _month
        .flatMapLatest { m ->
            val zone = ZoneId.systemDefault()
            val from = m.atDay(1).atStartOfDay(zone).toInstant().toEpochMilli()
            // fim exclusivo: o DAO já filtra com occurredAtMillis < to
            val to = m.plusMonths(1).atDay(1).atStartOfDay(zone).toInstant().toEpochMilli()
            repository.observeConfirmed(from, to).map { MesCarregado(m, it) }
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    val transactions: StateFlow<List<TransactionEntity>> = carregado
        .map { it?.itens ?: emptyList() }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun shift(deltaMonths: Long) {
        _month.value = _month.value.plusMonths(deltaMonths)
    }

    fun delete(id: String) {
        viewModelScope.launch { repository.delete(id) }
    }
}
