package br.casal.gastos.core.cenario

import java.time.LocalDate

enum class Evento(val id: String, val nome: String) {
    NATAL("natal", "Natal"),
    ANO_NOVO("ano_novo", "Ano Novo"),
    CARNAVAL("carnaval", "Carnaval"),
    PASCOA("pascoa", "Páscoa"),
    NAMORADOS("namorados", "Dia dos Namorados"),
    FESTA_JUNINA("festa_junina", "Festa Junina"),
    HALLOWEEN("halloween", "Halloween"),
    DIA_DAS_CRIANCAS("dia_das_criancas", "Dia das Crianças");

    /** Arquivo do cenário sazonal no pacote. */
    val arquivo: String get() = "cenarios/sazonal_$id.glb"
}

object CalendarioSazonal {

    /**
     * Prioridade em sobreposições (primeiro vence): NAMORADOS, NATAL, ANO_NOVO, CARNAVAL,
     * PASCOA, HALLOWEEN, DIA_DAS_CRIANCAS, FESTA_JUNINA. A única sobreposição real hoje é
     * Namorados (10-13 jun) dentro da Festa Junina (1 jun - 15 jul).
     */
    val PRIORIDADE: List<Evento> = listOf(
        Evento.NAMORADOS, Evento.NATAL, Evento.ANO_NOVO, Evento.CARNAVAL,
        Evento.PASCOA, Evento.HALLOWEEN, Evento.DIA_DAS_CRIANCAS, Evento.FESTA_JUNINA,
    )

    /** Domingo de Páscoa (calendário gregoriano; algoritmo de Meeus/Jones/Butcher). */
    fun pascoa(ano: Int): LocalDate {
        val a = ano % 19
        val b = ano / 100
        val c = ano % 100
        val d = b / 4
        val e = b % 4
        val f = (b + 8) / 25
        val g = (b - f + 1) / 3
        val h = (19 * a + b - d - g + 15) % 30
        val i = c / 4
        val k = c % 4
        val l = (32 + 2 * e + 2 * i - h - k) % 7
        val m = (a + 11 * h + 22 * l) / 451
        val mes = (h + l - 7 * m + 114) / 31
        val dia = (h + l - 7 * m + 114) % 31 + 1
        return LocalDate.of(ano, mes, dia)
    }

    /** Terça-feira de Carnaval (Páscoa - 47 dias). */
    fun tercaDeCarnaval(ano: Int): LocalDate = pascoa(ano).minusDays(47)

    /** Janela bruta do evento no ano (pode se sobrepor a outras; ver [PRIORIDADE]). ANO_NOVO termina em 2 jan do ano seguinte. */
    fun janela(evento: Evento, ano: Int): ClosedRange<LocalDate> = when (evento) {
        Evento.NATAL -> LocalDate.of(ano, 12, 1)..LocalDate.of(ano, 12, 25)
        Evento.ANO_NOVO -> LocalDate.of(ano, 12, 26)..LocalDate.of(ano + 1, 1, 2)
        Evento.CARNAVAL -> tercaDeCarnaval(ano).minusDays(3)..tercaDeCarnaval(ano).plusDays(1)
        Evento.PASCOA -> pascoa(ano).minusDays(7)..pascoa(ano)
        Evento.NAMORADOS -> LocalDate.of(ano, 6, 10)..LocalDate.of(ano, 6, 13)
        Evento.FESTA_JUNINA -> LocalDate.of(ano, 6, 1)..LocalDate.of(ano, 7, 15)
        Evento.HALLOWEEN -> LocalDate.of(ano, 10, 25)..LocalDate.of(ano, 10, 31)
        Evento.DIA_DAS_CRIANCAS -> LocalDate.of(ano, 10, 8)..LocalDate.of(ano, 10, 12)
    }

    fun eventoEm(data: LocalDate): Evento? =
        PRIORIDADE.firstOrNull { ev ->
            listOf(data.year, data.year - 1).any { data in janela(ev, it) }
        }
}
