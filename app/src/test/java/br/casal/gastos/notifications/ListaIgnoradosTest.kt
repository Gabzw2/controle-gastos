package br.casal.gastos.notifications

import org.junit.Assert.assertEquals
import org.junit.Test

class ListaIgnoradosTest {
    private fun aviso(t: Long, motivo: MotivoIgnorado = MotivoIgnorado.NAO_RECONHECIDO) = Ignorado(t, "Banco do Brasil", motivo)

    @Test fun vaiEVolta() {
        val lista = listOf(aviso(2), aviso(1, MotivoIgnorado.ERRO))
        assertEquals(lista, ListaIgnorados.ler(ListaIgnorados.escrever(lista)))
        assertEquals(emptyList<Ignorado>(), ListaIgnorados.ler(""))
    }

    @Test fun guardaSoOsUltimos50() {
        var lista = emptyList<Ignorado>()
        for (i in 1L..60L) lista = ListaIgnorados.somar(lista, aviso(i))
        assertEquals(50, lista.size)
        assertEquals(60L, lista.first().quandoMillis)
    }

    @Test fun mesmoAvisoNaoRepete() {
        val lista = ListaIgnorados.somar(listOf(aviso(1)), aviso(1, MotivoIgnorado.REPETIDO))
        assertEquals(listOf(aviso(1)), lista)
    }
}
