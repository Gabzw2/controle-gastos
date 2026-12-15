package br.casal.gastos.core.treinador

import java.time.DayOfWeek
import java.time.LocalDate
import java.time.temporal.TemporalAdjusters

data class EstadoSequencia(
    val atual: Int,
    val recorde: Int,
    val feitoHoje: Boolean,
    val congelamentoDisponivel: Boolean,
    /** Buracos que a sequência atual usa como congelamento (o painel grava como CONGELADO). */
    val congelarAgora: List<LocalDate>,
)

object Sequencia {

    /** Segunda-feira da semana ISO de [d]. */
    fun inicioSemana(d: LocalDate): LocalDate = d.with(TemporalAdjusters.previousOrSame(DayOfWeek.MONDAY))

    fun calcular(dias: Map<LocalDate, TipoDia>, hoje: LocalDate): EstadoSequencia {
        val feitoHoje = dias[hoje] == TipoDia.FEITO
        val feitos = dias.filterValues { it == TipoDia.FEITO }.keys
        val primeiroFeito = feitos.minOrNull()
        val semanasCongeladas = dias.filterValues { it == TipoDia.CONGELADO }.keys.map { inicioSemana(it) }.toMutableSet()

        var atual = 0
        val congelar = ArrayList<LocalDate>()
        val provisorios = ArrayList<LocalDate>()
        if (primeiroFeito != null) {
            var d = if (feitoHoje) hoje else hoje.minusDays(1)
            while (!d.isBefore(primeiroFeito)) {
                when (dias[d]) {
                    TipoDia.FEITO -> {
                        atual++
                        // o buraco só vale se houver um dia feito antes dele: confirma os provisórios
                        congelar += provisorios
                        provisorios.clear()
                    }
                    TipoDia.CONGELADO -> Unit
                    null -> {
                        val semana = inicioSemana(d)
                        if (d == hoje || semana in semanasCongeladas || (congelar + provisorios).any { inicioSemana(it) == semana }) break
                        provisorios += d
                    }
                }
                d = d.minusDays(1)
            }
        }
        val semanaHoje = inicioSemana(hoje)
        val disponivel = semanaHoje !in semanasCongeladas && congelar.none { inicioSemana(it) == semanaHoje }
        val recorde = maxOf(atual, maiorTrecho(dias, hoje))
        return EstadoSequencia(atual, recorde, feitoHoje, disponivel, congelar.sorted())
    }

    /** Maior trecho do histórico já gravado: FEITO soma, CONGELADO não quebra, dia vazio quebra. */
    private fun maiorTrecho(dias: Map<LocalDate, TipoDia>, hoje: LocalDate): Int {
        val inicio = dias.keys.minOrNull() ?: return 0
        val fim = maxOf(hoje, dias.keys.maxOrNull() ?: hoje)
        var melhor = 0
        var corrente = 0
        var d = inicio
        while (!d.isAfter(fim)) {
            when (dias[d]) {
                TipoDia.FEITO -> { corrente++; melhor = maxOf(melhor, corrente) }
                TipoDia.CONGELADO -> Unit
                null -> if (d != hoje) corrente = 0
            }
            d = d.plusDays(1)
        }
        return melhor
    }
}
