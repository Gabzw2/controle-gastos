package br.casal.gastos.core.treinador.falas

import br.casal.gastos.core.treinador.ContaPaga
import br.casal.gastos.core.treinador.ContaTreinador
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime
import java.time.YearMonth
import java.time.temporal.ChronoUnit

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
    /** Último dia em que o aviso de contas saiu (um por dia). */
    val ultimoAvisoContasEpochDay: Long = Long.MIN_VALUE,
)

/**
 * Decide o que o worker diário notifica. Nada por dia perdido nem cobrança: só o resumo de domingo, contas de hoje e
 * amanhã e, se ligado, o bom dia com o valor do dia.
 */
object Lembretes {

    private val INICIO = LocalTime.of(8, 0)
    private val FIM = LocalTime.of(21, 0)
    private val HORA_DIARIA = LocalTime.of(9, 0)

    /** Só avisa das 8h às 21h. */
    fun horarioPermitido(hora: LocalTime): Boolean = hora >= INICIO && hora < FIM

    /** Próximo 8h (para o que caiu no horário de silêncio). */
    fun proximoHorarioPermitido(agora: LocalDateTime): LocalDateTime =
        agora.toLocalDate().atTime(INICIO).let { if (agora.toLocalTime() < INICIO) it else it.plusDays(1) }

    /**
     * Quando rodar de novo depois de uma execução diária em [agora]: fora do horário, às 8h; senão amanhã às 9h.
     * Calculado a cada vez, o horário não vai derivando.
     */
    fun proximaExecucao(agora: LocalDateTime): LocalDateTime =
        if (!horarioPermitido(agora.toLocalTime())) proximoHorarioPermitido(agora)
        else agora.toLocalDate().plusDays(1).atTime(HORA_DIARIA)

    /** Um aviso só para todas as contas de hoje e amanhã. */
    fun avisoContas(contas: List<ContaLembrete>, hojeEpochDay: Long): Lembrete {
        fun quando(c: ContaLembrete) = if (c.diasAte == 0) "hoje" else "amanhã"
        fun linha(c: ContaLembrete) = "${c.nome} (${Texto.reais(c.valorCents)}) vence ${quando(c)}"
        val dias = contas.map { quando(it) }.distinct().sortedByDescending { it == "hoje" }
        val titulo = (if (contas.size == 1) "Conta para " else "Contas para ") + dias.joinToString(" e ")
        val texto = if (contas.size == 1) "${linha(contas[0])}. Já pagou? É só marcar no app."
        else contas.joinToString("\n") { linha(it) } + "\nJá pagou alguma? É só marcar no app."
        return Lembrete(TipoLembrete.CONTA, "contas-$hojeEpochDay", titulo, texto, "contas")
    }

    /**
     * Das contas de um aviso já postado em [diaAviso] (id -> dia do vencimento), as que continuam sem pagar.
     * Vazio = cancelar o aviso.
     */
    fun aindaDevidas(avisadas: Map<String, Long>, contas: List<ContaTreinador>, diaAviso: Long): List<ContaLembrete> =
        contas.mapNotNull { c ->
            val venc = avisadas[c.id] ?: return@mapNotNull null
            if (!c.ativa || ContaPaga.quitada(c.pagaMes, YearMonth.from(LocalDate.ofEpochDay(venc)))) return@mapNotNull null
            ContaLembrete(c.id, c.nome, c.valorCents, (venc - diaAviso).toInt())
        }.sortedWith(compareBy<ContaLembrete> { it.diasAte }.thenBy { it.nome })

    /** Dia do vencimento de uma conta que está a [diasAte] dias de [hoje]. */
    fun diaDoVencimento(hoje: LocalDate, diasAte: Int): Long = ChronoUnit.DAYS.addTo(hoje, diasAte.toLong()).toEpochDay()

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

        if (prefs.lembretesAtivos && prefs.ultimoAvisoContasEpochDay != hoje) {
            val devidas = contas.filter { it.diasAte in 0..1 }
            if (devidas.isNotEmpty()) out += avisoContas(devidas, hoje)
        }

        if (prefs.bomDiaAtivo && prefs.ultimoBomDiaEpochDay != hoje && podeGastarEstado != "SEM_DADOS") {
            val texto = if (podeGastarHojeCents > 0) "Hoje dá ${Texto.reais(podeGastarHojeCents)} com tranquilidade ☀️"
            else "Hoje o combinado é só o essencial. Eu te mostro o plano 🌱"
            out += Lembrete(TipoLembrete.BOM_DIA, "bomdia-$hoje", "Bom dia!", texto, "treinador")
        }
        return out
    }
}
