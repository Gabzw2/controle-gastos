package br.casal.gastos.core.treinador.falas

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.LocalDateTime

class LembretesTest {
    private val domingo = LocalDateTime.of(2026, 12, 20, 9, 0)
    private val terca = LocalDateTime.of(2026, 12, 15, 9, 0)
    private val resumo = EntradaResumo(61200, 70200, 1, 3, 0, 0, 4800, 31)

    @Test
    fun domingoUmaVezSo() {
        val primeira = Lembretes.devidos(domingo, PrefsLembrete(), emptyList(), resumo)
        assertEquals(1, primeira.count { it.tipo == TipoLembrete.RESUMO_SEMANAL })
        val r = primeira.single()
        assertEquals("Sua semana", r.titulo)
        assertEquals(4, r.texto.lines().size) // 3 frases + sugestão

        val jaEnviado = PrefsLembrete(ultimoResumoSemanalEpochDay = LocalDate.of(2026, 12, 20).toEpochDay())
        assertTrue(Lembretes.devidos(domingo, jaEnviado, emptyList(), resumo).none { it.tipo == TipoLembrete.RESUMO_SEMANAL })
        // domingo seguinte volta
        val semanaSeguinte = domingo.plusDays(7)
        assertEquals(1, Lembretes.devidos(semanaSeguinte, jaEnviado, emptyList(), resumo).count { it.tipo == TipoLembrete.RESUMO_SEMANAL })
    }

    @Test
    fun resumoSoNoDomingo() {
        assertTrue(Lembretes.devidos(terca, PrefsLembrete(), emptyList(), resumo).isEmpty())
    }

    @Test
    fun contaDeAmanha() {
        val contas = listOf(ContaLembrete("c1", "Luz", 18000, 1), ContaLembrete("c2", "Água", 9000, 3), ContaLembrete("c3", "Net", 12000, 0))
        val l = Lembretes.devidos(terca, PrefsLembrete(), contas, resumo).filter { it.tipo == TipoLembrete.CONTA }
        assertEquals(2, l.size)
        assertTrue(l[0].texto.contains("Luz (R$ 180) vence amanhã"))
        assertEquals("Conta para amanhã", l[0].titulo)
        assertTrue(l[1].texto.contains("hoje"))
        assertEquals("contas", l[0].rota)
    }

    @Test
    fun nadaComTudoDesligado() {
        val off = PrefsLembrete(resumoDomingoAtivo = false, lembretesAtivos = false, bomDiaAtivo = false)
        val contas = listOf(ContaLembrete("c1", "Luz", 18000, 0))
        assertTrue(Lembretes.devidos(domingo, off, contas, resumo, 2823, "FOLGA").isEmpty())
    }

    @Test
    fun bomDiaSoQuandoLigadoEUmaVezPorDia() {
        assertTrue(Lembretes.devidos(terca, PrefsLembrete(), emptyList(), null, 2823, "FOLGA").none { it.tipo == TipoLembrete.BOM_DIA })
        val ligado = PrefsLembrete(bomDiaAtivo = true)
        val b = Lembretes.devidos(terca, ligado, emptyList(), null, 2823, "FOLGA").single()
        assertEquals("Hoje dá R$ 28,23 com tranquilidade ☀️", b.texto)
        val jaFoi = ligado.copy(ultimoBomDiaEpochDay = terca.toLocalDate().toEpochDay())
        assertTrue(Lembretes.devidos(terca, jaFoi, emptyList(), null, 2823, "FOLGA").isEmpty())
        assertTrue(Lembretes.devidos(terca, ligado, emptyList(), null, 0, "SEM_DADOS").isEmpty())
    }

    @Test
    fun tomDosLembretes() {
        val contas = listOf(ContaLembrete("c1", "Luz", 18000, 0))
        Lembretes.devidos(domingo, PrefsLembrete(bomDiaAtivo = true), contas, resumo, 0, "ZERADO").forEach {
            assertTrue(it.texto, Tom.ok(it.texto + " " + it.titulo))
        }
    }
}
