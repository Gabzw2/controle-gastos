package br.casal.gastos.core.treinador.falas

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class ResumoSemanalTest {
    private fun entrada(
        gastos: Long = 61200, anterior: Long = 70200, semGasto: Int = 0, seq: Int = 0, pago: Long = 0, guardado: Long = 0,
        porDia: Long = 4800, env: Pair<String, Int>? = null, gatilho: String? = null, conta: Pair<String, Long>? = null,
    ) = EntradaResumo(gastos, anterior, semGasto, seq, pago, guardado, porDia, 31, envelopeMaisApertado = env, gatilho = gatilho, contaDaSemana = conta)

    @Test
    fun exemploDaSpec() {
        val r = ResumoSemanal.montar(entrada(semGasto = 2))
        assertEquals("Sua semana", r.titulo)
        assertEquals(3, r.frases.size)
        assertEquals("Foram R$ 612 na semana, R$ 90 a menos que na anterior", r.frases[0])
        assertEquals("2 dias sem gasto 🎉", r.frases[1])
        assertEquals("Dá R$ 48 por dia até o dia 31", r.frases[2])
        assertEquals("Que tal guardar R$ 10 na reserva esta semana?", r.sugestao)
    }

    @Test
    fun sempre3FrasesE1Sugestao() {
        val casos = listOf(
            entrada(), entrada(gastos = 0, anterior = 0, porDia = 0), entrada(gastos = 90000, anterior = 10000),
            entrada(gastos = 5000, anterior = 5000), entrada(env = "Mercado" to 92), entrada(gatilho = "Sextas à noite"),
            entrada(conta = "Luz" to 18000), entrada(pago = 30000, guardado = 1000),
        )
        casos.forEach { e ->
            val r = ResumoSemanal.montar(e)
            assertEquals(3, r.frases.size)
            assertTrue(r.sugestao.isNotBlank())
            (r.frases + r.sugestao + r.titulo).forEach { assertTrue(it, Tom.ok(it)) }
        }
    }

    @Test
    fun semanaSemDados() {
        val r = ResumoSemanal.montar(entrada(gastos = 0, anterior = 0, porDia = 0))
        assertEquals("Semana tranquila: nenhum gasto anotado", r.frases[0])
        assertEquals(3, r.frases.size)
    }

    @Test
    fun vitoriaExisteMesmoNaPiorSemana() {
        val r = ResumoSemanal.montar(entrada(gastos = 500000, anterior = 10000, porDia = 0))
        assertEquals("Você apareceu por aqui, e isso já conta 🌱", r.frases[1])
        assertTrue(r.frases[0].contains("a mais"))
        assertTrue(Tom.ok(r.frases.joinToString(" ")))
    }

    @Test
    fun prioridadeDaSugestao() {
        assertTrue(ResumoSemanal.montar(entrada(env = "Mercado" to 92, gatilho = "x")).sugestao.contains("Mercado"))
        assertTrue(ResumoSemanal.montar(entrada(env = "Mercado" to 50, gatilho = "Sextas à noite")).sugestao.contains("sextas à noite"))
        assertTrue(ResumoSemanal.montar(entrada(conta = "Luz" to 18000)).sugestao.contains("Luz (R$ 180)"))
    }

    @Test
    fun vitoriaPrefereDivida() {
        assertEquals("Vocês pagaram R$ 300 de dívidas 💪", ResumoSemanal.montar(entrada(pago = 30000, guardado = 5000)).frases[1])
        assertEquals("R$ 50 foram para as metas 🐷", ResumoSemanal.montar(entrada(guardado = 5000, semGasto = 3)).frases[1])
        assertEquals("Sequência de 4 dias de check-in 🔥", ResumoSemanal.montar(entrada(seq = 4)).frases[1])
    }
}
