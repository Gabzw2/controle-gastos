package br.casal.gastos.cenario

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
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test

/** Integração mundo + estações: drawMundo com cada estação, o dragão em 3 posições, e o fade de troca. */
class EstacaoIntegracaoTest {
    private fun canRaster(): Boolean = try { ImageBitmap(4, 4); true } catch (t: Throwable) { false }

    private fun camera(x: Float, y: Float) = CameraCena().also { c -> repeat(60) { c.atualizar(0.1f, x, y, false) } }

    @Test fun drawMundoComCadaEstacaoEDragaoEmTresPosicoesNaoLancaERespeitaOrcamento() {
        assumeTrue(canRaster())
        // chão à esquerda, no ar no meio, chão na ponta direita
        val posicoes = listOf(Triple(100f, 0f, true), Triple(520f, 180f, false), Triple(925f, 0f, false))
        for (amb in Ambiente.entries) {
            val def = CenarioCatalogo.def(amb)
            for (e in Estacao.entries) {
                assertTrue("$e/$amb", EstacaoParticulas.contagem(e, amb) <= EstacaoParticulas.ORCAMENTO_MAX)
                for ((x, alt, dir) in posicoes) {
                    val cena = EstacaoCena(EstacaoFade(e))
                    cena.dragaoX = x; cena.dragaoY = Mundo.Y_CHAO - alt; cena.olhaDireita = dir
                    val cam = camera(x, Mundo.Y_CHAO - alt - 70f)
                    val bmp = ImageBitmap(160, 160)
                    CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bmp), Size(160f, 160f)) {
                        drawMundo(def, null, PeriodoDia.NOITE, 7f, CENARIO_CICLO_S, cam, frente = false, estacoes = cena)
                        drawMundo(def, null, PeriodoDia.NOITE, 7f, CENARIO_CICLO_S, cam, frente = true, estacoes = cena)
                    }
                    // a luz do dragão também aceita a estação sem estourar valores
                    val luz = e.ajusteLuz(luzCena(amb, PeriodoDia.NOITE, 7f, CENARIO_CICLO_S, false, PosicaoNoMundo(x, alt, cam.x)))
                    assertTrue(luz.intensidadeSombra in 0f..1f)
                }
            }
        }
    }

    @Test fun estacaoPadraoNaoMudaAImagemDoMundo() {
        assumeTrue(canRaster())
        val def = CenarioCatalogo.def(Ambiente.CASA)
        val cam = camera(300f, 330f)
        fun img(c: EstacaoCena?): ImageBitmap {
            val bmp = ImageBitmap(64, 64)
            CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bmp), Size(64f, 64f)) {
                drawMundo(def, null, PeriodoDia.TARDE, 3f, CENARIO_CICLO_S, cam, frente = false, estacoes = c)
                drawMundo(def, null, PeriodoDia.TARDE, 3f, CENARIO_CICLO_S, cam, frente = true, estacoes = c)
            }
            return bmp
        }
        val a = img(null).toPixelMap(); val b = img(EstacaoCena(EstacaoFade(Estacao.PADRAO))).toPixelMap()
        for (y in 0 until 64 step 2) for (x in 0 until 64 step 2) assertEquals(a[x, y], b[x, y])
    }

    @Test fun fadeDeTrocaVaiDe0a1EmMeioSegundoEPoucoMais() {
        val f = EstacaoFade(Estacao.OUTONO)
        assertFalse(f.emTransicao); assertEquals(1f, f.intensidadeAtual, 0f)
        f.alvo(Estacao.INVERNO)
        assertTrue(f.emTransicao); assertEquals(Estacao.OUTONO, f.anterior)
        assertEquals(0f, f.intensidadeAtual, 0f); assertEquals(1f, f.intensidadeAnterior, 0f)
        var t = 0f
        var ant = -1f
        while (f.emTransicao && t < 2f) {
            f.atualizar(1f / 60f); t += 1f / 60f
            assertTrue(f.intensidadeAtual >= ant); ant = f.intensidadeAtual
            assertEquals(1f, f.intensidadeAtual + f.intensidadeAnterior, 1f) // nunca soma além de 1 + folga do suavizado
        }
        assertTrue("terminou em ${t}s", t in 0.55f..0.7f)
        assertNull(f.anterior); assertEquals(1f, f.intensidadeAtual, 0f); assertEquals(Estacao.INVERNO, f.atual)
    }

    @Test fun fadeImediatoEMesmoAlvoNaoFazemTransicao() {
        val f = EstacaoFade(Estacao.PADRAO)
        f.alvo(Estacao.PADRAO); assertFalse(f.emTransicao)
        f.alvo(Estacao.VERAO, imediato = true); assertFalse(f.emTransicao); assertEquals(Estacao.VERAO, f.atual)
        f.alvo(Estacao.FESTAS); f.alvo(Estacao.PRIMAVERA) // troca no meio do fade: a última vence, sem acumular
        assertEquals(Estacao.PRIMAVERA, f.atual); assertEquals(Estacao.FESTAS, f.anterior)
    }
}
