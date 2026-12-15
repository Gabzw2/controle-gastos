package br.casal.gastos.core.cenario

import java.time.DayOfWeek
import java.time.DayOfWeek.*
import java.time.LocalDateTime
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class RotinaUsuarioTest {
    // segunda 2026-01-05
    private fun seg(h: Int, m: Int = 0) = LocalDateTime.of(2026, 1, 5, h, m)
    private fun dia(d: Int, h: Int, m: Int = 0) = LocalDateTime.of(2026, 1, 4 + d, h, m) // d=1 seg ... 7 dom

    private fun bloco(dias: Set<DayOfWeek>, i: Int, f: Int, a: Ambiente) = BlocoRotina(dias, i * 60, f * 60, a)

    @Test fun bordasInicioInclusivoFimExclusivo() {
        val r = RotinaUsuario(listOf(bloco(setOf(MONDAY), 8, 12, Ambiente.TRABALHO)))
        assertEquals(Ambiente.CASA, r.ambienteEm(seg(7, 59)))
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(seg(8)))
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(seg(11, 59)))
        assertEquals(Ambiente.CASA, r.ambienteEm(seg(12)))
    }

    @Test fun foraDosBlocosECasaEOutrosDias() {
        val r = RotinaUsuario(listOf(bloco(setOf(MONDAY), 8, 12, Ambiente.TRABALHO)))
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(2, 9)))
        assertEquals(Ambiente.CASA, RotinaUsuario(emptyList()).ambienteEm(seg(9)))
    }

    @Test fun atravessaMeiaNoiteEVaiParaODiaSeguinte() {
        val r = RotinaUsuario(listOf(bloco(setOf(MONDAY), 22, 6, Ambiente.TRABALHO)))
        assertEquals(Ambiente.CASA, r.ambienteEm(seg(21, 59)))
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(seg(22)))
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(seg(23, 59)))
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(dia(2, 0)))
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(dia(2, 5, 59)))
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(2, 6)))
        // terça 22h não é bloco (só segunda começa)
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(2, 22)))
    }

    @Test fun domingoNoiteVaiParaSegundaDeMadrugada() {
        val r = RotinaUsuario(listOf(bloco(setOf(SUNDAY), 23, 7, Ambiente.LAZER)))
        assertEquals(Ambiente.LAZER, r.ambienteEm(dia(1, 3))) // segunda 03:00
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(1, 7)))
    }

    @Test fun fimAs24hCobreOFimDoDia() {
        val r = RotinaUsuario(listOf(BlocoRotina(setOf(MONDAY), 20 * 60, 1440, Ambiente.LAZER)))
        assertEquals(Ambiente.LAZER, r.ambienteEm(seg(23, 59)))
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(2, 0)))
    }

    @Test fun fimDeSemana() {
        val r = RotinaUsuario.PADRAO
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(6, 9, 59)))
        assertEquals(Ambiente.LAZER, r.ambienteEm(dia(6, 10)))
        assertEquals(Ambiente.LAZER, r.ambienteEm(dia(7, 17, 59)))
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(7, 18)))
    }

    @Test fun sobreposicaoVenceOMaisCurto() {
        val r = RotinaUsuario(listOf(
            bloco(setOf(MONDAY), 8, 18, Ambiente.TRABALHO),
            bloco(setOf(MONDAY), 12, 13, Ambiente.COMER),
        ))
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(seg(11, 59)))
        assertEquals(Ambiente.COMER, r.ambienteEm(seg(12, 30)))
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(seg(13)))
        // a ordem na lista não importa
        val inv = RotinaUsuario(r.blocos.reversed())
        assertEquals(Ambiente.COMER, inv.ambienteEm(seg(12, 30)))
    }

    @Test fun empateDeDuracaoVenceOUltimo() {
        val r = RotinaUsuario(listOf(
            bloco(setOf(MONDAY), 8, 10, Ambiente.TRABALHO),
            bloco(setOf(MONDAY), 9, 11, Ambiente.LAZER),
        ))
        assertEquals(Ambiente.LAZER, r.ambienteEm(seg(9, 30)))
    }

    @Test fun validarAvisaSobreposicaoEBlocoVazio() {
        val r = RotinaUsuario(listOf(
            bloco(setOf(MONDAY), 8, 18, Ambiente.TRABALHO),
            bloco(setOf(MONDAY), 12, 13, Ambiente.COMER),
            BlocoRotina(setOf(MONDAY), 600, 600, Ambiente.LAZER),
            BlocoRotina(emptySet(), 600, 700, Ambiente.LAZER),
            bloco(setOf(TUESDAY), 12, 13, Ambiente.COMER),
        ))
        val p = r.validar()
        assertEquals(1, p.filterIsInstance<ProblemaRotina.Sobreposicao>().size)
        assertEquals(2, p.filterIsInstance<ProblemaRotina.BlocoInvalido>().size)
        // blocos vazios são ignorados
        assertEquals(Ambiente.TRABALHO, r.ambienteEm(seg(10, 30)))
        assertTrue(RotinaUsuario.PADRAO.validar().isEmpty())
    }

    @Test fun sobreposicaoNaViradaDaMeiaNoite() {
        val r = RotinaUsuario(listOf(
            bloco(setOf(MONDAY), 22, 4, Ambiente.TRABALHO),
            bloco(setOf(TUESDAY), 2, 3, Ambiente.COMER),
        ))
        assertEquals(1, r.validar().size)
    }

    @Test fun serializacaoIdaEVolta() {
        for (p in PresetRotina.TODOS) {
            val txt = p.rotina.serializar()
            assertEquals(p.nome, p.rotina, RotinaUsuario.desserializar(txt))
        }
        val vazia = RotinaUsuario(emptyList())
        assertEquals(vazia, RotinaUsuario.desserializar(vazia.serializar()))
        val fim24 = RotinaUsuario(listOf(BlocoRotina(setOf(FRIDAY), 90, 1440, Ambiente.COMER)))
        assertEquals(fim24, RotinaUsuario.desserializar(fim24.serializar()))
    }

    @Test fun desserializarInvalidoDevolveNull() {
        assertNull(RotinaUsuario.desserializar(null))
        assertNull(RotinaUsuario.desserializar(""))
        assertNull(RotinaUsuario.desserializar("lixo"))
        assertNull(RotinaUsuario.desserializar("v1|1111100,0800,1200,VOAR"))
        assertNull(RotinaUsuario.desserializar("v1|11111,0800,1200,CASA"))
        assertNull(RotinaUsuario.desserializar("v1|1111100,0899,1200,CASA"))
        assertNull(RotinaUsuario.desserializar("v1|1111100,2500,1200,CASA"))
    }

    @Test fun presetPadraoIgualARotinaCenarioEmTodaASemana() {
        for (d in DayOfWeek.entries) for (min in 0 until 1440) {
            assertEquals("$d $min", RotinaCenario.porRotina(d, min / 60, min % 60), RotinaUsuario.PADRAO.ambienteEm(d, min))
        }
    }

    @Test fun presetsTemNomesEBlocosValidos() {
        assertEquals(4, PresetRotina.TODOS.size)
        assertEquals("Padrão (horário comercial)", PresetRotina.TODOS[0].nome)
        assertEquals(setOf("Padrão (horário comercial)", "Trabalho à noite", "Home office", "Estudante"), PresetRotina.TODOS.map { it.nome }.toSet())
        for (p in PresetRotina.TODOS) assertTrue(p.nome, p.rotina.blocos.all { it.valido })
        // trabalho à noite: 22h de segunda é trabalho, 01h de terça também
        assertEquals(Ambiente.TRABALHO, RotinaUsuario.TRABALHO_NOITE.ambienteEm(seg(22)))
        assertEquals(Ambiente.TRABALHO, RotinaUsuario.TRABALHO_NOITE.ambienteEm(dia(2, 1)))
        assertEquals(Ambiente.CASA, RotinaUsuario.TRABALHO_NOITE.ambienteEm(dia(2, 4)))
    }

    @Test fun segmentosCobremODiaInteiro() {
        for (p in PresetRotina.TODOS) for (d in DayOfWeek.entries) {
            val s = p.rotina.segmentosDoDia(d)
            assertEquals(0, s.first().inicio)
            assertEquals(1440, s.last().fim)
            s.zipWithNext().forEach { (a, b) -> assertEquals(a.fim, b.inicio); assertTrue(a.ambiente != b.ambiente) }
        }
        val s = RotinaUsuario.PADRAO.segmentosDoDia(MONDAY)
        assertEquals(Segmento(0, 420, Ambiente.CASA), s.first())
        assertEquals(Segmento(480, 720, Ambiente.TRABALHO), s[2])
    }

    @Test fun proximaTroca() {
        val r = RotinaUsuario.PADRAO
        assertEquals(seg(12), r.proximaTroca(seg(10, 15)))
        assertEquals(seg(8), r.proximaTroca(seg(7, 59)))
        // 22h segunda -> CASA até terça 07:00
        assertEquals(dia(2, 7), r.proximaTroca(seg(23)))
        // sexta 22h -> sábado 10h
        assertEquals(dia(6, 10), r.proximaTroca(dia(5, 22)))
        // blocos adjacentes de mesmo ambiente não contam como troca
        val dois = RotinaUsuario(listOf(
            bloco(setOf(MONDAY), 8, 10, Ambiente.TRABALHO),
            bloco(setOf(MONDAY), 10, 12, Ambiente.TRABALHO),
        ))
        assertEquals(seg(12), dois.proximaTroca(seg(8, 30)))
        assertNull(RotinaUsuario(emptyList()).proximaTroca(seg(9)))
        // domingo à noite -> segunda
        assertEquals(seg(7).plusDays(0), r.proximaTroca(LocalDateTime.of(2026, 1, 4, 23, 0)))
        assertNotNull(r.proximaTroca(seg(9)))
    }

    @Test fun proximaTrocaComBlocoQueAtravessaAMeiaNoite() {
        val r = RotinaUsuario.TRABALHO_NOITE
        assertEquals(dia(2, 3), r.proximaTroca(seg(23)))
    }

    @Test fun copiarDiaParaDiasUteis() {
        val r = RotinaUsuario.PADRAO.copiarDia(SATURDAY, setOf(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY))
        // seg-sex agora seguem o sábado (lazer 10-18); trabalho some
        assertEquals(Ambiente.LAZER, r.ambienteEm(dia(3, 10)))
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(3, 9)))
        assertEquals(Ambiente.CASA, r.ambienteEm(dia(3, 8, 30)))
        assertEquals(Ambiente.LAZER, r.ambienteEm(dia(6, 10)))
        assertEquals(Ambiente.LAZER, r.ambienteEm(dia(7, 10)))
        assertEquals(1, r.blocos.size)
    }

    @Test fun copiarDiaDeSegundaMantemFimDeSemana() {
        val r = RotinaUsuario.PADRAO.copiarDia(MONDAY, setOf(MONDAY, TUESDAY, WEDNESDAY, THURSDAY, FRIDAY))
        assertEquals(RotinaUsuario.PADRAO, r)
    }

    @Test fun proximaTrocaFimDeBlocoDeDomingoQueAtravessaParaSegunda() {
        // domingo 22:00-06:00 (fimAbs passa de 10080): segunda 01:00 a próxima troca é às 06:00
        val r = RotinaUsuario(listOf(bloco(setOf(SUNDAY), 22, 6, Ambiente.LAZER)))
        val agora = seg(1)
        assertEquals(Ambiente.LAZER, r.ambienteEm(agora))
        val troca = r.proximaTroca(agora)
        assertNotNull(troca)
        assertEquals(300L, java.time.Duration.between(agora, troca).toMinutes())
    }
}
