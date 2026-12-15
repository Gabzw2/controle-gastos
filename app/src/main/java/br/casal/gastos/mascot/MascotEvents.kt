package br.casal.gastos.mascot

/*
 * Eventos do app que o mascote "sente" e o clipe de esqueleto que cada um dispara. Lógica PURA (sem Android):
 * o MascotClipPlayer.play(evento) usa [MascotEvents.resolveClip]; as telas postam eventos em [MascotEventBus] e o card
 * do Resumo os consome quando volta a ficar visível.
 */
enum class MascotEvent {
    /** Gasto alto lançado ([MascotEvents.BIG_EXPENSE_CENTS] ou mais): surpreso. */
    BIG_EXPENSE,

    /** Ganho lançado: comemorar. */
    INCOME,

    /** Meta do mês atingida (guardou [MascotEvents.GOAL_SAVINGS_RATE] dos ganhos): comemorar. */
    GOAL_REACHED,

    /** Gastos passaram dos ganhos do mês: o mascote "pensa" junto (nunca bravo: o treinador não dá bronca). */
    BUDGET_EXCEEDED,

    /** Revisão de nomes/categorias dos lançamentos detectados: pensar. */
    NAME_REVIEW,

    /** Muitos toques seguidos: tímido. (O próprio player detecta; o evento existe para testes e uso manual.) */
    REPEATED_TAPS,

    /** Ficou parado por muito tempo: dormir. (O player faz sozinho com o loop; aqui é o mapeamento.) */
    INACTIVITY,

    /** Pagamento de dívida registrado. */
    DEBT_PAID,

    /** Dívida quitada. */
    DEBT_CLEARED,

    /** Depósito numa meta / marco cruzado. */
    GOAL_STEP,

    /** Check-in feito / marco de sequência. */
    STREAK,

    /** Conquista desbloqueada. */
    ACHIEVEMENT,

    /** Lançamentos importados de um print. */
    PRINT_READ,
}

object MascotEvents {
    /** Gasto a partir do qual o mascote se assusta (R$ 500,00). */
    const val BIG_EXPENSE_CENTS = 50_000L

    /** Meta do mês: sobrar pelo menos 20% dos ganhos. */
    const val GOAL_SAVINGS_RATE = 0.20

    fun clipFor(e: MascotEvent): String = when (e) {
        MascotEvent.BIG_EXPENSE -> MascotClipNames.SURPRISED
        MascotEvent.INCOME, MascotEvent.GOAL_REACHED -> MascotClipNames.CELEBRATE
        MascotEvent.BUDGET_EXCEEDED -> MascotClipNames.THINK
        MascotEvent.DEBT_PAID, MascotEvent.DEBT_CLEARED, MascotEvent.GOAL_STEP, MascotEvent.STREAK,
        MascotEvent.ACHIEVEMENT, MascotEvent.PRINT_READ -> MascotClipNames.CELEBRATE
        MascotEvent.NAME_REVIEW -> MascotClipNames.THINK
        MascotEvent.REPEATED_TAPS -> MascotClipNames.SHY
        MascotEvent.INACTIVITY -> MascotClipNames.SLEEP
    }

    /** Clipe antigo que serve de substituto em modelos ainda sem o clipe novo (null = não faz nada). */
    fun fallbackFor(e: MascotEvent): String? = when (e) {
        MascotEvent.BIG_EXPENSE, MascotEvent.BUDGET_EXCEEDED -> MascotClipNames.ATTENTION
        MascotEvent.INCOME, MascotEvent.GOAL_REACHED -> MascotClipNames.HAPPY
        MascotEvent.DEBT_PAID, MascotEvent.DEBT_CLEARED, MascotEvent.GOAL_STEP, MascotEvent.STREAK,
        MascotEvent.ACHIEVEMENT, MascotEvent.PRINT_READ -> MascotClipNames.HAPPY
        MascotEvent.NAME_REVIEW, MascotEvent.REPEATED_TAPS, MascotEvent.INACTIVITY -> null
    }

    /** O clipe a tocar para [e] no modelo cujos clipes [has] diz quais existem; null se nem o substituto existir. */
    fun resolveClip(e: MascotEvent, has: (String) -> Boolean): String? {
        val main = clipFor(e)
        if (has(main)) return main
        val fb = fallbackFor(e)
        return if (fb != null && has(fb)) fb else null
    }

    /** Evento de um lançamento salvo: ganho -> comemorar; gasto alto -> surpreso; o resto não reage. */
    fun forTransaction(isIncome: Boolean, cents: Long): MascotEvent? = when {
        isIncome && cents > 0 -> MascotEvent.INCOME
        !isIncome && cents >= BIG_EXPENSE_CENTS -> MascotEvent.BIG_EXPENSE
        else -> null
    }

    /**
     * Evento ao passar de [prev] para [now] (mesmo mês): cruzar para saldo negativo faz o mascote "pensar" junto; cruzar a meta de
     * poupança dá comemoração. Sem [prev] (ou com ele vazio, antes dos dados chegarem) não há evento: evita falso alarme
     * na carga inicial. O estouro tem prioridade.
     */
    fun forMonth(prev: MascotMonth?, now: MascotMonth): MascotEvent? {
        if (prev == null || (prev.incomeCents == 0L && prev.expenseCents == 0L)) return null
        if (prev.balanceCents >= 0 && now.balanceCents < 0) return MascotEvent.BUDGET_EXCEEDED
        if (now.incomeCents > 0 && !reachedGoal(prev) && reachedGoal(now)) return MascotEvent.GOAL_REACHED
        return null
    }

    fun reachedGoal(m: MascotMonth): Boolean =
        m.incomeCents > 0 && m.balanceCents >= (m.incomeCents * GOAL_SAVINGS_RATE).toLong()
}

/**
 * Caixa de correio de um evento só entre telas (ex.: salvar um lançamento fecha a tela de edição; o Resumo, que tem o
 * mascote, só volta a ficar visível depois). Vale o último evento postado e expira em [TTL_MS].
 */
object MascotEventBus {
    const val TTL_MS = 20_000L

    private var pending: MascotEvent? = null
    private var postedAt = 0L

    @Synchronized
    fun post(event: MascotEvent?, nowMs: Long = System.currentTimeMillis()) {
        if (event == null) return
        pending = event
        postedAt = nowMs
    }

    /** Entrega (e apaga) o evento pendente, se ainda estiver dentro do prazo. */
    @Synchronized
    fun consume(nowMs: Long = System.currentTimeMillis()): MascotEvent? {
        val e = pending
        pending = null
        return if (e != null && nowMs - postedAt <= TTL_MS) e else null
    }
}
