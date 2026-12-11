package br.casal.gastos.mascot

import br.casal.gastos.core.MoneyParser
import java.text.Normalizer

/** Números do mês usados para o agente falar. Valores em centavos. */
data class MascotMonth(
    val incomeCents: Long,
    val expenseCents: Long,
    val topCategory: String?,
    val topCategoryCents: Long,
    val pendingCount: Int,
) {
    val balanceCents: Long get() = incomeCents - expenseCents
}

/** Gera a fala do agente conforme a personalidade da skin. Textos curtos em pt-BR. */
object MascotTips {
    private enum class Mood { PENDING, EMPTY, NEGATIVE, POSITIVE }

    /** [seed] escolhe a variação (use um número estável durante a sessão). */
    fun tip(personality: String?, month: MascotMonth, seed: Int): String {
        val mood = when {
            month.pendingCount > 0 -> Mood.PENDING
            month.incomeCents == 0L && month.expenseCents == 0L -> Mood.EMPTY
            month.balanceCents < 0 -> Mood.NEGATIVE
            else -> Mood.POSITIVE
        }
        val lines = TEXTS[normalize(personality)]?.get(mood)
            ?: TEXTS.getValue("padrao").getValue(mood)
        val template = lines[Math.floorMod(seed, lines.size)]
        return fill(template, month)
    }

    private fun normalize(p: String?): String {
        val n = Normalizer.normalize(p.orEmpty().trim().lowercase(), Normalizer.Form.NFD)
            .replace(Regex("\\p{M}+"), "")
        val mapped = ALIASES[n] ?: n
        return if (mapped in TEXTS.keys) mapped else "padrao"
    }

    /** Personalidades das skins que reaproveitam o tom de outra. */
    private val ALIASES = mapOf(
        "calmo" to "fofo", "timido" to "fofo", "descolado" to "fofo", "festivo" to "fofo", "alegre" to "fofo", "sonhador" to "fofo", "sortudo" to "fofo",
        "poupador" to "nerd", "sabio" to "nerd", "mistico" to "nerd",
        "furtivo" to "detetive",
        "bravo" to "sombrio",
        "convencido" to "nobre", "rico" to "nobre",
    )

    private fun fill(t: String, m: MascotMonth): String = t
        .replace("{ganhos}", MoneyParser.formatBRL(m.incomeCents))
        .replace("{gastos}", MoneyParser.formatBRL(m.expenseCents))
        .replace("{saldo}", MoneyParser.formatBRL(m.balanceCents))
        .replace("{categoria}", m.topCategory ?: "as contas")
        .replace("{valorcat}", MoneyParser.formatBRL(m.topCategoryCents))
        .replace("{pendentes}", pendentes(m.pendingCount))

    private fun pendentes(n: Int) = if (n == 1) "1 lançamento" else "$n lançamentos"

    // Marcadores: {ganhos} {gastos} {saldo} {categoria} {valorcat} {pendentes}
    private val TEXTS: Map<String, Map<Mood, List<String>>> = mapOf(
        "fofo" to mapOf(
            Mood.PENDING to listOf(
                "Oi! Tenho {pendentes} esperando você olhar. Vamos juntinhos?",
                "Aquele cantinho \"A revisar\" tem {pendentes}. Me ajuda a arrumar?",
                "Prometo que é rapidinho: {pendentes} para conferir!",
            ),
            Mood.EMPTY to listOf(
                "O mês está tão quietinho... Que tal registrar o primeiro lançamento?",
                "Ainda não tem nada por aqui. Vem comigo começar?",
                "Tudo limpinho! Quando gastar ou ganhar, eu anoto com carinho.",
            ),
            Mood.NEGATIVE to listOf(
                "Ai, o saldo está em {saldo}. Calma, a gente ajeita juntos!",
                "Gastamos {gastos} e entrou {ganhos}. Vamos com cuidadinho?",
                "{categoria} pesou um pouquinho ({valorcat}). Um abraço e bora segurar!",
            ),
            Mood.POSITIVE to listOf(
                "Uhuu! Saldo de {saldo}. Estou muito orgulhoso de vocês!",
                "Entrou {ganhos} e saiu {gastos}. Que mês fofo!",
                "{categoria} foi o que mais pesou ({valorcat}), mas está tudo bem!",
                "Sobrou {saldo}! Merecemos um carinho.",
            ),
        ),
        "detetive" to mapOf(
            Mood.PENDING to listOf(
                "Caso aberto: {pendentes} aguardando seu veredito.",
                "Tenho {pendentes} suspeitos na fila. Hora de interrogar?",
                "Pista nova! {pendentes} precisam de revisão.",
            ),
            Mood.EMPTY to listOf(
                "Nenhuma pista neste mês. Os centavos estão escondidos?",
                "Sem evidências ainda. Registre algo e eu investigo.",
                "Cena do crime limpa: zero lançamentos.",
            ),
            Mood.NEGATIVE to listOf(
                "Elementar: gastos de {gastos} contra {ganhos}. Saldo {saldo}.",
                "O culpado é {categoria}: {valorcat} saíram dali.",
                "Alguém gastou demais. Saldo em {saldo}, e eu estou de olho.",
            ),
            Mood.POSITIVE to listOf(
                "Caso resolvido: sobraram {saldo}. Nada suspeito por aqui.",
                "Maior movimento em {categoria} ({valorcat}), mas nada fora da lei.",
                "Ganhos {ganhos}, gastos {gastos}. As contas fecham.",
            ),
        ),
        "sombrio" to mapOf(
            Mood.PENDING to listOf(
                "{pendentes} esperando no escuro. Revise antes que apodreçam.",
                "Seu dinheiro tem {pendentes} em limbo. Ele não vai se revisar sozinho.",
                "Ah, {pendentes} pendentes. Que tal um pouco de ordem no caos?",
            ),
            Mood.EMPTY to listOf(
                "Nada registrado. Um vazio... bem parecido com a carteira.",
                "Silêncio total. Nem o dinheiro apareceu para o velório.",
                "Zero lançamentos. Existencialmente tranquilo.",
            ),
            Mood.NEGATIVE to listOf(
                "Saldo {saldo}. A morte e os boletos são certos, mas dá para respirar.",
                "Gastou {gastos}, ganhou {ganhos}. Impressionante o talento para o abismo.",
                "{categoria} levou {valorcat}. Descanse em paz, dinheirinho.",
            ),
            Mood.POSITIVE to listOf(
                "Sobrou {saldo}. Suspeito, mas vou aceitar a alegria.",
                "Entrou {ganhos}. Até a escuridão sorri às vezes.",
                "{categoria} foi o vilão ({valorcat}), mas ainda sobrou {saldo}.",
            ),
        ),
        "nobre" to mapOf(
            Mood.PENDING to listOf(
                "Majestade, {pendentes} aguardam a sua real aprovação.",
                "Vossa Excelência tem {pendentes} a conferir no reino.",
                "O protocolo exige revisar {pendentes}. Com elegância, por favor.",
            ),
            Mood.EMPTY to listOf(
                "O tesouro do reino ainda não registrou movimentos neste mês.",
                "Nenhum decreto financeiro hoje. Digne-se a lançar algo.",
                "Os cofres estão em silêncio, Majestade.",
            ),
            Mood.NEGATIVE to listOf(
                "Perdoe-me, Majestade: saldo de {saldo}. É hora de contenção real.",
                "O reino gastou {gastos} e arrecadou {ganhos}. Um banquete a menos?",
                "{categoria} consumiu {valorcat} do tesouro. Inaceitável!",
            ),
            Mood.POSITIVE to listOf(
                "Excelente! O tesouro conta {saldo} de sobra.",
                "Arrecadamos {ganhos} e gastamos {gastos}. Reino próspero!",
                "Vossa gestão é digna de coroa: {saldo} no cofre.",
            ),
        ),
        "pirata" to mapOf(
            Mood.PENDING to listOf(
                "Arrr! {pendentes} no porão esperando o capitão olhar!",
                "Capitão, {pendentes} no mapa ainda sem rumo. Revise, marujo!",
                "Tem {pendentes} boiando por aí. Vamos pescar!",
            ),
            Mood.EMPTY to listOf(
                "Mar calmo, nenhum tesouro nem gasto. Lance algo, marujo!",
                "Sem saque neste mês ainda. Ergam as velas!",
                "O baú está vazio de registros. Yo-ho-ho!",
            ),
            Mood.NEGATIVE to listOf(
                "Tormenta à vista! Saldo de {saldo}. Segurem o leme!",
                "Gastamos {gastos} e só entrou {ganhos}. O navio faz água!",
                "{categoria} drenou {valorcat} do baú. Arrr!",
            ),
            Mood.POSITIVE to listOf(
                "Yo-ho-ho! O baú tem {saldo} de sobra!",
                "Saque de {ganhos} e {gastos} em rum e provisões. Bom mês!",
                "Rumo ao tesouro: {saldo} no cofre, marujo!",
            ),
        ),
        "nerd" to mapOf(
            Mood.PENDING to listOf(
                "Detectei {pendentes} com status \"pendente\". Pode dar o merge?",
                "Warning: {pendentes} aguardando revisão. Vamos fazer o debug?",
                "Fila de revisão: {pendentes}. Complexidade O(você).",
            ),
            Mood.EMPTY to listOf(
                "Base de dados vazia. SELECT * retornou 0 linhas.",
                "Nenhum lançamento este mês. Hora do primeiro commit?",
                "Array vazio []. Adicione um item para eu analisar.",
            ),
            Mood.NEGATIVE to listOf(
                "Saldo = ganhos ({ganhos}) - gastos ({gastos}) = {saldo}. Bug no orçamento!",
                "Overflow de gastos em {categoria}: {valorcat}. Precisa refatorar.",
                "Exception: SaldoNegativo ({saldo}). Vamos corrigir?",
            ),
            Mood.POSITIVE to listOf(
                "Build verde! Saldo de {saldo}, tudo compilando.",
                "Ganhos {ganhos} - gastos {gastos} = {saldo}. Resultado ótimo!",
                "Maior consumo de memória: {categoria} ({valorcat}). Estável, porém.",
            ),
        ),
        "padrao" to mapOf(
            Mood.PENDING to listOf(
                "Você tem {pendentes} para revisar.",
                "Há {pendentes} esperando sua conferência.",
                "Que tal revisar {pendentes} agora?",
            ),
            Mood.EMPTY to listOf(
                "Nada lançado neste mês ainda. Que tal começar?",
                "Sem movimentos por enquanto. Registre o primeiro!",
                "Mês em branco. Estou pronto quando você estiver.",
            ),
            Mood.NEGATIVE to listOf(
                "Atenção: o saldo do mês está em {saldo}.",
                "Gastos de {gastos} contra ganhos de {ganhos}. Vale dar uma segurada.",
                "{categoria} é a maior despesa: {valorcat}.",
            ),
            Mood.POSITIVE to listOf(
                "Ótimo! O saldo do mês está em {saldo}.",
                "Entraram {ganhos} e saíram {gastos}. Boa!",
                "Maior gasto: {categoria}, com {valorcat}.",
            ),
        ),
    )
}
