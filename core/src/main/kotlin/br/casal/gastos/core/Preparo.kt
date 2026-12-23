package br.casal.gastos.core

/** O que ainda falta ligar para o app funcionar por completo (cartão "Falta ligar" do Resumo), do mais ao menos importante. */
enum class PassoPreparo { LER_BANCO, AVISOS, CASAL, NOME }

object Preparo {
    /** Nome gravado nos lançamentos enquanto a pessoa não diz o dela. */
    const val NOME_PADRAO = "Eu"

    fun semNome(nome: String): Boolean = nome.isBlank() || nome.trim().equals(NOME_PADRAO, ignoreCase = true)

    /**
     * Passos pendentes. O que a pessoa desligou de propósito não é cobrado: captura desligada nos Ajustes tira LER_BANCO,
     * todos os lembretes desligados tiram AVISOS, e os nomes em [dispensados] ("Agora não") também saem.
     */
    fun faltam(
        acessoAoBanco: Boolean,
        capturaLigada: Boolean,
        podeAvisar: Boolean,
        algumLembreteLigado: Boolean,
        sincronizacaoDisponivel: Boolean,
        temCasa: Boolean,
        nome: String,
        dispensados: Set<String> = emptySet(),
    ): List<PassoPreparo> = buildList {
        if (capturaLigada && !acessoAoBanco) add(PassoPreparo.LER_BANCO)
        if (algumLembreteLigado && !podeAvisar) add(PassoPreparo.AVISOS)
        if (sincronizacaoDisponivel && !temCasa) add(PassoPreparo.CASAL)
        if (semNome(nome)) add(PassoPreparo.NOME)
    }.filter { it.name !in dispensados }
}
