package br.casal.gastos.ui.screens

import android.content.Context
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update

/** O que a pessoa já respondeu sobre possíveis repetidos, só neste aparelho. */
class RepetidosResolvidos(context: Context) {
    private val prefs = context.applicationContext.getSharedPreferences("repetidos_resolvidos", Context.MODE_PRIVATE)

    /** Pares que são dois gastos de verdade. */
    fun pares(): Set<String> = ler(PARES)

    /** Lançamentos que já ficaram no lugar de um repetido: não acusam outro. */
    fun usados(): Set<String> = ler(USADOS)

    fun saoDois(par: String) = gravar(PARES, ler(PARES) + par)

    fun usar(chave: String) = gravar(USADOS, ler(USADOS) + chave)

    fun liberar(chave: String) = gravar(USADOS, ler(USADOS) - chave)

    private fun ler(nome: String): Set<String> =
        prefs.getString(nome, null)?.split('\n')?.toCollection(LinkedHashSet()) ?: emptySet()

    // só os últimos: a comparação olha poucos dias para trás
    private fun gravar(nome: String, valores: Set<String>) {
        prefs.edit().putString(nome, valores.toList().takeLast(300).joinToString("\n")).apply()
        _respostas.update { it + 1 }
    }

    companion object {
        private const val PARES = "pares"
        private const val USADOS = "usados"
        private val _respostas = MutableStateFlow(0)

        /** Sobe quando uma resposta muda, para a lista e o contador da aba refazerem as comparações. */
        val respostas: StateFlow<Int> = _respostas.asStateFlow()
    }
}
