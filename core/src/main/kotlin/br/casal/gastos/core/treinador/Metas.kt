package br.casal.gastos.core.treinador

data class MetaProgresso(
    val id: String,
    val nome: String,
    val reserva: Boolean,
    val alvoCents: Long,
    val guardadoCents: Long,
    val pct: Int,
    val faltaCents: Long,
    val mesesPrevistos: Int?,
    /** Maior marco já alcançado: 0, 25, 50, 75 ou 100. */
    val marco: Int,
)

object MetasCalc {
    val MARCOS = listOf(25, 50, 75, 100)

    fun progresso(
        id: String,
        nome: String,
        reserva: Boolean,
        alvoCents: Long,
        guardadoCents: Long,
        aporteMensalCents: Long,
    ): MetaProgresso {
        val guardado = maxOf(0L, guardadoCents)
        val pct = if (alvoCents > 0) minOf(100L, guardado * 100 / alvoCents).toInt() else if (guardado > 0) 100 else 0
        val falta = maxOf(0L, alvoCents - guardado)
        val meses = when {
            falta == 0L -> 0
            aporteMensalCents <= 0 -> null
            else -> ((falta + aporteMensalCents - 1) / aporteMensalCents).toInt()
        }
        val marco = if (alvoCents <= 0) 0 else MARCOS.lastOrNull { guardado * 100 >= it.toLong() * alvoCents } ?: 0
        return MetaProgresso(id, nome, reserva, alvoCents, guardado, pct, falta, meses, marco)
    }

    /** Maior marco (25, 50, 75, 100) cruzado ao ir de [antesCents] para [depoisCents]; retirada nunca devolve marco. */
    fun marcoCruzado(antesCents: Long, depoisCents: Long, alvoCents: Long): Int? {
        if (alvoCents <= 0 || depoisCents <= antesCents) return null
        return MARCOS.lastOrNull { m ->
            val limiar = m.toLong() * alvoCents
            antesCents * 100 < limiar && depoisCents * 100 >= limiar
        }
    }

    /** 3x a média mensal de gastos. */
    fun reservaSugerida(mediaGastosMensaisCents: Long): Long = 3 * maxOf(0L, mediaGastosMensaisCents)

    /** concluidaEmMillis depois de um depósito/retirada ser desfeito: abaixo do alvo reabre (null). */
    fun concluidaEm(atualMillis: Long?, guardadoCents: Long, alvoCents: Long, agoraMillis: Long): Long? =
        if (alvoCents > 0 && guardadoCents >= alvoCents) atualMillis ?: agoraMillis else null

    /** Retirada limitada ao que está guardado: devolve o valor (positivo) que pode sair. */
    fun retiradaPermitida(guardadoCents: Long, pedidoCents: Long): Long = minOf(maxOf(0L, pedidoCents), maxOf(0L, guardadoCents))
}

/** Médias de gasto dos meses fechados (sugestão de reserva e de limites). */
data class MediasGasto(val mensalCents: Long, val porCategoria: Map<String, Long>)

object MediaGastos {
    /**
     * [gastos] = (mês, categoria, centavos) dos meses fechados olhados; [mesesComDados] = quantos desses meses têm
     * algum lançamento. Divide só por eles (como o MontarPainel): quem começou há 1 mês não tem a média dividida por 3.
     */
    fun calcular(gastos: List<Triple<java.time.YearMonth, String, Long>>, mesesComDados: Int): MediasGasto {
        val meses = maxOf(mesesComDados, gastos.map { it.first }.distinct().size)
        if (meses == 0) return MediasGasto(0, emptyMap())
        return MediasGasto(
            gastos.sumOf { it.third } / meses,
            gastos.groupBy { it.second }.mapValues { (_, v) -> v.sumOf { it.third } / meses },
        )
    }
}
