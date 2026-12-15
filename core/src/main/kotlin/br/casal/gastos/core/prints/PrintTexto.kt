package br.casal.gastos.core.prints

import br.casal.gastos.core.MoneyParser
import java.text.Normalizer
import java.time.LocalDate
import java.time.LocalTime

/**
 * Peças de leitura de texto de print (valor, data, hora, parcela), todas puras.
 *
 * Cada linha é guardada em três formas com o MESMO comprimento, para que um índice achado numa sirva nas outras:
 *  - [Linha.n]: normalizada (NBSP, "R S" -> "R$", "O" -> "0" no meio de número, traços -> "-"), caixa original;
 *  - [Linha.f]: igual a [Linha.n], sem acento e minúscula, um caractere por caractere (usada nas buscas).
 */
internal object PrintTexto {

    class Linha(val original: String, val n: String, val f: String) {
        override fun toString(): String = n
    }

    data class Valor(val cents: Long, val sinal: Char?, val range: IntRange)
    data class DataAchada(val data: LocalDate, val range: IntRange)
    data class HoraAchada(val hora: LocalTime, val range: IntRange)
    data class Parcela(val atual: Int?, val total: Int, val range: IntRange, val valorParcelaCents: Long? = null)

    // ---------- normalização ----------

    private val reaisOcr = Regex("""(?<![A-Za-z])R\s?[${'$'}S5]\s?(?=\d)""")
    private val oEntreDigitos = Regex("""(?<=\d[.,]?)[Oo](?=[Oo]*[.,]?\d)""")
    private val oDepoisDaVirgula = Regex("""(?<=\d,[\dOo]?)[Oo](?=[\dOo]?(?![A-Za-z]))""")
    private val espacosRepetidos = Regex("""\s+""")

    fun preparar(texto: String): Linha {
        var n = texto
            .replace(' ', ' ').replace(' ', ' ').replace(' ', ' ').replace('\t', ' ')
            .replace('−', '-').replace('–', '-')
        n = reaisOcr.replace(n) { "R\$ " }
        // "1.OOO,00": cada passada troca o "O" colado num dígito; repete até parar de mudar
        repeat(6) {
            val antes = n
            n = oEntreDigitos.replace(n, "0")
            if (n == antes) return@repeat
        }
        n = oDepoisDaVirgula.replace(n, "0")
        return Linha(texto, n, dobrar(n))
    }

    /** Sem acento e minúscula, preservando o comprimento (um caractere vira exatamente um). */
    fun dobrar(s: String): String {
        val sb = StringBuilder(s.length)
        for (c in s) {
            val base = if (c.code < 128) c else Normalizer.normalize(c.toString(), Normalizer.Form.NFD)[0]
            sb.append(base.lowercaseChar())
        }
        return sb.toString()
    }

    /** Para comparar palavras: sem acento, minúsculo, só letras e dígitos separados por um espaço. */
    fun normalizarDescricao(s: String): String =
        dobrar(Normalizer.normalize(s, Normalizer.Form.NFC))
            .replace(Regex("[^a-z0-9]+"), " ")
            .trim()

    // ---------- valor ----------

    private val valorRegex =
        Regex("""(?<![\d/.,:])([-+])?\s*(?:R\$\s*([-+])?\s*)?(\d{1,3}(?:\.\d{3})*|\d+),(\d{2})(?![\d/])""")

    /** Valores "1.234,56" com ou sem "R$" (sem "R$" exige vírgula e 2 casas). Zero e acima do teto são descartados. */
    fun valores(l: Linha): List<Valor> =
        valorRegex.findAll(l.n).mapNotNull { m ->
            val inteiro = m.groupValues[3].replace(".", "")
            if (inteiro.length > 10) return@mapNotNull null
            val cents = inteiro.toLong() * 100 + m.groupValues[4].toLong()
            if (cents <= 0 || cents > MoneyParser.MAX_CENTS) return@mapNotNull null
            val sinal = (m.groupValues[1].ifEmpty { m.groupValues[2] }).firstOrNull()
            // o range começa no primeiro caractere útil (sinal, "R$" ou dígito), não no espaço
            val ini = (m.range.first..m.range.last).first { !l.n[it].isWhitespace() }
            Valor(cents, sinal, ini..m.range.last)
        }.toList()

    // ---------- data ----------

    private const val MESES =
        "janeiro|fevereiro|marco|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro|" +
            "jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez"
    private val dataNumerica = Regex("""(?<![\d/])(\d{1,2})/(\d{1,2})(?:/(\d{4}|\d{2}))?(?![\d/])(?!,\d)""")
    private val dataPorExtenso =
        Regex("""(?<!\d)(\d{1,2})(?:\s*de)?\s*($MESES)\.?(?![a-z])(?:\.?\s*(?:de\s+)?(\d{4})(?![\d,]))?""")
    private val dataRelativa = Regex("""(?<![a-z])(hoje|ontem|anteontem)(?![a-z])""")

    private fun mesDoNome(nome: String): Int = when (nome.take(3)) {
        "jan" -> 1; "fev" -> 2; "mar" -> 3; "abr" -> 4; "mai" -> 5; "jun" -> 6
        "jul" -> 7; "ago" -> 8; "set" -> 9; "out" -> 10; "nov" -> 11; else -> 12
    }

    /** Sem ano: a data mais recente que não passe de hoje + 1 (dezembro lendo "05/01" => janeiro deste ano). */
    fun montarData(dia: Int, mes: Int, ano: Int?, hoje: LocalDate): LocalDate? {
        if (mes !in 1..12 || dia !in 1..31) return null
        if (ano != null) return runCatching { LocalDate.of(ano, mes, dia) }.getOrNull()
        for (a in listOf(hoje.year + 1, hoje.year, hoje.year - 1, hoje.year - 2, hoje.year - 3, hoje.year - 4)) {
            val d = runCatching { LocalDate.of(a, mes, dia) }.getOrNull() ?: continue
            if (!d.isAfter(hoje.plusDays(1))) return d
        }
        return null
    }

    private fun anoDe(s: String): Int? {
        if (s.isEmpty()) return null
        val a = s.toInt()
        return if (s.length == 2) 2000 + a else a.takeIf { it in 2000..2099 }
    }

    /** Todas as datas da linha, na ordem em que aparecem. */
    fun datas(l: Linha, hoje: LocalDate): List<DataAchada> {
        val achadas = mutableListOf<DataAchada>()
        for (m in dataNumerica.findAll(l.f)) {
            val (d, mo, a) = m.destructured
            // "dd/mm" sem ano exige 2 dígitos de cada lado: "3/12" é parcela, não data
            if (a.isEmpty() && (d.length < 2 || mo.length < 2)) continue
            val ano = if (a.isEmpty()) null else anoDe(a) ?: continue
            val data = montarData(d.toInt(), mo.toInt(), ano, hoje) ?: continue
            achadas += DataAchada(data, m.range)
        }
        for (m in dataPorExtenso.findAll(l.f)) {
            if (achadas.any { it.range.overlaps(m.range) }) continue
            val dia = m.groupValues[1].toInt()
            val ano = anoDe(m.groupValues[3])
            val fim = if (m.groupValues[3].isNotEmpty() && ano == null) m.groups[2]!!.range.last else m.range.last
            val data = montarData(dia, mesDoNome(m.groupValues[2]), ano, hoje) ?: continue
            achadas += DataAchada(data, m.range.first..fim)
        }
        for (m in dataRelativa.findAll(l.f)) {
            val data = when (m.value) {
                "hoje" -> hoje
                "ontem" -> hoje.minusDays(1)
                else -> hoje.minusDays(2)
            }
            achadas += DataAchada(data, m.range)
        }
        return achadas.sortedBy { it.range.first }
    }

    private val prefixoDeData = Regex("""^[\s,.\-•|]*(?:(?:seg|ter|qua|qui|sex|sab|dom)[a-z]*(?:-feira)?\.?[\s,.\-•|]*)?$""")

    /** A data que abre a linha (pode vir depois do dia da semana: "Seg, 14 dez"). */
    fun dataNoComeco(l: Linha, datas: List<DataAchada>): DataAchada? {
        val d = datas.firstOrNull() ?: return null
        return d.takeIf { prefixoDeData.matches(l.f.substring(0, d.range.first)) }
    }

    private val sobraDeCabecalho = Regex("""^(?:(?:seg|ter|qua|qui|sex|sab|dom)[a-z]*(?:-feira)?|de|em|as|dia|[\s,.\-•|:])*$""")

    /** Linha que é só data (cabeçalho de dia do extrato): "Hoje", "Seg, 14 dez", "12/12/2026". */
    fun soData(l: Linha, datas: List<DataAchada>, hora: HoraAchada?): Boolean {
        if (datas.isEmpty()) return false
        val resto = apagar(l.f, datas.map { it.range } + listOfNotNull(hora?.range))
        return sobraDeCabecalho.matches(resto.trim())
    }

    // ---------- hora ----------

    private val horaRegex = Regex("""(?<![\d:,.])([01]?\d|2[0-3])(?::|h)([0-5]\d)(?![\d,])""")

    fun hora(l: Linha): HoraAchada? {
        val m = horaRegex.find(l.f) ?: return null
        // "14:32:10" -> 14:32, com os segundos dentro do range
        var fim = m.range.last
        if (l.f.getOrNull(fim + 1) == ':' && l.f.getOrNull(fim + 2)?.isDigit() == true && l.f.getOrNull(fim + 3)?.isDigit() == true) {
            fim += 3
        }
        return HoraAchada(LocalTime.of(m.groupValues[1].toInt(), m.groupValues[2].toInt()), m.range.first..fim)
    }

    // ---------- parcela ----------

    private val parcelaRotulo = Regex("""parc(?:ela)?\.?\s*(\d{1,2})\s*(?:/|de)\s*(\d{1,2})(?!\d)""")
    private val parcelaDeExtenso = Regex("""(?<![\d/])(\d{1,2})\s+de\s+(\d{1,2})(?![\d/,])""")
    private val parcelaEmNx = Regex("""(?<![a-z])em\s+(\d{1,2})\s*x(?![a-z])""")
    private val parcelaNxValor =
        Regex("""(?<![\d,.a-z])(\d{1,2})\s*x\s*(?:de\s+)?(?:r\$\s*)?(\d{1,3}(?:\.\d{3})*|\d+),(\d{2})(?![\d/])""")
    private val barraSolta = Regex("""(?<![\d/])(\d{1,2})/(\d{1,2})(?![\d/])""")

    private fun parcelaValida(a: Int, b: Int) = a in 1..b && b in 2..48

    /**
     * "parcela 2/10", "2 de 10", "em 10x", "3x R$ 83,00". Um "a/b" solto só conta se a linha começa com data
     * e o "a/b" não é a própria data repetida (extratos escrevem "PIX MARIA S12/12" com a data colada).
     */
    fun parcela(l: Linha, dataComeco: DataAchada?): Parcela? {
        parcelaRotulo.find(l.f)?.let { m ->
            val a = m.groupValues[1].toInt(); val b = m.groupValues[2].toInt()
            if (parcelaValida(a, b)) return Parcela(a, b, m.range)
        }
        parcelaNxValor.find(l.f)?.let { m ->
            val n = m.groupValues[1].toInt()
            val inteiro = m.groupValues[2].replace(".", "")
            if (n in 2..48 && inteiro.length <= 10) {
                return Parcela(null, n, m.range, inteiro.toLong() * 100 + m.groupValues[3].toLong())
            }
        }
        parcelaEmNx.find(l.f)?.let { m ->
            val n = m.groupValues[1].toInt()
            if (n in 2..48) return Parcela(null, n, m.range)
        }
        parcelaDeExtenso.find(l.f)?.let { m ->
            val a = m.groupValues[1].toInt(); val b = m.groupValues[2].toInt()
            if (parcelaValida(a, b)) return Parcela(a, b, m.range)
        }
        if (dataComeco != null) {
            val repetida = l.f.substring(dataComeco.range).trim()
            for (m in barraSolta.findAll(l.f)) {
                if (m.range.overlaps(dataComeco.range)) continue
                val a = m.groupValues[1].toInt(); val b = m.groupValues[2].toInt()
                val mesmaData = a == dataComeco.data.dayOfMonth && b == dataComeco.data.monthValue
                if (mesmaData || m.value == repetida) continue
                if (parcelaValida(a, b)) return Parcela(a, b, m.range)
            }
        }
        return null
    }

    // ---------- descrição ----------

    private val pontaLixo = Regex("""^[\s\-•|:·,;.*]+|[\s\-•|:·,;]+$""")

    /** Apaga os trechos (troca por espaço), junta espaços e tira pontuação solta das pontas. */
    fun apagar(s: String, ranges: List<IntRange>): String {
        val chars = s.toCharArray()
        for (r in ranges) for (i in r) if (i in chars.indices) chars[i] = ' '
        return String(chars)
    }

    fun limpar(s: String): String {
        var r = espacosRepetidos.replace(s, " ").trim()
        r = r.replace(Regex("""(?<![A-Za-z])R\$(?=\s|$)"""), " ")
        r = espacosRepetidos.replace(r, " ")
        var antes: String
        do {
            antes = r
            r = pontaLixo.replace(r, "")
        } while (r != antes)
        return r
    }

    /** Texto da linha (caixa original, normalizada) sem os trechos dados. */
    fun descricao(l: Linha, remover: List<IntRange>): String = limpar(apagar(l.n, remover))

    private fun IntRange.overlaps(o: IntRange) = first <= o.last && o.first <= last
}
