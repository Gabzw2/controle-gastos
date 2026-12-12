package br.casal.gastos.core.cenario

import java.time.LocalTime

/** Onde o mascote está: trabalho, área de lazer da skin ou descanso. */
enum class Lugar { ESCRITORIO, LAZER, CASA }

/**
 * Início de cada faixa do dia. DIA vai de [inicioDia] até antes de [inicioTarde];
 * TARDE até antes de [inicioNoite]; NOITE de [inicioNoite] até antes de [inicioDia] (vira a meia-noite).
 */
data class FaixasDoDia(
    val inicioDia: LocalTime = LocalTime.of(6, 0),
    val inicioTarde: LocalTime = LocalTime.of(17, 0),
    val inicioNoite: LocalTime = LocalTime.of(19, 0),
) {
    init {
        require(inicioDia < inicioTarde && inicioTarde < inicioNoite) {
            "Faixas devem estar em ordem: inicioDia < inicioTarde < inicioNoite"
        }
    }

    companion object {
        val PADRAO = FaixasDoDia()
    }
}

enum class Periodo {
    DIA, TARDE, NOITE;

    companion object {
        fun de(hora: LocalTime, faixas: FaixasDoDia = FaixasDoDia.PADRAO): Periodo = when {
            hora < faixas.inicioDia -> NOITE
            hora < faixas.inicioTarde -> DIA
            hora < faixas.inicioNoite -> TARDE
            else -> NOITE
        }
    }
}
