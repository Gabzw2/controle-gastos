package br.casal.gastos.core.treinador.falas

import java.time.DayOfWeek
import java.time.LocalDateTime

enum class TipoLembrete { RESUMO_SEMANAL, CONTA, BOM_DIA }

/** Uma notificação a mostrar. [chave] é estável (id da notificação); [rota] = tela que o toque abre. */
data class Lembrete(val tipo: TipoLembrete, val chave: String, val titulo: String, val texto: String, val rota: String)

/** Conta fixa a vencer (dias até o vencimento: 0 = hoje). */
data class ContaLembrete(val id: String, val nome: String, val valorCents: Long, val diasAte: Int)

/** Preferências que ligam/desligam cada lembrete (locais do aparelho). */
data class PrefsLembrete(
    val resumoDomingoAtivo: Boolean = true,
    val lembretesAtivos: Boolean = true,
    val bomDiaAtivo: Boolean = false,
    val ultimoResumoSemanalEpochDay: Long = Long.MIN_VALUE,
    /** Último dia em que o "bom dia, hoje dá R$ X" saiu (notificação ou fala). */
    val ultimoBomDiaEpochDay: Long = Long.MIN_VALUE,
)

/**
 * Decide o que o worker diário notifica. Nada por dia perdido nem cobrança: só o resumo de domingo, contas de hoje e
 * amanhã e, se ligado, o bom dia com o valor do dia.
 */
object Lembretes {

    fun devidos(
        agora: LocalDateTime,
        prefs: PrefsLembrete,
        contas: List<ContaLembrete>,
        resumo: EntradaResumo?,
        podeGastarHojeCents: Long = 0,
        podeGastarEstado: String = "SEM_DADOS",
    ): List<Lembrete> {
        val hoje = agora.toLocalDate().toEpochDay()
        val out = ArrayList<Lembrete>()

        if (prefs.resumoDomingoAtivo && agora.dayOfWeek == DayOfWeek.SUNDAY &&
            prefs.ultimoResumoSemanalEpochDay != hoje && resumo != null
        ) {
            val r = ResumoSemanal.montar(resumo)
            out += Lembrete(
                TipoLembrete.RESUMO_SEMANAL, "resumo-$hoje", r.titulo,
                (r.frases + r.sugestao).joinToString("\n"), "treinador",
            )
        }

        if (prefs.lembretesAtivos) {
            contas.filter { it.diasAte in 0..1 }.forEach { c ->
                val quando = if (c.diasAte == 0) "hoje" else "amanhã"
                out += Lembrete(
                    TipoLembrete.CONTA, "conta-${c.id}-$hoje", "Conta para $quando",
                    "${c.nome} (${Texto.reais(c.valorCents)}) vence $quando. Já pagou? É só marcar no app.", "contas",
                )
            }
        }

        if (prefs.bomDiaAtivo && prefs.ultimoBomDiaEpochDay != hoje && podeGastarEstado != "SEM_DADOS") {
            val texto = if (podeGastarHojeCents > 0) "Hoje dá ${Texto.reais(podeGastarHojeCents)} com tranquilidade ☀️"
            else "Hoje o combinado é só o essencial. Eu te mostro o plano 🌱"
            out += Lembrete(TipoLembrete.BOM_DIA, "bomdia-$hoje", "Bom dia!", texto, "treinador")
        }
        return out
    }
}
