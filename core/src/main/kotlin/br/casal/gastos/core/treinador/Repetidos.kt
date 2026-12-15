package br.casal.gastos.core.treinador

import java.text.Normalizer

/** Dívida, conta fixa ou meta, vista só para achar repetidos depois de juntar dois celulares numa casa. */
data class ItemCasa(val tipo: String, val id: String, val nome: String, val valorCents: Long)

/**
 * Ao entrar numa casa, os dois celulares podem ter cadastrado a mesma dívida/conta/meta. Aqui só se ACHA os
 * repetidos (mesmo tipo, mesmo nome normalizado e mesmo valor): apagar é decisão do casal.
 */
object Repetidos {
    private val naoAlfanumerico = Regex("[^a-z0-9]+")

    fun normalizar(nome: String): String =
        Normalizer.normalize(nome, Normalizer.Form.NFD)
            .replace(Regex("\\p{M}+"), "")
            .lowercase()
            .replace(naoAlfanumerico, " ")
            .trim()

    fun grupos(itens: List<ItemCasa>): List<List<ItemCasa>> =
        itens.filter { normalizar(it.nome).isNotEmpty() }
            .groupBy { Triple(it.tipo, normalizar(it.nome), it.valorCents) }
            .values.filter { it.size > 1 }
}
