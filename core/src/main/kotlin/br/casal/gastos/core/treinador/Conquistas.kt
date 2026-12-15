package br.casal.gastos.core.treinador

/**
 * Conquistas e o extra que cada uma libera.
 *
 * Decisão do coordenador: nada que hoje é livre ganha cadeado. Skins (inclusive as cósmicas) e a escolha manual de
 * estação continuam liberadas; [bloqueio] devolve null para elas. As conquistas liberam só extras NOVOS, no formato
 * "<tipo>:<código>": `titulo:` (título exibido sob o nome), `moldura:` (moldura do palco/cartão) e `emblema:`
 * (emblema no cartão do treinador). [recompensa] null = só medalha. Toda conquista também rende comemoração do mascote.
 */
enum class Conquista(val titulo: String, val comoGanhar: String, val recompensa: String?) {
    PRIMEIRO_PASSO("Primeiro passo", "Faça o primeiro check-in do dia", "moldura:broto"),
    TRES_DIAS("Três dias seguidos", "Chegue a 3 dias seguidos de check-in", "emblema:chama"),
    SEMANA_CHEIA("Semana cheia", "Chegue a 7 dias seguidos de check-in", "moldura:aurora"),
    MES_FIRME("Mês firme", "Chegue a 30 dias seguidos de check-in", "titulo:Constante"),
    CORAGEM("Coragem", "Cadastre uma dívida para montar o plano", "emblema:coracao_valente"),
    PRIMEIRO_PAGAMENTO("Primeiro pagamento", "Registre um pagamento de dívida", "emblema:primeira_parcela"),
    DIVIDA_QUITADA("Dívida quitada", "Quite uma dívida", "moldura:corrente_partida"),
    LIVRE("Livre", "Quite todas as dívidas cadastradas", "titulo:Livre de dívidas"),
    RESERVA_25("Reserva a caminho", "Chegue a 25% da reserva de emergência", "emblema:cofrinho"),
    RESERVA_CHEIA("Reserva cheia", "Complete a reserva de emergência", "moldura:escudo"),
    META_CUMPRIDA("Meta cumprida", "Complete uma meta", "emblema:trofeu"),
    DENTRO_DO_LIMITE("Dentro do limite", "Feche um mês com todos os limites respeitados", "titulo:Mestre dos envelopes"),
    TRES_SEM_GASTO("Três dias sem gastar", "Tenha 3 dias sem gasto variável no mês", null),
    ESPEROU_24H("Esperou 24 h", "Decida um desejo depois de esperar 24 h", null),
    PRIMEIRO_PRINT("Primeiro print", "Leia um print de comprovante ou extrato", null),
    SE_CONHECENDO("Se conhecendo", "Responda o motivo de 10 gastos", null),
}

data class FatosConquista(
    val checkins: Int,
    val recordeSequencia: Int,
    val dividasCadastradas: Int,
    val pagamentos: Int,
    val dividasQuitadas: Int,
    val dividasAtivas: Int,
    val reservaPct: Int,
    val metasConcluidas: Int,
    val mesesDentroDosLimites: Int,
    val diasSemGasto: Int,
    val desejosEsperados: Int,
    val printsLidos: Int,
    val motivosRespondidos: Int,
)

object Conquistas {

    fun avaliar(f: FatosConquista): Set<Conquista> = buildSet {
        if (f.checkins >= 1) add(Conquista.PRIMEIRO_PASSO)
        if (f.recordeSequencia >= 3) add(Conquista.TRES_DIAS)
        if (f.recordeSequencia >= 7) add(Conquista.SEMANA_CHEIA)
        if (f.recordeSequencia >= 30) add(Conquista.MES_FIRME)
        if (f.dividasCadastradas >= 1) add(Conquista.CORAGEM)
        if (f.pagamentos >= 1) add(Conquista.PRIMEIRO_PAGAMENTO)
        if (f.dividasQuitadas >= 1) add(Conquista.DIVIDA_QUITADA)
        if (f.dividasQuitadas >= 1 && f.dividasAtivas == 0) add(Conquista.LIVRE)
        if (f.reservaPct >= 25) add(Conquista.RESERVA_25)
        if (f.reservaPct >= 100) add(Conquista.RESERVA_CHEIA)
        if (f.metasConcluidas >= 1) add(Conquista.META_CUMPRIDA)
        if (f.mesesDentroDosLimites >= 1) add(Conquista.DENTRO_DO_LIMITE)
        if (f.diasSemGasto >= 3) add(Conquista.TRES_SEM_GASTO)
        if (f.desejosEsperados >= 1) add(Conquista.ESPEROU_24H)
        if (f.printsLidos >= 1) add(Conquista.PRIMEIRO_PRINT)
        if (f.motivosRespondidos >= 10) add(Conquista.SE_CONHECENDO)
    }

    /** Conquista pelo código gravado (nome do enum); null se desconhecido. */
    fun porCodigo(codigo: String): Conquista? = Conquista.entries.firstOrNull { it.name == codigo }

    /** Extras liberados: recompensas das conquistas ganhas + [legado] (o que já era usado; nunca é tirado). */
    fun liberadas(conquistas: Set<String>, legado: Set<String>): Set<String> =
        conquistas.mapNotNull { porCodigo(it)?.recompensa }.toSet() + legado

    /** Conquista que libera [item]; null = item livre (skins, estações e tudo que já existia antes do treinador). */
    fun bloqueio(item: String): Conquista? = Conquista.entries.firstOrNull { it.recompensa == item }

    fun estaLiberado(item: String, conquistas: Set<String>, legado: Set<String>): Boolean =
        bloqueio(item) == null || item in liberadas(conquistas, legado)

    /** "moldura:broto" -> "Moldura broto"; para exibir quando a UI não tiver nome próprio. */
    fun descreverRecompensa(item: String): String {
        val tipo = item.substringBefore(':')
        val nome = item.substringAfter(':').replace('_', ' ')
        return when (tipo) {
            "titulo" -> "Título \"$nome\""
            "moldura" -> "Moldura $nome"
            "emblema" -> "Emblema $nome"
            else -> nome
        }
    }
}
