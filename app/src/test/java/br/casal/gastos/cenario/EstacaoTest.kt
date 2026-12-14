package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.graphics.toPixelMap
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.PeriodoDia
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test

class EstacaoTest {
    private fun canRaster(): Boolean = try { ImageBitmap(4, 4); true } catch (t: Throwable) { false }

    @Test fun orcamentoDeParticulasNaoPassaDe120() {
        for (e in Estacao.entries) for (a in Ambiente.entries) {
            val n = EstacaoParticulas.contagem(e, a)
            assertTrue("$e/$a = $n", n <= EstacaoParticulas.ORCAMENTO_MAX)
        }
        assertEquals(0, EstacaoParticulas.contagem(Estacao.PADRAO, Ambiente.LAZER))
    }

    @Test fun posicaoEDeterministicaEFechaOLoop() {
        val a = FloatArray(6); val b = FloatArray(6); val c = FloatArray(6)
        for (e in Estacao.entries) for (cam in EstacaoParticulas.camadas(e)) for (i in 0 until cam.n) {
            EstacaoParticulas.posicao(a, cam, i, 120f, 40f, 0.3f, ESTACAO_CICLO_S)
            EstacaoParticulas.posicao(b, cam, i, 120f, 40f, 0.3f, ESTACAO_CICLO_S)
            assertTrue(a.contentEquals(b))
            // fase 0 e fase 1 são o mesmo quadro (módulo a volta da janela)
            EstacaoParticulas.posicao(a, cam, i, 50f, 0f, 0f, ESTACAO_CICLO_S)
            EstacaoParticulas.posicao(c, cam, i, 50f, 0f, 1f, ESTACAO_CICLO_S)
            for (k in 0..1) {
                val d = Math.abs(a[k] - c[k])
                assertTrue("$e $i k=$k d=$d", d < 0.05f || Math.abs(d - EstacaoParticulas.JANELA) < 0.05f)
            }
        }
    }

    @Test fun posicaoFicaNaJanelaComMargem() {
        val o = FloatArray(6)
        for (e in Estacao.entries) for (cam in EstacaoParticulas.camadas(e)) for (i in 0 until cam.n) for (f in 0..10) {
            EstacaoParticulas.posicao(o, cam, i, f * 70f, f * 12f, f / 10f, ESTACAO_CICLO_S)
            val m = EstacaoParticulas.MARGEM + cam.balanco + 1f
            assertTrue(o[0] > -m && o[0] < 320f + m && o[1] > -m && o[1] < 320f + m)
        }
    }

    @Test fun ajusteLuzMantemValoresValidosEPadraoNaoMuda() {
        val luz = luzCena(Ambiente.LAZER, PeriodoDia.TARDE, 1f)
        assertEquals(luz, Estacao.PADRAO.ajusteLuz(luz))
        for (e in Estacao.entries) {
            val l = e.ajusteLuz(luz)
            for (c in listOf(l.tintaMultiplicativa, l.corRim, l.corRebote)) {
                assertTrue(c.red in 0f..1f && c.green in 0f..1f && c.blue in 0f..1f && c.alpha in 0f..1f)
            }
            assertEquals(1f, l.tintaMultiplicativa.alpha, 0f)
        }
        val t0 = luz.tintaMultiplicativa; val t1 = Estacao.INVERNO.ajusteLuz(luz).tintaMultiplicativa
        assertTrue(t1.blue / t1.red > t0.blue / t0.red) // inverno esfria
        val o0 = luz.tintaMultiplicativa; val o1 = Estacao.OUTONO.ajusteLuz(luz).tintaMultiplicativa
        assertTrue(o1.blue / o1.red < o0.blue / o0.red) // outono esquenta
    }

    private fun desenhar(e: Estacao, a: Ambiente, t: Float, dragao: Offset?, w: Int = 96): ImageBitmap {
        val bmp = ImageBitmap(w, w)
        val cam = CameraCena(); repeat(30) { cam.atualizar(0.1f, 420f, 330f, false) }
        CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bmp), Size(w.toFloat(), w.toFloat())) {
            drawEstacaoFundo(e, a, cam, t, false)
            drawEstacaoMeio(e, a, cam, t, false)
            drawEstacaoFrente(e, a, cam, t, false, dragao = dragao, respiracao = true)
        }
        return bmp
    }

    @Test fun desenhoRodaEmTudoEPadraoNaoPintaNada() {
        assumeTrue(canRaster())
        for (a in Ambiente.entries) {
            val v = desenhar(Estacao.PADRAO, a, 3f, null).toPixelMap()
            for (y in 0 until 96 step 8) for (x in 0 until 96 step 8) assertEquals(0f, v[x, y].alpha, 0f)
        }
        for (e in Estacao.entries) if (e != Estacao.PADRAO) for (a in Ambiente.entries) {
            val p = desenhar(e, a, 5f, Offset(500f, 392f)).toPixelMap()
            var pintados = 0
            for (y in 0 until 96) for (x in 0 until 96) if (p[x, y].alpha > 0f) pintados++
            assertTrue("$e/$a pintou algo", pintados > 0)
        }
    }

    @Test fun desenhoEDeterministicoEReduzidoCongela() {
        assumeTrue(canRaster())
        val a = desenhar(Estacao.INVERNO, Ambiente.CASA, 7.5f, null).toPixelMap()
        val b = desenhar(Estacao.INVERNO, Ambiente.CASA, 7.5f, null).toPixelMap()
        for (y in 0 until 96 step 3) for (x in 0 until 96 step 3) assertEquals(a[x, y], b[x, y])
    }
}
