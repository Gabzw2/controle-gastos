package br.casal.gastos.cenario

import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotSame
import org.junit.Assert.assertSame
import org.junit.Test

class GradienteUnitarioTest {
    @Test fun mesmaCorReaproveitaOBrush() {
        val g = GradienteUnitario(0.55f, 0.5f)
        val a = g.brush(Color(0xFFFF8A30))
        assertSame(a, g.brush(Color(0xFFFF8A30)))
        // o alfa da cor é ignorado (vai no drawCircle): mesma cor com alfa diferente = mesmo brush
        assertSame(a, g.brush(Color(0xFFFF8A30).copy(alpha = 0.3f)))
        assertNotSame(a, g.brush(Color(0xFF6FE8FF)))
    }

    @Test fun maisCoresQueOCacheNaoQuebra() {
        val g = GradienteUnitario(0.35f, 0.42f, fimPreto = true)
        for (i in 0 until 500) {
            val c = Color(i / 500f, (i * 7 % 500) / 500f, (i * 13 % 500) / 500f, 1f)
            g.brush(c)
            g.brush(c)
        }
    }

    @Test fun cacheDeBrushReaproveitaSoComAMesmaChave() {
        val cache = CacheBrush()
        var criados = 0
        fun pegar(a: Long, b: Long) = cache.obter(a, b) { criados++; Brush.linearGradient(listOf(Color.White, Color.Black)) }
        val um = pegar(1L, 2L)
        assertSame(um, pegar(1L, 2L))
        assertNotSame(um, pegar(1L, 3L))
        assertEquals(2, criados)
        for (i in 0 until 10_000) pegar(i.toLong(), 7L) // mais chaves que o cache: só volta a criar
        assertSame(pegar(5L, 5L), pegar(5L, 5L))
    }
}
