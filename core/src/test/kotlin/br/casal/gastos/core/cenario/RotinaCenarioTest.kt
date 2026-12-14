package br.casal.gastos.core.cenario

import java.time.DayOfWeek
import java.time.LocalDateTime
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class RotinaCenarioTest {
    private val seg = DayOfWeek.MONDAY

    @Test fun cafeDaManha() = assertEquals(Ambiente.COMER, RotinaCenario.porRotina(seg, 7, 30))
    @Test fun manhaDeTrabalho() {
        assertEquals(Ambiente.TRABALHO, RotinaCenario.porRotina(seg, 8))
        assertEquals(Ambiente.TRABALHO, RotinaCenario.porRotina(seg, 11, 59))
    }
    @Test fun almoco() {
        assertEquals(Ambiente.COMER, RotinaCenario.porRotina(DayOfWeek.WEDNESDAY, 12))
        assertEquals(Ambiente.COMER, RotinaCenario.porRotina(DayOfWeek.WEDNESDAY, 12, 59))
    }
    @Test fun tardeDeTrabalho() {
        assertEquals(Ambiente.TRABALHO, RotinaCenario.porRotina(DayOfWeek.FRIDAY, 13))
        assertEquals(Ambiente.TRABALHO, RotinaCenario.porRotina(DayOfWeek.FRIDAY, 17, 59))
    }
    @Test fun fimDeExpedienteELazer() {
        assertEquals(Ambiente.LAZER, RotinaCenario.porRotina(seg, 18))
        assertEquals(Ambiente.COMER, RotinaCenario.porRotina(seg, 19, 30))
        assertEquals(Ambiente.LAZER, RotinaCenario.porRotina(seg, 20))
        assertEquals(Ambiente.LAZER, RotinaCenario.porRotina(seg, 21, 59))
    }
    @Test fun noiteEMadrugadaSaoCasa() {
        assertEquals(Ambiente.CASA, RotinaCenario.porRotina(seg, 22))
        assertEquals(Ambiente.CASA, RotinaCenario.porRotina(seg, 3))
        assertEquals(Ambiente.CASA, RotinaCenario.porRotina(seg, 6, 59))
    }
    @Test fun fimDeSemana() {
        for (d in listOf(DayOfWeek.SATURDAY, DayOfWeek.SUNDAY)) {
            assertEquals(Ambiente.CASA, RotinaCenario.porRotina(d, 9, 59))
            assertEquals(Ambiente.LAZER, RotinaCenario.porRotina(d, 10))
            assertEquals(Ambiente.LAZER, RotinaCenario.porRotina(d, 12)) // sem almoço de semana no fim de semana
            assertEquals(Ambiente.LAZER, RotinaCenario.porRotina(d, 17, 59))
            assertEquals(Ambiente.CASA, RotinaCenario.porRotina(d, 18))
            assertEquals(Ambiente.CASA, RotinaCenario.porRotina(d, 21))
        }
    }
    @Test fun porDataHora() {
        // 2026-12-14 é segunda-feira
        assertEquals(Ambiente.TRABALHO, RotinaCenario.porRotina(LocalDateTime.of(2026, 12, 14, 9, 0)))
        assertEquals(Ambiente.LAZER, RotinaCenario.porRotina(LocalDateTime.of(2026, 12, 19, 11, 0))) // sábado
    }
    @Test fun manualVenceAutomaticoSegue() {
        val agora = LocalDateTime.of(2026, 12, 14, 9, 0)
        assertEquals(Ambiente.COMER, RotinaCenario.efetivo(Ambiente.COMER, agora))
        assertEquals(Ambiente.TRABALHO, RotinaCenario.efetivo(null, agora))
    }
    @Test fun periodos() {
        assertEquals(PeriodoDia.NOITE, RotinaCenario.periodo(4))
        assertEquals(PeriodoDia.MANHA, RotinaCenario.periodo(5))
        assertEquals(PeriodoDia.MANHA, RotinaCenario.periodo(11))
        assertEquals(PeriodoDia.TARDE, RotinaCenario.periodo(12))
        assertEquals(PeriodoDia.TARDE, RotinaCenario.periodo(17))
        assertEquals(PeriodoDia.NOITE, RotinaCenario.periodo(18))
        assertEquals(PeriodoDia.NOITE, RotinaCenario.periodo(23))
        assertEquals(PeriodoDia.NOITE, RotinaCenario.periodo(0))
    }
    @Test fun proximaTroca() {
        // seg 09:15 TRABALHO/manhã -> 12:00 (almoço e tarde)
        assertEquals(LocalDateTime.of(2026, 12, 14, 12, 0), RotinaCenario.proximaTroca(LocalDateTime.of(2026, 12, 14, 9, 15)))
        // seg 22:30 CASA/noite -> terça 05:00 (manhã)
        assertEquals(LocalDateTime.of(2026, 12, 15, 5, 0), RotinaCenario.proximaTroca(LocalDateTime.of(2026, 12, 14, 22, 30)))
    }
    @Test fun codificar() {
        assertEquals("AUTO", RotinaCenario.codificar(null))
        assertEquals("CASA", RotinaCenario.codificar(Ambiente.CASA))
        assertNull(RotinaCenario.decodificar("AUTO"))
        assertNull(RotinaCenario.decodificar(null))
        assertNull(RotinaCenario.decodificar("lixo"))
        assertEquals(Ambiente.COMER, RotinaCenario.decodificar("COMER"))
        Ambiente.entries.forEach { assertEquals(it, RotinaCenario.decodificar(RotinaCenario.codificar(it))) }
    }
}
