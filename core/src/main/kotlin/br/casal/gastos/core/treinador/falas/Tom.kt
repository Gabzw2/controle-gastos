package br.casal.gastos.core.treinador.falas

import java.text.Normalizer

/**
 * Tom do treinador: acolhedor, nunca dá bronca. Toda fala, notificação e resumo passa por [ok] nos testes.
 * Frases sobre números ruins usam três peças: o fato sem adjetivo, um acolhimento e um próximo passo pequeno.
 */
object Tom {
    /** Palavras e trechos que não podem aparecer (comparação sem acento e sem maiúsculas). */
    val PROIBIDAS: List<String> = listOf(
        "culpa", "culpado", "demais", "errado", "erro seu", "vergonha", "irrespons", "bronca",
        "péssimo", "horrível", "fracass", "nunca vai", "de novo?", "estourou", "⚠️",
    )

    private val MARCAS = Regex("\\p{M}+")
    private val normalizadas: List<String> by lazy { PROIBIDAS.map { normalizar(it) } }

    internal fun normalizar(s: String): String =
        Normalizer.normalize(s.lowercase(), Normalizer.Form.NFD).replace(MARCAS, "")

    /** true quando o texto não tem nenhuma das [PROIBIDAS]. O "⚠️" também é pego sem o seletor de variação. */
    fun ok(texto: String): Boolean {
        val t = normalizar(texto)
        if (t.contains('⚠')) return false
        return normalizadas.none { it.isNotEmpty() && t.contains(it) }
    }

    /** A primeira palavra proibida encontrada (para a mensagem do teste), ou null. */
    fun primeiraProibida(texto: String): String? {
        val t = normalizar(texto)
        if (t.contains('⚠')) return "⚠️"
        return PROIBIDAS.firstOrNull { val n = normalizar(it); n.isNotEmpty() && t.contains(n) }
    }
}
