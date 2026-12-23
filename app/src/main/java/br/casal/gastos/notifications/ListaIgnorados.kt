package br.casal.gastos.notifications

enum class MotivoIgnorado { NAO_RECONHECIDO, REPETIDO, ERRO }

/** Um aviso que não virou lançamento. De propósito sem título, texto, nome nem valor. */
data class Ignorado(val quandoMillis: Long, val banco: String, val motivo: MotivoIgnorado)

/** Lista (mais novo primeiro) guardada como uma linha de texto por aviso. */
object ListaIgnorados {
    const val MAXIMO = 50

    /** O mesmo aviso (banco e hora) visto de novo não entra outra vez. */
    fun somar(atual: List<Ignorado>, novo: Ignorado): List<Ignorado> =
        if (atual.any { it.banco == novo.banco && it.quandoMillis == novo.quandoMillis }) atual
        else (listOf(novo) + atual).take(MAXIMO)

    fun escrever(lista: List<Ignorado>): String =
        lista.joinToString("\n") { "${it.quandoMillis}|${it.banco}|${it.motivo.name}" }

    fun ler(texto: String): List<Ignorado> = texto.split('\n').mapNotNull { linha ->
        val p = linha.split('|')
        if (p.size != 3) return@mapNotNull null
        val quando = p[0].toLongOrNull() ?: return@mapNotNull null
        val motivo = MotivoIgnorado.entries.firstOrNull { it.name == p[2] } ?: return@mapNotNull null
        Ignorado(quando, p[1], motivo)
    }
}
