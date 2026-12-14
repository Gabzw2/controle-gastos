package br.casal.gastos.core.cenario

import java.time.LocalDate
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class EstacaoDataTest {
    private fun d(dia: Int, mes: Int, ano: Int = 2026) = LocalDate.of(ano, mes, dia)

    @Test fun bordaVeraoOutono() {
        assertEquals(Estacao.VERAO, Estacao.porData(d(20, 3)))
        assertEquals(Estacao.OUTONO, Estacao.porData(d(21, 3)))
    }
    @Test fun bordaPrimaveraFestas() {
        assertEquals(Estacao.PRIMAVERA, Estacao.porData(d(30, 11)))
        assertEquals(Estacao.FESTAS, Estacao.porData(d(1, 12)))
    }
    @Test fun festasTemPrioridadeSobreOVerao() {
        assertEquals(Estacao.FESTAS, Estacao.porData(d(21, 12)))
        assertEquals(Estacao.FESTAS, Estacao.porData(d(31, 12)))
        assertEquals(Estacao.FESTAS, Estacao.porData(d(1, 1)))
        assertEquals(Estacao.FESTAS, Estacao.porData(d(6, 1)))
        assertEquals(Estacao.VERAO, Estacao.porData(d(7, 1)))
    }
    @Test fun bordasDeOutonoInvernoPrimavera() {
        assertEquals(Estacao.OUTONO, Estacao.porData(d(20, 6)))
        assertEquals(Estacao.INVERNO, Estacao.porData(d(21, 6)))
        assertEquals(Estacao.INVERNO, Estacao.porData(d(22, 9)))
        assertEquals(Estacao.PRIMAVERA, Estacao.porData(d(23, 9)))
    }
    @Test fun anoTodoNuncaDevolvePadraoECobreOsMeses() {
        var dia = d(1, 1)
        val vistas = mutableSetOf<Estacao>()
        repeat(366) {
            val e = Estacao.porData(dia)
            assertTrue(e != Estacao.PADRAO)
            vistas += e
            dia = dia.plusDays(1)
        }
        assertEquals(Estacao.entries.toSet() - Estacao.PADRAO, vistas)
        assertEquals(Estacao.VERAO, Estacao.porData(d(15, 2)))
        assertEquals(Estacao.INVERNO, Estacao.porData(d(15, 7)))
        assertEquals(Estacao.PRIMAVERA, Estacao.porData(d(15, 10)))
    }
    @Test fun codificarEDecodificar() {
        assertEquals("AUTO", Estacao.codificar(null))
        assertNull(Estacao.decodificar("AUTO"))
        assertNull(Estacao.decodificar(null))
        assertNull(Estacao.decodificar(""))
        assertNull(Estacao.decodificar("lixo"))
        for (e in Estacao.entries) assertEquals(e, Estacao.decodificar(Estacao.codificar(e)))
        assertEquals(Estacao.INVERNO, Estacao.decodificar("inverno"))
    }
    @Test fun manualVenceEPadraoDesliga() {
        assertEquals(Estacao.PADRAO, Estacao.efetiva(Estacao.PADRAO, d(15, 7)))
        assertEquals(Estacao.OUTONO, Estacao.efetiva(Estacao.OUTONO, d(15, 7)))
        assertEquals(Estacao.INVERNO, Estacao.efetiva(null, d(15, 7)))
    }
    @Test fun rotulosEmPortugues() {
        assertEquals("Padrão", Estacao.PADRAO.rotulo)
        assertEquals("Verão", Estacao.VERAO.rotulo)
        assertEquals("Festas de fim de ano", Estacao.FESTAS.rotulo)
    }
}
