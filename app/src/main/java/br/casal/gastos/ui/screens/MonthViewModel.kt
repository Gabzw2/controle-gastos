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

/**
 * Limites do mês para a consulta do DAO: início do mês e o ÚLTIMO instante do mês (início do mês seguinte - 1 ms).
 * O DAO está sendo ajustado para incluir o último milissegundo (limite superior inclusivo); por isso o segundo
 * valor é o último instante do mês, e não o início do mês seguinte (que contaria o lançamento da meia-noite duas vezes).
 */
fun limitesDoMes(mes: YearMonth, zona: ZoneId): Pair<Long, Long> {
    val inicio = mes.atDay(1).atStartOfDay(zona).toInstant().toEpochMilli()
    val proximo = mes.plusMonths(1).atDay(1).atStartOfDay(zona).toInstant().toEpochMilli()
    return inicio to (proximo - 1)
}

/** Mês selecionado + lançamentos confirmados desse mês. Usado por Resumo e Lançamentos. */
class MonthViewModel(private val repository: TransactionRepository) : ViewModel() {
    /** Mês "de hoje" conhecido; muda quando o app fica aberto na virada do mês. */
    private var mesDeHoje: YearMonth = YearMonth.now(ZoneId.systemDefault())
    private val _month = MutableStateFlow(mesDeHoje)
    val month: StateFlow<YearMonth> = _month

    /** Lançamentos do mês JÁ CARREGADOS, junto com o mês a que pertencem; null até a 1ª leitura do banco. */
    @OptIn(ExperimentalCoroutinesApi::class)
    val carregado: StateFlow<MesCarregado?> = _month
        .flatMapLatest { m ->
            val (from, to) = limitesDoMes(m, ZoneId.systemDefault())
            repository.observeConfirmed(from, to).map { MesCarregado(m, it) }
        }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), null)

    val transactions: StateFlow<List<TransactionEntity>> = carregado
        .map { it?.itens ?: emptyList() }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    fun shift(deltaMonths: Long) {
        _month.value = _month.value.plusMonths(deltaMonths)
    }

    /**
     * Chamar ao voltar ao primeiro plano: se o mês virou com o app aberto e o usuário ainda estava
     * olhando o mês "de hoje", acompanha o novo mês. Quem navegou para outro mês continua nele.
     */
    fun atualizarMesAtual() {
        val agora = YearMonth.now(ZoneId.systemDefault())
        if (agora == mesDeHoje) return
        if (_month.value == mesDeHoje) _month.value = agora
        mesDeHoje = agora
    }

    fun delete(id: String) {
        viewModelScope.launch { repository.delete(id) }
    }
}
