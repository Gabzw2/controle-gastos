package br.casal.gastos.mascot

import java.text.Normalizer
import java.time.Instant
import java.time.ZoneId
import java.time.temporal.ChronoUnit

/*
 * Falas do mascote no Resumo: frases curtas em pt-BR geradas dos números do mês e dos últimos lançamentos.
 * Lógica PURA (sem Android / Compose), testada em MascotFalasTest. A tela só escolhe a próxima da lista e mostra no balão.
 *
 * Prioridade: com itens na fila "A revisar" a lista começa por um ALERTA (pergunta sobre o lançamento) e os alertas se
 * intercalam com as falas normais; sem fila não existe alerta. A personalidade da skin entra pelo [MascotTips].
 */

/** Lançamento reduzido ao que a fala precisa. Valores em centavos. */
data class FalaTx(
    val id: String,
    val centavos: Long,
    val receita: Boolean,
    val descricao: String,
    val categoria: String,
    val quando: Long,
    val banco: String? = null,
)

data class FalasEntrada(
    val mes: MascotMonth,
    /** Lançamentos confirmados do mês, do mais novo para o mais antigo. */
    val recentes: List<FalaTx>,
    /** Fila "A revisar" (dúvida / maquininha desconhecida). */
    val pendentes: List<FalaTx>,
    val agoraMillis: Long,
    val zona: ZoneId = ZoneId.systemDefault(),
    val personalidade: String? = null,
    /** Total REAL da fila "A revisar" ([pendentes] pode vir cortada, ex.: só os 10 primeiros). */
    val pendentesTotal: Int = pendentes.size,
)

enum class FalaTipo { ALERTA, GASTO, GANHO, CATEGORIA, SALDO, PERSONALIDADE, DICA, VAZIO }

/** [txId] = lançamento relacionado (o toque no balão abre ele); alerta leva para a tela "A revisar". */
data class Fala(val texto: String, val tipo: FalaTipo, val txId: String? = null) {
    val alerta: Boolean get() = tipo == FalaTipo.ALERTA
}

object MascotFalas {

    /** "R$ 42,90"; valor redondo perde os centavos ("R$ 3.200"); negativo vira "-R$ 120". */
    fun valor(centavos: Long): String {
        val neg = centavos < 0
        val abs = if (centavos == Long.MIN_VALUE) Long.MAX_VALUE else kotlin.math.abs(centavos)
        val reais = (abs / 100).toString().reversed().chunked(3).joinToString(".").reversed()
        val c = abs % 100
        val corpo = if (c == 0L) "R$ $reais" else "R$ $reais,${c.toString().padStart(2, '0')}"
        return if (neg) "-$corpo" else corpo
    }

    /** Nome curto para caber no balão (descrição do banco costuma ser longa). */
    fun nomeCurto(texto: String, max: Int = 24): String {
        val t = texto.trim().replace(ESPACOS, " ")
        return if (t.length <= max) t else t.take(max - 1).trimEnd() + "…"
    }

    private val MARCAS = Regex("\\p{M}+")
    private val ESPACOS = Regex("\\s+")

    private fun semAcento(s: String): String =
        Normalizer.normalize(s.lowercase(), Normalizer.Form.NFD).replace(MARCAS, "")

    /** Emoji da categoria (vazio quando não há um bom). */
    fun emoji(categoria: String): String = when (semAcento(categoria)) {
        "mercado" -> "🛒"
        "alimentacao" -> "🍔"
        "transporte" -> "🚗"
        "moradia" -> "🏠"
        "saude" -> "💊"
        "lazer" -> "🎬"
        "assinaturas" -> "📺"
        "compras" -> "🛍️"
        "educacao" -> "📚"
        "pets" -> "🐾"
        "transferencias" -> "🔁"
        "salario" -> "💰"
        "rendimentos" -> "📈"
        else -> ""
    }

    private fun comEmoji(texto: String, emoji: String) = if (emoji.isEmpty()) texto else "$texto $emoji"

    /** Espaço não separável: o emoji não pode ficar sozinho na última linha do balão. */
    const val NBSP = '\u00A0'

    /** Troca o espaço comum antes de cada emoji por [NBSP], colando-o à palavra anterior. */
    fun colarEmoji(texto: String): String {
        if (texto.isEmpty()) return texto
        val sb = StringBuilder(texto.length)
        var i = 0
        while (i < texto.length) {
            val c = texto[i]
            if (c == ' ' && i + 1 < texto.length && ehEmoji(texto.codePointAt(i + 1))) sb.append(NBSP) else sb.append(c)
            i++
        }
        return sb.toString()
    }

    private fun ehEmoji(cp: Int): Boolean =
        cp >= 0x1F000 || cp in 0x2600..0x27BF || cp in 0x2B00..0x2BFF || cp in 0x2190..0x21FF || cp in 0x2300..0x23FF

    /** "hoje", "ontem", "há 3 dias" ou "dia 12". */
    fun quando(txMillis: Long, agoraMillis: Long, zona: ZoneId): String {
        val dia = Instant.ofEpochMilli(txMillis).atZone(zona).toLocalDate()
        val hoje = Instant.ofEpochMilli(agoraMillis).atZone(zona).toLocalDate()
        return when (val d = ChronoUnit.DAYS.between(dia, hoje)) {
            0L -> "hoje"
            1L -> "ontem"
            in 2L..6L -> "há $d dias"
            else -> "dia ${dia.dayOfMonth}"
        }
    }

    /** Lista de falas (nunca vazia). [seed] só muda a variação/ordem; o mesmo seed dá sempre a mesma lista. */
    fun gerar(e: FalasEntrada, seed: Int = 0): List<Fala> {
        val alertas = alertas(e, seed)
        val normais = normais(e, seed)
        val out = ArrayList<Fala>(alertas.size + normais.size)
        var ia = 0
        var inn = 0
        while (ia < alertas.size || inn < normais.size) {
            if (ia < alertas.size) out += alertas[ia++]
            if (inn < normais.size) out += normais[inn++]
        }
        return out
            .filter { it.texto.isNotBlank() }
            .map { if (it.texto.indexOf(' ') >= 0) it.copy(texto = colarEmoji(it.texto.trim())) else it }
            .distinctBy { it.texto }
            .ifEmpty { listOf(Fala("Estou por aqui se precisar!", FalaTipo.DICA)) }
    }

    // ---- alertas ----

    private fun alertas(e: FalasEntrada, seed: Int): List<Fala> {
        if (e.pendentes.isEmpty() && e.pendentesTotal <= 0) return emptyList()
        val out = ArrayList<Fala>()
        e.pendentes.take(MAX_ALERTAS).forEachIndexed { i, tx ->
            val v = valor(tx.centavos)
            val nome = nomeCurto(tx.descricao.ifBlank { tx.banco ?: "sem nome" })
            val k = Math.floorMod(i + seed, 3)
            val texto = if (tx.receita) when (k) {
                0 -> "Entrou $v de '$nome'. De onde veio? 🤔"
                1 -> "Recebi um aviso de $v de '$nome'. Me conta o que foi?"
                else -> "Ei! $v de '$nome' caíram aí. Foi o quê? 🔍"
            } else when (k) {
                0 -> "Gastou $v em '$nome'? Me diz o que foi 🤔"
                1 -> "Não reconheci esse gasto de $v em '$nome'. Foi o quê?"
                else -> "Ei! $v em '$nome': pode me contar o que foi? 🔍"
            }
            out += Fala(texto, FalaTipo.ALERTA, tx.id)
        }
        val total = maxOf(e.pendentesTotal, e.pendentes.size)
        if (total > MAX_ALERTAS) {
            out += Fala("Tem $total lançamentos esperando na fila \"A revisar\" ⚠️", FalaTipo.ALERTA)
        }
        return out
    }

    // ---- falas normais ----

    private fun normais(e: FalasEntrada, seed: Int): List<Fala> {
        val m = e.mes
        val porTipo = ArrayList<List<Fala>>()

        val gastos = e.recentes.filter { !it.receita }
        porTipo += gastos.take(2).mapIndexed { i, tx ->
            val v = valor(tx.centavos)
            val nome = nomeCurto(tx.descricao.ifBlank { tx.categoria })
            val q = quando(tx.quando, e.agoraMillis, e.zona)
            val em = emoji(tx.categoria)
            val texto = if ((i + seed) % 2 == 0) comEmoji("Você gastou $v em $nome $q", em)
            else comEmoji("$nome: $v $q. Anotado!", em)
            Fala(texto, FalaTipo.GASTO, tx.id)
        }

        val ganhos = e.recentes.filter { it.receita }
        porTipo += ganhos.take(2).mapIndexed { i, tx ->
            val v = valor(tx.centavos)
            val nome = nomeCurto(tx.descricao.ifBlank { tx.categoria })
            val q = quando(tx.quando, e.agoraMillis, e.zona)
            val texto = if ((i + seed) % 2 == 0) "Entrou $v de $nome! 💰" else "Boa! $v entraram $q ($nome) 💸"
            Fala(texto, FalaTipo.GANHO, tx.id)
        }

        if (m.topCategory != null && m.topCategoryCents > 0) {
            val cat = m.topCategory
            val v = valor(m.topCategoryCents)
            val txCat = gastos.firstOrNull { it.categoria == cat }?.id
            porTipo += listOf(
                Fala(comEmoji("Já foram $v em $cat este mês", emoji(cat)), FalaTipo.CATEGORIA, txCat),
            )
        }

        val saldo = ArrayList<Fala>()
        val temMovimento = m.incomeCents > 0 || m.expenseCents > 0
        if (temMovimento) {
            when {
                m.balanceCents > 0 -> saldo += Fala("Seu saldo do mês está positivo: ${valor(m.balanceCents)} ✅", FalaTipo.SALDO)
                m.balanceCents < 0 -> saldo += Fala("Atenção: o saldo do mês está em ${valor(m.balanceCents)} ⚠️", FalaTipo.SALDO)
                else -> saldo += Fala("Ganhos e gastos empataram este mês. Sobra zero!", FalaTipo.SALDO)
            }
            if (m.incomeCents > 0 && m.expenseCents > 0) {
                val pct = (m.expenseCents * 100 / m.incomeCents).toInt()
                saldo += Fala(
                    if (pct <= 100) "Você já usou $pct% do que ganhou neste mês 📊" else "Os gastos passaram de tudo o que entrou: $pct% 📊",
                    FalaTipo.SALDO,
                )
            }
            if (m.expenseCents > 0) saldo += Fala("Este mês saíram ${valor(m.expenseCents)} no total 🧾", FalaTipo.SALDO)
        }
        porTipo += saldo

        val persona = ArrayList<Fala>()
        if (temMovimento || (e.pendentes.isEmpty() && e.pendentesTotal <= 0)) {
            val base = m.copy(pendingCount = 0) // a pergunta da fila já é o alerta
            persona += Fala(MascotTips.tip(e.personalidade, base, seed), FalaTipo.PERSONALIDADE)
            persona += Fala(MascotTips.tip(e.personalidade, base, seed + 1), FalaTipo.PERSONALIDADE)
        }
        porTipo += persona

        if (!temMovimento && e.recentes.isEmpty()) {
            porTipo += listOf(Fala("Toque em Lançar para anotar seu primeiro gasto ou ganho 👆", FalaTipo.VAZIO))
        }

        porTipo += DICAS.map { Fala(it, FalaTipo.DICA) }

        return intercalar(porTipo, seed)
    }

    /** Uma de cada tipo por rodada, para o mesmo assunto não repetir seguido. A rodada começa por um tipo diferente a cada [seed]. */
    private fun intercalar(grupos: List<List<Fala>>, seed: Int): List<Fala> {
        val g = grupos.filter { it.isNotEmpty() }
        if (g.isEmpty()) return emptyList()
        val rot = Math.floorMod(seed, g.size)
        val ordem = g.drop(rot) + g.take(rot)
        val out = ArrayList<Fala>()
        val max = ordem.maxOf { it.size }
        for (i in 0 until max) for (grupo in ordem) grupo.getOrNull(i)?.let { out += it }
        return out.distinctBy { it.texto }
    }

    private const val MAX_ALERTAS = 3

    private val DICAS = listOf(
        "Dica: lance os gastos no mesmo dia, fica fácil de lembrar 📝",
        "Pequenos gastos somam. Vale olhar Lazer e Assinaturas de vez em quando 🔎",
        "Separar um valor assim que o salário cai ajuda a guardar 🐷",
        "Conferir a fila \"A revisar\" todo dia evita surpresas no fim do mês ✨",
    )
}
