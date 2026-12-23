package br.casal.gastos.core.prints

import java.time.LocalDate
import java.time.temporal.ChronoUnit
import kotlin.math.abs

/**
 * Dedup em três níveis:
 *  1. [unirLote]: o mesmo lançamento em prints sobrepostos do mesmo extrato entra uma vez;
 *  2. [comparar]: contra o que já está no aparelho (confirmados e fila "A revisar"), para a tela desmarcar;
 *  3. [chave]: dedupKey determinística (índice único no Room e id do documento na nuvem), então reler o
 *     mesmo print não duplica e os dois celulares caem no mesmo documento.
 */
object DedupPrints {
    private const val MAX_DESC = 40
    private val semPeso = setOf(
        "pix", "compra", "pagamento", "enviado", "recebido", "transferencia",
        "enviada", "recebida", "compras", "pagamentos",
    )

    /** Junta os candidatos de várias imagens; repetido na mesma imagem fica (dois cafés iguais no mesmo dia). */
    fun unirLote(porImagem: List<List<Candidato>>): List<Candidato> = unirLoteIndexado(porImagem).map { it.second }

    /** Igual a [unirLote], dizendo de qual imagem (índice) veio cada candidato que ficou. */
    fun unirLoteIndexado(porImagem: List<List<Candidato>>): List<Pair<Int, Candidato>> {
        val jaEntraram = HashMap<String, Int>()
        val saida = mutableListOf<Pair<Int, Candidato>>()
        for ((img, lista) in porImagem.withIndex()) {
            val vistosAqui = HashMap<String, Int>()
            for (c in lista) {
                val k = chaveDeLote(c)
                val n = (vistosAqui[k] ?: 0) + 1
                vistosAqui[k] = n
                // a n-ésima ocorrência nesta imagem só entra se as imagens anteriores tiveram menos de n
                if (n > (jaEntraram[k] ?: 0)) saida += img to c
            }
            for ((k, n) in vistosAqui) if (n > (jaEntraram[k] ?: 0)) jaEntraram[k] = n
        }
        return saida
    }

    private fun chaveDeLote(c: Candidato) =
        "${c.data}|${c.valorCents}|${c.tipo}|${PrintTexto.normalizarDescricao(c.descricao)}"

    /**
     * [comparar] para o lote todo: um lançamento do aparelho responde por no máximo UM candidato (dois cafés
     * iguais contra um gravado: o segundo é novo). "Já lançado" escolhe antes de "Parecido". Parcela contra a
     * compra pelo total não consome: várias parcelas são da mesma compra.
     */
    fun compararLote(cs: List<Candidato>, existentes: List<Existente>, hoje: LocalDate): List<Veredito> {
        val livres = existentes.toMutableList()
        val saida = arrayOfNulls<Veredito>(cs.size)
        for (nivel in listOf(Duplicidade.CERTO, Duplicidade.PROVAVEL)) {
            for ((i, c) in cs.withIndex()) {
                if (saida[i] != null) continue
                val v = comparar(c, livres, hoje)
                if (v.duplicidade != nivel) continue
                saida[i] = v
                livres.removeAll { it.id == v.existenteId && it.valorCents == c.valorCents }
            }
        }
        return saida.map { it ?: Veredito(Duplicidade.NOVO, null) }
    }

    fun comparar(c: Candidato, existentes: List<Existente>, hoje: LocalDate): Veredito {
        val data = c.data ?: hoje
        var provavel: Existente? = null
        var provavelDist = Long.MAX_VALUE
        for (e in existentes) {
            if (e.tipo != c.tipo) continue
            val dias = ChronoUnit.DAYS.between(e.quando.toLocalDate(), data)
            if (e.valorCents == c.valorCents) {
                val s = semelhanca(c.descricao, e.descricao)
                if (dias == 0L) {
                    val horasPerto = c.hora != null && e.horaConfiavel &&
                        abs(ChronoUnit.MINUTES.between(e.quando.toLocalTime(), c.hora)) <= 10
                    if (s >= 0.5 || horasPerto) return Veredito(Duplicidade.CERTO, e.id)
                }
                if (abs(dias) <= 1 || (abs(dias) <= 3 && s >= 0.5)) {
                    if (abs(dias) < provavelDist) { provavel = e; provavelDist = abs(dias) }
                    continue
                }
            }
            // parcela da fatura contra a compra lançada pelo total (notificação), até 400 dias antes
            val n = c.parcelaTotal
            if (n != null && n >= 2 && dias in 0..400 &&
                abs(e.valorCents - c.valorCents * n) <= n &&
                semelhanca(c.descricao, e.descricao) >= 0.5
            ) {
                if (abs(dias) < provavelDist) { provavel = e; provavelDist = abs(dias) }
            }
        }
        return if (provavel != null) Veredito(Duplicidade.PROVAVEL, provavel.id) else Veredito(Duplicidade.NOVO, null)
    }

    /** Palavras de 3+ letras, sem as genéricas. Jaccard, ou 1 se um conjunto contém o outro; vazio = 0. */
    internal fun semelhanca(a: String, b: String): Double {
        val pa = palavras(a)
        val pb = palavras(b)
        if (pa.isEmpty() || pb.isEmpty()) return 0.0
        if (pa.containsAll(pb) || pb.containsAll(pa)) return 1.0
        val inter = pa.intersect(pb).size
        return inter.toDouble() / (pa union pb).size
    }

    private fun palavras(s: String): Set<String> =
        PrintTexto.normalizarDescricao(s).split(' ')
            .filter { p -> p.length >= 3 && p.any { it.isLetter() } && p !in semPeso }
            .toSet()

    /** "print|<tipo>|<valor>|<epochDay>|<descrição normalizada, 40>|<ordinal>". */
    fun chave(c: Candidato, dataEfetiva: LocalDate, ordinal: Int): String {
        val desc = PrintTexto.normalizarDescricao(c.descricao).take(MAX_DESC).trim()
        return "print|${c.tipo}|${c.valorCents}|${dataEfetiva.toEpochDay()}|$desc|$ordinal"
    }

    /** Chaves de um lote a gravar: o ordinal conta os iguais (tipo, valor, dia, descrição) na ordem do lote. */
    fun chaves(itens: List<Pair<Candidato, LocalDate>>): List<String> {
        val contagem = HashMap<String, Int>()
        return itens.map { (c, d) ->
            val base = chave(c, d, 0).substringBeforeLast('|')
            val ord = contagem[base] ?: 0
            contagem[base] = ord + 1
            chave(c, d, ord)
        }
    }

    /** Base da chave (sem o ordinal): "print|<tipo>|<valor>|<epochDay>|<descrição>". */
    fun base(c: Candidato, dataEfetiva: LocalDate): String = chave(c, dataEfetiva, 0).substringBeforeLast('|')

    /**
     * Como [chaves], mas os itens com [forcarNovo] (marcados à mão sobre um "Já lançado"/"Parecido") pulam os
     * ordinais já gravados em [ocupadas]: o lançamento entra de verdade em vez de ser descartado pela dedupKey.
     */
    fun chaves(itens: List<Pair<Candidato, LocalDate>>, forcarNovo: List<Boolean>, ocupadas: Set<String>): List<String> {
        val normais = chaves(itens)
        val usadas = HashSet<String>(ocupadas).apply { addAll(normais) }
        return itens.mapIndexed { i, (c, d) ->
            if (!forcarNovo.getOrElse(i) { false } || normais[i] !in ocupadas) return@mapIndexed normais[i]
            var ord = 1
            while (chave(c, d, ord) in usadas) ord++
            chave(c, d, ord).also { usadas += it }
        }
    }
}
