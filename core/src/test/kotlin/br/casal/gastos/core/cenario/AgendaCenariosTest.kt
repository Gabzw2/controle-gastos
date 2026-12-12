package br.casal.gastos.core.cenario

import org.junit.Assert.*
import org.junit.Test
import java.time.*

class AgendaCenariosTest {
    // 2026-01-05 é segunda
    private fun dt(dia: Int, h: Int, m: Int = 0) = LocalDateTime.of(2026, 1, dia, h, m)
    private val seg = 5; private val dom = 11

    @Test fun padraoDiaUtil() {
        val a = AgendaCenarios.PADRAO
        assertEquals(Lugar.CASA, a.lugarEm(dt(seg, 8, 59)))
        assertEquals(Lugar.ESCRITORIO, a.lugarEm(dt(seg, 9)))
        assertEquals(Lugar.LAZER, a.lugarEm(dt(seg, 18)))
        assertEquals(Lugar.CASA, a.lugarEm(dt(seg, 22)))
    }

    @Test fun padraoFimDeSemana() {
        val a = AgendaCenarios.PADRAO
        assertEquals(Lugar.CASA, a.lugarEm(dt(10, 9, 59)))
        assertEquals(Lugar.LAZER, a.lugarEm(dt(10, 10)))
        assertEquals(Lugar.CASA, a.lugarEm(dt(dom, 23)))
    }

    @Test fun domingoParaSegundaViraCasa() {
        val a = AgendaCenarios.PADRAO
        assertEquals(Lugar.CASA, a.lugarEm(LocalDateTime.of(2026, 1, 12, 0, 0)))
        assertEquals(DayOfWeek.MONDAY, LocalDate.of(2026, 1, 12).dayOfWeek)
    }

    @Test fun noturnoAtravessaMeiaNoite() {
        val a = AgendaCenarios.NOTURNO
        assertEquals(Lugar.ESCRITORIO, a.lugarEm(dt(seg, 23)))
        assertEquals(Lugar.ESCRITORIO, a.lugarEm(dt(6, 0, 30)))
        assertEquals(Lugar.ESCRITORIO, a.lugarEm(dt(6, 5, 59)))
        assertEquals(Lugar.CASA, a.lugarEm(dt(6, 6)))
        assertEquals(Lugar.LAZER, a.lugarEm(dt(6, 14)))
        assertEquals(Lugar.ESCRITORIO, a.lugarEm(dt(6, 22)))
    }

    @Test fun proximaTroca() {
        val a = AgendaCenarios.PADRAO
        assertEquals(dt(seg, 9), a.proximaTroca(dt(seg, 8)))
        assertEquals(dt(seg, 18), a.proximaTroca(dt(seg, 9)))
        // 22:00 seg -> CASA até terça 09:00 (00:00 de terça não muda o lugar)
        assertEquals(dt(6, 9), a.proximaTroca(dt(seg, 22, 30)))
    }

    @Test fun proximaTrocaNoturnaAtravessaMeiaNoite() {
        assertEquals(dt(6, 6), AgendaCenarios.NOTURNO.proximaTroca(dt(seg, 23)))
    }

    @Test fun proximaTrocaNulaQuandoNuncaMuda() {
        val a = AgendaCenarios(mapOf(DayOfWeek.MONDAY to AgendaDia(listOf(Bloco(LocalTime.MIDNIGHT, Lugar.LAZER)))))
        assertEquals(Lugar.LAZER, a.lugarEm(dt(seg, 12)))
        assertNull(a.proximaTroca(dt(seg, 12)))
    }

    @Test fun diaSemBlocosUsaFinalDoAnterior() {
        val a = AgendaCenarios(mapOf(
            DayOfWeek.MONDAY to AgendaDia(listOf(Bloco(LocalTime.of(8, 0), Lugar.ESCRITORIO), Bloco(LocalTime.of(20, 0), Lugar.LAZER))),
        ))
        assertEquals(Lugar.LAZER, a.lugarEm(dt(6, 3)))  // terça vazia
        assertEquals(Lugar.LAZER, a.lugarEm(dt(6, 15)))
        // antes do primeiro bloco na segunda: ainda vale o último bloco da semana anterior (LAZER)
        assertEquals(Lugar.LAZER, a.lugarEm(dt(seg, 7)))
    }

    @Test fun semanaVaziaECasa() {
        assertEquals(Lugar.CASA, AgendaCenarios(emptyMap()).lugarEm(dt(seg, 12)))
        assertNull(AgendaCenarios(emptyMap()).proximaTroca(dt(seg, 12)))
    }

    @Test fun duplicadosUltimoVenceEOrdena() {
        val dia = AgendaDia(listOf(
            Bloco(LocalTime.of(18, 0), Lugar.LAZER),
            Bloco(LocalTime.of(9, 0), Lugar.CASA),
            Bloco(LocalTime.of(9, 0), Lugar.ESCRITORIO),
        ))
        assertEquals(listOf(Bloco(LocalTime.of(9, 0), Lugar.ESCRITORIO), Bloco(LocalTime.of(18, 0), Lugar.LAZER)), dia.normalizados)
        val a = AgendaCenarios(DayOfWeek.values().associateWith { dia })
        assertEquals(Lugar.ESCRITORIO, a.lugarEm(dt(seg, 10)))
    }

    @Test fun codificarPadrao() {
        val s = AgendaCenarios.PADRAO.codificar()
        assertTrue(s.startsWith("MON=00:00C,09:00E,18:00L,22:00C;TUE="))
        assertTrue(s.endsWith("SUN=00:00C,10:00L,23:00C"))
    }

    @Test fun idaEVolta() {
        for (a in listOf(AgendaCenarios.PADRAO, AgendaCenarios.NOTURNO)) {
            assertEquals(a, AgendaCenarios.decodificar(a.codificar()))
        }
        val c = AgendaCenarios.decodificar("MON=08:30E")!!
        assertEquals("MON=08:30E;TUE=;WED=;THU=;FRI=;SAT=;SUN=", c.codificar())
        assertEquals(c.codificar(), AgendaCenarios.decodificar(c.codificar())!!.codificar())
    }

    @Test fun decodificarInvalidos() {
        listOf("", "   ", "lixo", "MON", "MON=25:00C", "MON=09:00X", "MON=9:00C", "FOO=09:00C",
            "MON=09:00C;MON=10:00L", "MON=09:00C,,10:00L", "MON=09:60C", "MON=09:00C=1")
            .forEach { assertNull("deveria ser nulo: '$it'", AgendaCenarios.decodificar(it)) }
        assertNull(AgendaCenarios.decodificar(null))
    }

    @Test fun fixacaoValidaEVencida() {
        val a = AgendaCenarios.PADRAO
        val fix = Fixacao(Lugar.CASA, dt(seg + 1, 8))
        assertEquals(Lugar.CASA, lugarEfetivo(a, fix, dt(seg, 10)))      // agenda diria ESCRITORIO
        assertEquals(Lugar.CASA, lugarEfetivo(a, fix, dt(seg + 1, 7, 59)))
        assertEquals(Lugar.CASA, lugarEfetivo(a, fix, dt(seg + 1, 8)))   // vencida: agenda diz CASA (antes das 9)
        assertEquals(Lugar.ESCRITORIO, lugarEfetivo(a, fix, dt(seg + 1, 10)))
        assertEquals(Lugar.ESCRITORIO, lugarEfetivo(a, null, dt(seg, 10)))
        assertFalse(fix.vigente(dt(seg + 1, 8)))
        assertTrue(fix.vigente(dt(seg + 1, 7)))
    }
}
