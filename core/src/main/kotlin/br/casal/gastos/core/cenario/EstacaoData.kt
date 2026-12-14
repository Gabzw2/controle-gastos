package br.casal.gastos.core.cenario

import java.time.LocalDate
import java.time.Month

/**
 * Camada sazonal do cenário (puro Kotlin, sem Android). [PADRAO] = sem sazonalidade.
 * As estações valem para o BRASIL (hemisfério sul): verão 21/12-20/03, outono 21/03-20/06, inverno 21/06-22/09,
 * primavera 23/09-20/12. [FESTAS] (1/12 a 6/1, inclusive) tem prioridade sobre a estação do calendário.
 */
enum class Estacao(val rotulo: String) {
    PADRAO("Padrão"),
    PRIMAVERA("Primavera"),
    VERAO("Verão"),
    OUTONO("Outono"),
    INVERNO("Inverno"),
    FESTAS("Festas de fim de ano");

    companion object {
        /** Código guardado nas preferências para "Automático" (segue a data). */
        const val AUTO = "AUTO"

        /** Estação do calendário em [data] (hemisfério sul). Nunca devolve [PADRAO]. */
        fun porData(data: LocalDate): Estacao {
            val m = data.monthValue
            val d = data.dayOfMonth
            if (m == 12 || (m == 1 && d <= 6)) return FESTAS
            return when (data.month) {
                Month.JANUARY, Month.FEBRUARY -> VERAO
                Month.MARCH -> if (d <= 20) VERAO else OUTONO
                Month.APRIL, Month.MAY -> OUTONO
                Month.JUNE -> if (d <= 20) OUTONO else INVERNO
                Month.JULY, Month.AUGUST -> INVERNO
                Month.SEPTEMBER -> if (d <= 22) INVERNO else PRIMAVERA
                Month.OCTOBER, Month.NOVEMBER -> PRIMAVERA
                else -> FESTAS // dezembro (já tratado acima)
            }
        }

        /** A escolha manual vence ([PADRAO] desliga a sazonalidade); sem ela ([manual] null = "Automático") vale a data. */
        fun efetiva(manual: Estacao?, data: LocalDate): Estacao = manual ?: porData(data)

        /** Texto guardado nas preferências: "AUTO" para null, senão o nome da constante. */
        fun codificar(manual: Estacao?): String = manual?.name ?: AUTO

        /** Inverso de [codificar]; null, "AUTO", vazio ou valor desconhecido = null ("Automático"). */
        fun decodificar(texto: String?): Estacao? {
            val t = texto?.trim() ?: return null
            if (t.isEmpty() || t.equals(AUTO, ignoreCase = true)) return null
            return entries.firstOrNull { it.name.equals(t, ignoreCase = true) }
        }
    }
}
