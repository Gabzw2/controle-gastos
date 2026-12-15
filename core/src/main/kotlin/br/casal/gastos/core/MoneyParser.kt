package br.casal.gastos.core

object MoneyParser {
    /** Acima disso (R$ 10 milhões) o valor é tratado como lixo/estouro e rejeitado. */
    const val MAX_CENTS: Long = 1_000_000_000L

    // Captura "R$" + um número com pontos/vírgulas; a interpretação é feita em interpretar().
    private val regex = Regex("""(-)?\s*R\$\s*(\d+(?:[.,]\d+)*)""")
    private val milharPonto = Regex("""\d{1,3}(?:\.\d{3})+""")

    internal data class Match(val cents: Long, val range: IntRange)

    /** Troca espaço não separável (NBSP e o estreito) por espaço comum, 1 char por 1 char (índices preservados). */
    internal fun normalizeSpaces(text: String): String =
        text.replace(' ', ' ').replace(' ', ' ')

    /** Primeiro valor "R$" válido do texto, em centavos (sempre positivo). */
    fun parseCents(text: String): Long? = find(text)?.cents

    internal fun find(text: String): Match? = findAll(text).firstOrNull()

    /** Todos os valores "R$" válidos, na ordem. Valores ambíguos ou absurdos são pulados. */
    internal fun findAll(text: String): List<Match> =
        regex.findAll(normalizeSpaces(text)).mapNotNull { m ->
            val cents = interpretar(m.groupValues[2]) ?: return@mapNotNull null
            Match(cents, m.range)
        }.toList()

    /**
     * Interpreta o número em centavos, ou null se ambíguo/inválido/grande demais.
     *  - "1.234,56" / "1.234" (só pontos em grupos de 3) -> milhar com ponto
     *  - "1,234.56" (estilo americano) -> aceito
     *  - "1234.56", "12.5" (um ponto, 1 ou 2 dígitos depois, sem vírgula) -> decimal
     *  - "10,5" / "10,50" (uma vírgula, 1 ou 2 dígitos) -> decimal
     *  - "1,234" (vírgula com 3 dígitos) é ambíguo: NÃO vira R$ 1,23; é rejeitado (null),
     *    pois errar por 1000x é pior que não registrar (o usuário lança na mão).
     */
    private fun interpretar(num: String): Long? {
        val temPonto = '.' in num
        val temVirgula = ',' in num
        val reais: String
        val centavos: String
        when {
            temPonto && temVirgula -> {
                val ultimo = maxOf(num.lastIndexOf('.'), num.lastIndexOf(','))
                val inteiro = num.substring(0, ultimo)
                val dec = num.substring(ultimo + 1)
                val sepMilhar = if (num[ultimo] == ',') '.' else ','
                if (inteiro.any { it == num[ultimo] }) return null
                val grupos = inteiro.split(sepMilhar)
                if (grupos[0].length !in 1..3 || grupos.drop(1).any { it.length != 3 }) return null
                if (dec.length !in 1..2) return null
                reais = inteiro.replace(sepMilhar.toString(), ""); centavos = dec
            }
            temVirgula -> {
                val partes = num.split(',')
                if (partes.size != 2 || partes[1].length !in 1..2) return null
                reais = partes[0]; centavos = partes[1]
            }
            temPonto -> {
                val partes = num.split('.')
                when {
                    milharPonto.matches(num) -> { reais = num.replace(".", ""); centavos = "" }
                    partes.size == 2 && partes[1].length in 1..2 -> { reais = partes[0]; centavos = partes[1] }
                    else -> return null
                }
            }
            else -> { reais = num; centavos = "" }
        }
        if (reais.length > 10) return null
        val r = reais.toLongOrNull() ?: return null
        val c = if (centavos.isEmpty()) 0L else centavos.padEnd(2, '0').toLong()
        val total = r * 100 + c
        return if (total > MAX_CENTS) null else total
    }

    fun formatBRL(cents: Long): String {
        val neg = cents < 0
        val abs = kotlin.math.abs(cents)
        val reais = (abs / 100).toString().reversed().chunked(3).joinToString(".").reversed()
        val c = (abs % 100).toString().padStart(2, '0')
        return (if (neg) "-" else "") + "R$ $reais,$c"
    }
}
