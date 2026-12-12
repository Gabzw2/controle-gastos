package br.casal.gastos.core.cenario

import java.time.DayOfWeek
import java.time.LocalDateTime
import java.time.LocalTime

/** Um bloco vale do seu [inicio] até o início do próximo bloco (dando a volta na meia-noite). */
data class Bloco(val inicio: LocalTime, val lugar: Lugar)

/**
 * Blocos de um dia. [normalizados] ordena por horário e, em caso de horários
 * duplicados, o ÚLTIMO da lista original vence.
 */
data class AgendaDia(val blocos: List<Bloco>) {
    val normalizados: List<Bloco> by lazy {
        blocos.withIndex()
            .groupBy { it.value.inicio }
            .map { (_, v) -> v.maxByOrNull { it.index }!!.value }
            .sortedBy { it.inicio }
    }
}

/** Fixação manual: vale até [ate] (exclusivo). */
data class Fixacao(val lugar: Lugar, val ate: LocalDateTime) {
    fun vigente(agora: LocalDateTime): Boolean = agora < ate
}

/** Usa a fixação enquanto não venceu; senão a agenda. */
fun lugarEfetivo(agenda: AgendaCenarios, fixacao: Fixacao?, agora: LocalDateTime): Lugar =
    if (fixacao != null && fixacao.vigente(agora)) fixacao.lugar else agenda.lugarEm(agora)

/**
 * Agenda semanal de um usuário. Dia sem blocos continua com o último bloco
 * efetivo do dia anterior; se a semana toda estiver vazia, o lugar é CASA.
 */
data class AgendaCenarios(val porDia: Map<DayOfWeek, AgendaDia>) {

    private fun blocosDe(dia: DayOfWeek): List<Bloco> = porDia[dia]?.normalizados ?: emptyList()

    fun lugarEm(dataHora: LocalDateTime): Lugar {
        val data = dataHora.toLocalDate()
        for (volta in 0..7) {
            val d = data.minusDays(volta.toLong())
            val blocos = blocosDe(d.dayOfWeek)
            val bloco = if (volta == 0) blocos.lastOrNull { it.inicio <= dataHora.toLocalTime() } else blocos.lastOrNull()
            if (bloco != null) return bloco.lugar
        }
        return Lugar.CASA
    }

    /** Próximo instante (até 7 dias à frente) em que o lugar muda, ou null. */
    fun proximaTroca(dataHora: LocalDateTime): LocalDateTime? {
        val atual = lugarEm(dataHora)
        val limite = dataHora.plusDays(7)
        val data = dataHora.toLocalDate()
        for (dia in 0..7) {
            val d = data.plusDays(dia.toLong())
            for (b in blocosDe(d.dayOfWeek)) {
                val inicio = LocalDateTime.of(d, b.inicio)
                if (inicio <= dataHora || inicio > limite) continue
                if (lugarEm(inicio) != atual) return inicio
            }
        }
        return null
    }

    /** Formato estável: "MON=00:00C,09:00E;TUE=...;...;SUN=..." (dia vazio: "WED="). */
    fun codificar(): String = DayOfWeek.values().joinToString(";") { dia ->
        val blocos = blocosDe(dia).joinToString(",") { b ->
            "%02d:%02d%c".format(b.inicio.hour, b.inicio.minute, letra(b.lugar))
        }
        "${abrev(dia)}=$blocos"
    }

    companion object {
        private fun abrev(d: DayOfWeek) = d.name.take(3)
        private fun letra(l: Lugar) = when (l) { Lugar.ESCRITORIO -> 'E'; Lugar.LAZER -> 'L'; Lugar.CASA -> 'C' }
        private fun lugarDe(c: Char) = when (c) {
            'E' -> Lugar.ESCRITORIO; 'L' -> Lugar.LAZER; 'C' -> Lugar.CASA; else -> null
        }
        private val BLOCO = Regex("""^([01]\d|2[0-3]):([0-5]\d)([ELC])$""")

        /** Devolve null para qualquer entrada inválida. Dias ausentes ficam vazios. */
        fun decodificar(s: String?): AgendaCenarios? {
            if (s == null || s.isBlank()) return null
            val mapa = LinkedHashMap<DayOfWeek, AgendaDia>()
            for (parte in s.trim().split(";")) {
                val kv = parte.split("=")
                if (kv.size != 2) return null
                val dia = DayOfWeek.values().firstOrNull { abrev(it) == kv[0].trim() } ?: return null
                if (dia in mapa) return null
                val blocos = ArrayList<Bloco>()
                if (kv[1].isNotBlank()) {
                    for (b in kv[1].split(",")) {
                        val m = BLOCO.matchEntire(b.trim()) ?: return null
                        val lugar = lugarDe(m.groupValues[3][0]) ?: return null
                        blocos += Bloco(LocalTime.of(m.groupValues[1].toInt(), m.groupValues[2].toInt()), lugar)
                    }
                }
                mapa[dia] = AgendaDia(blocos)
            }
            for (d in DayOfWeek.values()) mapa.putIfAbsent(d, AgendaDia(emptyList()))
            return AgendaCenarios(mapa)
        }

        private fun t(h: Int, m: Int = 0) = LocalTime.of(h, m)

        private fun semana(util: List<Bloco>, fim: List<Bloco>): AgendaCenarios =
            AgendaCenarios(DayOfWeek.values().associateWith {
                AgendaDia(if (it == DayOfWeek.SATURDAY || it == DayOfWeek.SUNDAY) fim else util)
            })

        /** Seg-sex: CASA 00:00, ESCRITORIO 09:00, LAZER 18:00, CASA 22:00; sáb-dom: CASA 00:00, LAZER 10:00, CASA 23:00. */
        val PADRAO: AgendaCenarios = semana(
            listOf(Bloco(t(0), Lugar.CASA), Bloco(t(9), Lugar.ESCRITORIO), Bloco(t(18), Lugar.LAZER), Bloco(t(22), Lugar.CASA)),
            listOf(Bloco(t(0), Lugar.CASA), Bloco(t(10), Lugar.LAZER), Bloco(t(23), Lugar.CASA)),
        )

        /** Quem trabalha à noite: ESCRITORIO 22:00-06:00, CASA 06:00-14:00, LAZER 14:00-22:00, todos os dias. */
        val NOTURNO: AgendaCenarios = semana(
            listOf(Bloco(t(6), Lugar.CASA), Bloco(t(14), Lugar.LAZER), Bloco(t(22), Lugar.ESCRITORIO)),
            listOf(Bloco(t(6), Lugar.CASA), Bloco(t(14), Lugar.LAZER), Bloco(t(22), Lugar.ESCRITORIO)),
        )

        /** Trabalha só seg-sex; sáb-dom livre como no PADRAO, mas sem escritório. */
        val FIM_DE_SEMANA_LIVRE: AgendaCenarios = PADRAO
    }
}
