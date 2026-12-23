package br.casal.gastos.core

import br.casal.gastos.core.PossivelRepetido.Item
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.ZoneId

class PossivelRepetidoTest {
    private val zona = ZoneId.of("America/Sao_Paulo")
    private val t = 1_766_502_000_000L // 23/12 12:00
    private val min = 60_000L

    private fun item(
        id: String, at: Long = t, desc: String = "Padaria Sol", banco: String? = "Nubank", cents: Long = 800,
        notif: Boolean = true, pessoa: String = "Ana",
        chave: String? = if (notif) NotificationDedup.key(banco ?: "Nubank", cents, TransactionType.EXPENSE, at, desc) else null,
    ) = Item(id, cents, TransactionType.EXPENSE, banco, desc, null, chave, at, notif, pessoa)

    private fun revisao(p: List<Item>, c: List<Item>, resolvidos: Set<String> = emptySet(), usados: Set<String> = emptySet()) =
        PossivelRepetido.daRevisao(p, c, resolvidos, usados, zona).mapValues { it.value.id }

    private fun pares(c: List<Item>) =
        PossivelRepetido.entrouDuasVezes(c, t - 7 * 24 * 60 * min, emptySet(), emptySet(), zona).map { it.first.id to it.second.id }

    @Test fun mesmoGastoDosDoisCelulares() =
        assertEquals(mapOf("p" to "c"), revisao(listOf(item("p", t + 2_000)), listOf(item("c", pessoa = "Beto"))))

    @Test fun notificacoesAte10Minutos() {
        assertEquals(1, revisao(listOf(item("p", t + 10 * min)), listOf(item("c"))).size)
        assertTrue(revisao(listOf(item("p", t + 11 * min)), listOf(item("c"))).isEmpty())
    }

    @Test fun printOuDigitadoValeODia() {
        assertEquals(1, revisao(listOf(item("p", t + 300 * min)), listOf(item("c", notif = false, banco = null))).size)
        assertTrue(revisao(listOf(item("p", t + 24 * 60 * min)), listOf(item("c", notif = false))).isEmpty())
    }

    @Test fun bancoValorOuLojaDiferentesNaoAcusam() {
        val p = listOf(item("p"))
        assertTrue(revisao(p, listOf(item("c", banco = "Itaú"))).isEmpty())
        assertTrue(revisao(p, listOf(item("c", cents = 801))).isEmpty())
        assertTrue(revisao(p, listOf(item("c", desc = "Mercado Lua"))).isEmpty())
    }

    @Test fun nomeContidoNoOutroEChavesDosOutrosFormatos() {
        assertEquals(1, revisao(listOf(item("p")), listOf(item("c", desc = "Padaria Sol Centro"))).size)
        val antiga = item("c", desc = "Lanche", chave = "Nubank|EXPENSE|800|padaria sol|9813900")
        assertEquals(1, revisao(listOf(item("p")), listOf(antiga)).size)
        val print = item("d", desc = "Lanche", notif = false, chave = "print|EXPENSE|800|20445|padaria sol|0")
        assertEquals(1, revisao(listOf(item("p")), listOf(print)).size)
    }

    @Test fun doisCafesAquiEUmLaSoUmAcusado() {
        val r = revisao(listOf(item("p1", t + 1_000), item("p2", t + 100_000)), listOf(item("c")))
        assertEquals(mapOf("p1" to "c"), r)
    }

    @Test fun entrePendentesSoOMaisNovoEAcusado() =
        assertEquals(mapOf("b" to "a"), revisao(listOf(item("b", t + min), item("a")), emptyList()))

    @Test fun resolvidoOuUsadoNaoVolta() {
        val p = item("p", t + 2_000)
        val c = item("c")
        assertTrue(revisao(listOf(p), listOf(c), resolvidos = setOf(PossivelRepetido.chaveDoPar(p, c))).isEmpty())
        assertTrue(revisao(listOf(p), listOf(c), usados = setOf(PossivelRepetido.estavel(c))).isEmpty())
    }

    @Test fun entrouDuasVezesSaiSempreOMesmo() {
        val a = item("z", pessoa = "Ana")
        val b = item("a", t + 2_000, pessoa = "Beto")
        // a ordem da lista não muda quem sai, e o id local diferente também não
        assertEquals(listOf("z" to "a"), pares(listOf(a, b)))
        assertEquals(listOf("z" to "a"), pares(listOf(b, a)))
        assertEquals(listOf("2" to "1"), pares(listOf(a.copy(id = "2"), b.copy(id = "1"))))
    }

    @Test fun entrouDuasVezesSoEntrePessoasEComNotificacao() {
        assertTrue(pares(listOf(item("a"), item("b", t + 1_000))).isEmpty())
        assertTrue(pares(listOf(item("a", notif = false), item("b", notif = false, pessoa = "Beto"))).isEmpty())
        val velho = t - 8 * 24 * 60 * min
        assertTrue(pares(listOf(item("a", velho), item("b", velho + 1_000, pessoa = "Beto"))).isEmpty())
    }

    @Test fun entrouDuasVezesUmParaUm() {
        val lista = listOf(item("a1"), item("a2", t + 2 * min), item("b", t + 1_000, pessoa = "Beto"))
        assertEquals(1, pares(lista).size)
    }
}
