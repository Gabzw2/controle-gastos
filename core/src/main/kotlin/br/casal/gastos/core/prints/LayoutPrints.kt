package br.casal.gastos.core.prints

/**
 * O ML Kit devolve colunas (descrição à esquerda, valor à direita) como linhas separadas. Aqui elas voltam a ser
 * a linha que o olho vê: caixas cujo centro vertical difere menos de 0,6 x a altura mediana entram na mesma linha,
 * ordenadas da esquerda para a direita e unidas por dois espaços; as linhas saem de cima para baixo.
 */
object LayoutPrints {
    private const val TOLERANCIA = 0.6

    fun linhasVisuais(linhas: List<LinhaOcr>): List<String> {
        val validas = linhas.filter { it.texto.isNotBlank() && it.base >= it.topo }
        if (validas.isEmpty()) return emptyList()
        val alturas = validas.map { (it.base - it.topo).coerceAtLeast(1) }.sorted()
        val mediana = alturas[alturas.size / 2].toDouble()
        val limite = TOLERANCIA * mediana

        class Grupo(val caixas: MutableList<LinhaOcr>, var somaCentros: Double) {
            val centro get() = somaCentros / caixas.size
        }
        val grupos = mutableListOf<Grupo>()
        for (c in validas.sortedWith(compareBy({ centro(it) }, { it.esq }))) {
            val alvo = grupos.lastOrNull()?.takeIf { kotlin.math.abs(it.centro - centro(c)) < limite }
            if (alvo != null) {
                alvo.caixas += c
                alvo.somaCentros += centro(c)
            } else {
                grupos += Grupo(mutableListOf(c), centro(c))
            }
        }
        return grupos
            .sortedBy { g -> g.caixas.minOf { it.topo } }
            .map { g -> g.caixas.sortedBy { it.esq }.joinToString("  ") { it.texto.trim() } }
    }

    private fun centro(c: LinhaOcr): Double = (c.topo + c.base) / 2.0
}
