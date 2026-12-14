package br.casal.gastos.core.cenario

import java.time.DayOfWeek
import java.time.LocalDateTime

/** Os quatro ambientes do cenário atrás do mascote. */
enum class Ambiente(val rotulo: String) {
    TRABALHO("Trabalho"),
    LAZER("Lazer"),
    CASA("Casa"),
    COMER("Comer"),
}

/** Período do dia, só para tingir o cenário (a arte é a mesma). */
enum class PeriodoDia(val rotulo: String) {
    MANHA("Manhã"),
    TARDE("Tarde"),
    NOITE("Noite"),
}

/**
 * Rotina padrão do mascote e a escolha manual do usuário. Puro Kotlin (sem Android), testável.
 *
 * Rotina (hora cheia, o bloco vale do início até o início do próximo):
 * - seg-sex: 07-08 COMER (café), 08-12 TRABALHO, 12-13 COMER, 13-18 TRABALHO, 18-19 LAZER, 19-20 COMER, 20-22 LAZER;
 * - sáb/dom: 10-18 LAZER;
 * - o resto é CASA.
 *
 * Escolha manual ("override"): um [Ambiente] fixa o cenário; null = "Automático" (segue a rotina).
 */
object RotinaCenario {

    private val DIAS_UTEIS = setOf(
        DayOfWeek.MONDAY, DayOfWeek.TUESDAY, DayOfWeek.WEDNESDAY, DayOfWeek.THURSDAY, DayOfWeek.FRIDAY,
    )

    /** Ambiente pela rotina em [dia] às [hora]:[minuto] (hora 0-23). */
    fun porRotina(dia: DayOfWeek, hora: Int, minuto: Int = 0): Ambiente {
        val h = hora + minuto / 60.0
        return if (dia in DIAS_UTEIS) {
            when {
                h >= 7 && h < 8 -> Ambiente.COMER
                h >= 8 && h < 12 -> Ambiente.TRABALHO
                h >= 12 && h < 13 -> Ambiente.COMER
                h >= 13 && h < 18 -> Ambiente.TRABALHO
                h >= 18 && h < 19 -> Ambiente.LAZER
                h >= 19 && h < 20 -> Ambiente.COMER
                h >= 20 && h < 22 -> Ambiente.LAZER
                else -> Ambiente.CASA
            }
        } else {
            if (h >= 10 && h < 18) Ambiente.LAZER else Ambiente.CASA
        }
    }

    fun porRotina(agora: LocalDateTime): Ambiente = porRotina(agora.dayOfWeek, agora.hour, agora.minute)

    /** A escolha manual vence; sem ela ([manual] null = "Automático") vale a rotina. */
    fun efetivo(manual: Ambiente?, agora: LocalDateTime): Ambiente = manual ?: porRotina(agora)

    /** Manhã 05-12, tarde 12-18, noite 18-05. */
    fun periodo(hora: Int): PeriodoDia = when (((hora % 24) + 24) % 24) {
        in 5..11 -> PeriodoDia.MANHA
        in 12..17 -> PeriodoDia.TARDE
        else -> PeriodoDia.NOITE
    }

    fun periodo(agora: LocalDateTime): PeriodoDia = periodo(agora.hour)

    /**
     * Próximo instante (até 48 h à frente) em que o ambiente da rotina ou o período mudam; serve para a tela
     * agendar a releitura do relógio. null se nada muda (não ocorre com esta rotina).
     */
    fun proximaTroca(agora: LocalDateTime): LocalDateTime? {
        val ambAtual = porRotina(agora)
        val perAtual = periodo(agora)
        var t = agora.withMinute(0).withSecond(0).withNano(0).plusHours(1)
        repeat(48) {
            if (porRotina(t) != ambAtual || periodo(t) != perAtual) return t
            t = t.plusHours(1)
        }
        return null
    }

    /** Preferência em texto: "AUTO" ou o nome do ambiente. */
    fun codificar(manual: Ambiente?): String = manual?.name ?: AUTO

    /** Inverso de [codificar]; ausente, "AUTO" ou inválido = null (Automático). */
    fun decodificar(texto: String?): Ambiente? =
        Ambiente.entries.firstOrNull { it.name == texto }

    const val AUTO = "AUTO"
}
