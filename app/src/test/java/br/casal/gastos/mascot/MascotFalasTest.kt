package br.casal.gastos.mascot

import java.time.LocalDate
import java.time.LocalTime
import java.time.ZoneId
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class MascotFalasTest {
    private val zona = ZoneId.of("America/Sao_Paulo")
    private val hoje = LocalDate.of(2026, 12, 15)
    private fun ms(d: LocalDate) = d.atTime(LocalTime.NOON).atZone(zona).toInstant().toEpochMilli()
    private val agora = ms(hoje)

    private fun tx(id: String, cents: Long, desc: String, cat: String = "Alimentação", receita: Boolean = false, dias: Long = 0) =
        FalaTx(id, cents, receita, desc, cat, ms(hoje.minusDays(dias)))

    private fun entrada(
        recentes: List<FalaTx> = emptyList(),
        pendentes: List<FalaTx> = emptyList(),
        ganhos: Long = 0, gastos: Long = 0, cat: String? = null, catC: Long = 0, perso: String? = null,
    ) = FalasEntrada(MascotMonth(ganhos, gastos, cat, catC, pendentes.size), recentes, pendentes, agora, zona, perso)

    @Test fun valorFormataPtBr() {
        assertEquals("R$ 42,90", MascotFalas.valor(4290))
        assertEquals("R$ 3.200", MascotFalas.valor(320000))
        assertEquals("R$ 850", MascotFalas.valor(85000))
        assertEquals("R$ 1.234.567,05", MascotFalas.valor(123456705))
        assertEquals("R$ 0,05", MascotFalas.valor(5))
        assertEquals("R$ 0", MascotFalas.valor(0))
        assertEquals("-R$ 120", MascotFalas.valor(-12000))
        assertEquals("-R$ 1,50", MascotFalas.valor(-150))
    }

    @Test fun quandoRelativo() {
        assertEquals("hoje", MascotFalas.quando(ms(hoje), agora, zona))
        assertEquals("ontem", MascotFalas.quando(ms(hoje.minusDays(1)), agora, zona))
        assertEquals("há 3 dias", MascotFalas.quando(ms(hoje.minusDays(3)), agora, zona))
        assertEquals("dia 2", MascotFalas.quando(ms(hoje.minusDays(13)), agora, zona))
    }

    @Test fun nomeCurtoCortaLongos() {
        assertEquals("iFood", MascotFalas.nomeCurto("  iFood "))
        val n = MascotFalas.nomeCurto("PAG*JOAOSILVA COMERCIO DE ALIMENTOS LTDA")
        assertTrue(n.length <= 24 && n.endsWith("…"))
    }

    @Test fun gastoDeHojeCitaValorNomeEPeriodo() {
        val f = MascotFalas.gerar(entrada(listOf(tx("a", 4290, "iFood")), gastos = 4290, cat = "Alimentação", catC = 4290))
        val g = f.first { it.tipo == FalaTipo.GASTO }
        assertTrue(g.texto, g.texto.contains("R$ 42,90") && g.texto.contains("iFood") && g.texto.contains("hoje"))
        assertEquals("a", g.txId)
    }

    @Test fun ganhoEntraComValorRedondo() {
        val f = MascotFalas.gerar(entrada(listOf(tx("s", 320000, "Salário", "Salário", receita = true)), ganhos = 320000))
        assertTrue(f.any { it.tipo == FalaTipo.GANHO && it.texto.contains("R$ 3.200") })
    }

    @Test fun saldoPositivoNegativoECategoria() {
        val pos = MascotFalas.gerar(entrada(ganhos = 500000, gastos = 100000, cat = "Mercado", catC = 85000))
        assertTrue(pos.any { it.texto.contains("saldo do mês está positivo") && it.texto.contains("R$ 4.000") })
        assertTrue(pos.any { it.tipo == FalaTipo.CATEGORIA && it.texto.contains("R$ 850 em Mercado") })
        val neg = MascotFalas.gerar(entrada(ganhos = 100000, gastos = 130000))
        assertTrue(neg.any { it.texto.contains("-R$ 300") })
    }

    @Test fun semAlertaSemFila() {
        val f = MascotFalas.gerar(entrada(listOf(tx("a", 1000, "x")), gastos = 1000))
        assertTrue(f.none { it.alerta })
    }

    @Test fun alertaTemPrioridadeEPerguntaSobreOGasto() {
        val pend = listOf(tx("p1", 3500, "PAG*JOAOSILVA"), tx("p2", 1200, "MERCADINHO"))
        val f = MascotFalas.gerar(entrada(listOf(tx("a", 4290, "iFood")), pend, gastos = 4290))
        assertTrue(f.first().alerta)
        assertEquals("p1", f.first().txId)
        assertTrue(f.first().texto.contains("R$ 35") && f.first().texto.contains("PAG*JOAOSILVA"))
        // alertas intercalados com as falas normais: um alerta a cada duas falas enquanto houver fila
        assertTrue(f[2].alerta)
        assertEquals(2, f.count { it.alerta })
    }

    @Test fun filaGrandeVirouResumoDaFila() {
        val pend = (1..6).map { tx("p$it", 1000L * it, "LOJA $it") }
        val f = MascotFalas.gerar(entrada(pendentes = pend))
        assertEquals(4, f.count { it.alerta })
        assertTrue(f.any { it.alerta && it.txId == null && it.texto.contains("6 lançamentos") })
    }

    @Test fun receitaPendentePerguntaDeOndeVeio() {
        val f = MascotFalas.gerar(entrada(pendentes = listOf(tx("p", 50000, "PIX FULANO", receita = true))))
        assertTrue(f.first().alerta && f.first().texto.contains("R$ 500"))
    }

    @Test fun mesVazioTemConvite() {
        val f = MascotFalas.gerar(entrada())
        assertTrue(f.isNotEmpty())
        assertTrue(f.any { it.tipo == FalaTipo.VAZIO })
    }

    @Test fun variedadeSemTextoRepetidoEComSeedsDiferentes() {
        val e = entrada(
            listOf(tx("a", 4290, "iFood"), tx("b", 12000, "Mercado Extra", "Mercado", dias = 1), tx("s", 320000, "Salário", "Salário", true, 3)),
            ganhos = 320000, gastos = 16290, cat = "Mercado", catC = 12000, perso = "pirata",
        )
        val a = MascotFalas.gerar(e, 0)
        assertTrue(a.size >= 8)
        assertEquals(a.size, a.map { it.texto }.toSet().size)
        assertTrue(a.map { it.tipo }.toSet().size >= 5)
        // o mesmo assunto não aparece duas vezes seguidas (dicas e personalidade são tipos "curinga")
        a.zipWithNext().forEach { (x, y) ->
            assertFalse("${x.texto} / ${y.texto}", x.tipo == y.tipo && x.tipo != FalaTipo.DICA && x.tipo != FalaTipo.PERSONALIDADE)
        }
        val b = MascotFalas.gerar(e, 3)
        assertTrue(a.map { it.texto } != b.map { it.texto })
        assertEquals(MascotFalas.gerar(e, 3).map { it.texto }, b.map { it.texto })
    }

    @Test fun personalidadeDaSkinEntra() {
        val e = entrada(ganhos = 100000, gastos = 20000, perso = "pirata")
        val p = MascotFalas.gerar(e).filter { it.tipo == FalaTipo.PERSONALIDADE }
        assertTrue(p.isNotEmpty())
        assertTrue(p.any { it.texto.contains("Yo-ho-ho") || it.texto.contains("marujo") || it.texto.contains("baú") || it.texto.contains("Saque") })
    }

    @Test fun emojiPorCategoria() {
        assertEquals("🍔", MascotFalas.emoji("Alimentação"))
        assertEquals("🛒", MascotFalas.emoji("mercado"))
        assertEquals("", MascotFalas.emoji("Qualquer"))
    }

    @Test fun filaUsaOTotalRealEnaoSoOsQueVieram() {
        // a tela só passa os 10 primeiros da fila, mas o total (pendingCount) é 15
        val pend = (1..10).map { tx("p$it", 1000L * it, "LOJA $it") }
        val e = FalasEntrada(MascotMonth(0, 0, null, 0, 15), emptyList(), pend, agora, zona, null, pendentesTotal = 15)
        val f = MascotFalas.gerar(e)
        assertTrue(f.any { it.alerta && it.txId == null && it.texto.contains("15 lançamentos") })
        assertTrue(f.none { it.texto.contains("10 lançamentos") })
    }

    @Test fun emojiColadoNaPalavraAnteriorENenhumaFalaEmBranco() {
        val e = entrada(listOf(tx("a", 4290, "iFood")), listOf(tx("p", 3500, "LOJA")), ganhos = 100000, gastos = 4290, cat = "Alimentação", catC = 4290)
        val f = MascotFalas.gerar(e)
        assertTrue(f.all { it.texto.isNotBlank() })
        fun espacoAntesDeEmoji(t: String) = t.indices.any { i ->
            t[i] == ' ' && i + 1 < t.length && t.codePointAt(i + 1).let { it >= 0x1F000 || it in 0x2600..0x27BF }
        }
        assertTrue(f.none { espacoAntesDeEmoji(it.texto) })
        assertTrue(f.any { it.texto.contains(MascotFalas.NBSP) })
        assertEquals("Oi\u00A0🤔", MascotFalas.colarEmoji("Oi 🤔"))
        assertEquals("R$ 5 ok", MascotFalas.colarEmoji("R$ 5 ok"))
    }

    @Test fun saldoNegativoAcolhe() {
        val neg = MascotFalas.gerar(entrada(ganhos = 100000, gastos = 130000))
        assertTrue(neg.any { it.texto.startsWith("O mês está em -R$ 300. Respira") })
    }

    /** Nenhuma fala de nenhuma personalidade dá bronca (mesma lista do núcleo). */
    @Test fun tomAcolhedorEmTodasAsPersonalidades() {
        val personas = listOf(null, "fofo", "detetive", "sombrio", "nobre", "pirata", "nerd", "bravo", "furtivo")
        for (p in personas) for (seed in 0..5) for ((g, d) in listOf(0L to 0L, 100000L to 130000L, 500000L to 100000L, 100000L to 100000L)) {
            val pend = if (seed % 2 == 0) emptyList() else List(5) { tx("p$it", 1000, "X") }
            val f = MascotFalas.gerar(entrada(listOf(tx("a", 4290, "iFood")), pend, ganhos = g, gastos = d, cat = "Lazer", catC = 30000, perso = p), seed)
            f.forEach { assertTrue("${p}: ${it.texto}", br.casal.gastos.core.treinador.falas.Tom.ok(it.texto)) }
        }
    }

    @Test fun treinadorDePrioridadeAltaVemPrimeiroNoMaximoDuas() {
        val t = listOf(
            Fala("pode gastar", FalaTipo.PODE_GASTAR, prioridade = 45),
            Fala("pergunta", FalaTipo.PERGUNTA_MOTIVO, prioridade = 100, acoes = listOf(FalaAcao("motivo:IMPULSO", "Impulso")), alvo = "t1"),
            Fala("checkin", FalaTipo.CHECKIN, prioridade = 95),
            Fala("conta", FalaTipo.CONTA_VENCE, prioridade = 85),
        )
        val pend = listOf(tx("p1", 3500, "PAG*JOAOSILVA"))
        val f = MascotFalas.gerar(entrada(listOf(tx("a", 4290, "iFood")), pend, gastos = 4290), 0, t)
        assertEquals("pergunta", f[0].texto)
        assertEquals("checkin", f[1].texto)
        assertTrue(f[2].alerta) // depois do topo, o alerta da fila como hoje
        assertTrue(f.any { it.texto == "conta" })
        assertTrue(f.any { it.texto == "pode gastar" })
        assertEquals("t1", f[0].alvo)
        assertEquals(1, f[0].acoes.size)
    }
}
