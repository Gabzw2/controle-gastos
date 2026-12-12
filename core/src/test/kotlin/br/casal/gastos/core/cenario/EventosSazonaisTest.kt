package br.casal.gastos.core.cenario

import org.junit.Assert.*
import org.junit.Test
import java.time.LocalDate

class EventosSazonaisTest {
    private fun d(a: Int, m: Int, dia: Int) = LocalDate.of(a, m, dia)

    @Test fun pascoas() {
        assertEquals(d(2024, 3, 31), CalendarioSazonal.pascoa(2024))
        assertEquals(d(2025, 4, 20), CalendarioSazonal.pascoa(2025))
        assertEquals(d(2026, 4, 5), CalendarioSazonal.pascoa(2026))
        assertEquals(d(2027, 3, 28), CalendarioSazonal.pascoa(2027))
        assertEquals(d(2038, 4, 25), CalendarioSazonal.pascoa(2038))
    }

    @Test fun carnaval2026() {
        assertEquals(d(2026, 2, 17), CalendarioSazonal.tercaDeCarnaval(2026))
        val j = CalendarioSazonal.janela(Evento.CARNAVAL, 2026)
        assertEquals(d(2026, 2, 14), j.start)
        assertEquals(d(2026, 2, 18), j.endInclusive)
        assertEquals(Evento.CARNAVAL, CalendarioSazonal.eventoEm(d(2026, 2, 17)))
        assertEquals(Evento.CARNAVAL, CalendarioSazonal.eventoEm(d(2026, 2, 18)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 2, 19)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 2, 13)))
    }

    @Test fun pascoaJanela() {
        assertEquals(Evento.PASCOA, CalendarioSazonal.eventoEm(d(2026, 3, 29)))
        assertEquals(Evento.PASCOA, CalendarioSazonal.eventoEm(d(2026, 4, 5)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 4, 6)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 3, 28)))
    }

    @Test fun viradaDeAno() {
        assertEquals(Evento.NATAL, CalendarioSazonal.eventoEm(d(2025, 12, 25)))
        assertEquals(Evento.ANO_NOVO, CalendarioSazonal.eventoEm(d(2025, 12, 26)))
        assertEquals(Evento.ANO_NOVO, CalendarioSazonal.eventoEm(d(2025, 12, 31)))
        assertEquals(Evento.ANO_NOVO, CalendarioSazonal.eventoEm(d(2026, 1, 1)))
        assertEquals(Evento.ANO_NOVO, CalendarioSazonal.eventoEm(d(2026, 1, 2)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 1, 3)))
        assertEquals(Evento.NATAL, CalendarioSazonal.eventoEm(d(2026, 12, 1)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 11, 30)))
    }

    @Test fun juninaENamorados() {
        assertEquals(Evento.FESTA_JUNINA, CalendarioSazonal.eventoEm(d(2026, 6, 1)))
        assertEquals(Evento.FESTA_JUNINA, CalendarioSazonal.eventoEm(d(2026, 6, 9)))
        for (dia in 10..13) assertEquals(Evento.NAMORADOS, CalendarioSazonal.eventoEm(d(2026, 6, dia)))
        assertEquals(Evento.FESTA_JUNINA, CalendarioSazonal.eventoEm(d(2026, 6, 14)))
        assertEquals(Evento.FESTA_JUNINA, CalendarioSazonal.eventoEm(d(2026, 7, 15)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 7, 16)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 5, 31)))
    }

    @Test fun outubro() {
        assertNull(CalendarioSazonal.eventoEm(d(2026, 10, 7)))
        assertEquals(Evento.DIA_DAS_CRIANCAS, CalendarioSazonal.eventoEm(d(2026, 10, 8)))
        assertEquals(Evento.DIA_DAS_CRIANCAS, CalendarioSazonal.eventoEm(d(2026, 10, 12)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 10, 13)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 10, 24)))
        assertEquals(Evento.HALLOWEEN, CalendarioSazonal.eventoEm(d(2026, 10, 25)))
        assertEquals(Evento.HALLOWEEN, CalendarioSazonal.eventoEm(d(2026, 10, 31)))
        assertNull(CalendarioSazonal.eventoEm(d(2026, 11, 1)))
    }

    @Test fun arquivosEIds() {
        assertEquals("cenarios/sazonal_festa_junina.glb", Evento.FESTA_JUNINA.arquivo)
        assertEquals("cenarios/sazonal_natal.glb", Evento.NATAL.arquivo)
        assertEquals(8, Evento.values().size)
        assertEquals(Evento.values().size, Evento.values().map { it.id }.toSet().size)
    }

    @Test fun semSobreposicaoInesperadaEmVariosAnos() {
        // Qualquer data deve devolver no máximo 1 evento e nunca lançar exceção.
        for (ano in 2024..2040) {
            var dia = d(ano, 1, 1)
            while (dia.year == ano) { CalendarioSazonal.eventoEm(dia); dia = dia.plusDays(1) }
        }
    }
}
