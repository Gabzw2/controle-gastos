package br.casal.gastos.core

import java.time.Instant
import java.time.ZoneId
import kotlin.math.abs

/** Acha o que parece o mesmo gasto lançado duas vezes. Só aponta: quem decide é a pessoa. */
object PossivelRepetido {
    private const val DISTANCIA_MILLIS = 10 * 60_000L

    data class Item(
        val id: String,
        val valorCents: Long,
        val tipo: TransactionType,
        val banco: String?,
        val descricao: String,
        val nomeOriginal: String?,
        val dedupKey: String?,
        val quandoMillis: Long,
        val deNotificacao: Boolean,
        val pessoa: String,
    )

    /** Igual nos dois celulares (o id local pode diferir quando a linha veio juntada pela dedupKey). */
    fun estavel(i: Item): String = i.dedupKey ?: i.id

    fun chaveDoPar(a: Item, b: Item): String =
        listOf(estavel(a), estavel(b)).sorted().joinToString(" + ")

    fun parecidos(a: Item, b: Item, zona: ZoneId): Boolean {
        if (a.id == b.id || a.tipo != b.tipo || a.valorCents != b.valorCents) return false
        if (a.banco != null && b.banco != null && a.banco != b.banco) return false
        val perto = if (a.deNotificacao && b.deNotificacao) {
            abs(a.quandoMillis - b.quandoMillis) <= DISTANCIA_MILLIS
        } else {
            dia(a, zona) == dia(b, zona)
        }
        if (!perto) return false
        val da = nomes(a)
        val db = nomes(b)
        if (da.isEmpty() || db.isEmpty()) return da.isEmpty() && db.isEmpty()
        return da.any { x -> db.any { y -> contem(x, y) || contem(y, x) } }
    }

    /**
     * Id do pendente -> o lançamento parecido com ele, um para um. Primeiro contra os confirmados; o que sobrar,
     * entre pendentes (o mais novo aponta para o mais antigo).
     * [resolvidos]: pares que a pessoa disse serem dois. [usados]: quem já ficou no lugar de um repetido.
     */
    fun daRevisao(
        pendentes: List<Item>,
        confirmados: List<Item>,
        resolvidos: Set<String>,
        usados: Set<String>,
        zona: ZoneId,
    ): Map<String, Item> {
        val achados = LinkedHashMap<String, Item>()
        val ocupados = HashSet<String>()
        fun casar(pares: List<Pair<Item, Item>>) {
            for ((p, outro) in pares.sortedWith(ordem)) {
                if (p.id in ocupados || outro.id in ocupados) continue
                achados[p.id] = outro
                ocupados += p.id
                ocupados += outro.id
            }
        }
        fun vale(a: Item, b: Item) =
            estavel(b) !in usados && chaveDoPar(a, b) !in resolvidos && parecidos(a, b, zona)

        casar(pendentes.flatMap { p -> confirmados.filter { vale(p, it) }.map { p to it } })
        casar(pendentes.flatMap { p -> pendentes.filter { antes(it, p) && vale(p, it) }.map { p to it } })
        return achados
    }

    /**
     * Pares confirmados desde [desdeMillis], de pessoas diferentes e com ao menos um de notificação.
     * O segundo é o que sai se for o mesmo: sempre o de maior chave, para os dois celulares escolherem igual.
     */
    fun entrouDuasVezes(
        confirmados: List<Item>,
        desdeMillis: Long,
        resolvidos: Set<String>,
        usados: Set<String>,
        zona: ZoneId,
    ): List<Pair<Item, Item>> {
        val recentes = confirmados.filter { it.quandoMillis >= desdeMillis }.sortedBy { estavel(it) }
        val candidatos = ArrayList<Pair<Item, Item>>()
        for (i in recentes.indices) for (j in i + 1 until recentes.size) {
            val a = recentes[i]
            val b = recentes[j]
            if (a.pessoa.trim().equals(b.pessoa.trim(), ignoreCase = true)) continue
            if (!a.deNotificacao && !b.deNotificacao) continue
            if (estavel(a) in usados || estavel(b) in usados) continue
            if (chaveDoPar(a, b) in resolvidos || !parecidos(a, b, zona)) continue
            candidatos += a to b
        }
        val ocupados = HashSet<String>()
        return candidatos.sortedWith(ordem).filter { (a, b) ->
            val livre = a.id !in ocupados && b.id !in ocupados
            if (livre) {
                ocupados += a.id
                ocupados += b.id
            }
            livre
        }
    }

    private val ordem = compareBy<Pair<Item, Item>>(
        { abs(it.first.quandoMillis - it.second.quandoMillis) },
        { estavel(it.first) },
        { estavel(it.second) },
    )

    private fun antes(a: Item, b: Item) =
        a.quandoMillis < b.quandoMillis || (a.quandoMillis == b.quandoMillis && estavel(a) < estavel(b))

    private fun dia(i: Item, zona: ZoneId) = Instant.ofEpochMilli(i.quandoMillis).atZone(zona).toLocalDate()

    /** O nome que veio do banco ou do print (dentro da chave), o original e o que está na tela. */
    private fun nomes(i: Item): List<String> {
        val partes = i.dedupKey?.split('|').orEmpty()
        val daChave = when {
            partes.size == 6 && partes[0] == "print" -> partes[4]
            partes.size == 5 -> partes[3]
            else -> null
        }
        return listOfNotNull(daChave, i.nomeOriginal, i.descricao)
            .map { CategoryGuesser.normalize(it).take(40).trim() }
            .filter { it.isNotEmpty() }
    }

    /** Palavras inteiras, ou começo igual (a chave corta em 40 letras). */
    private fun contem(a: String, b: String) = " $a ".contains(" $b ") || (b.length >= 8 && a.startsWith(b))
}
