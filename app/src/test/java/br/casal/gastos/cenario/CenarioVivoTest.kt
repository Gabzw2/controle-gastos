package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.graphics.toPixelMap
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import kotlin.math.abs
import kotlin.math.sqrt

/** Cenários vivos + ligação de luz com o dragão (LuzCena, sombra projetada). */
class CenarioVivoTest {
    private fun canRaster(): Boolean = try { ImageBitmap(4, 4); true } catch (t: Throwable) { false }
    private fun lum(c: Color) = 0.3f * c.red + 0.59f * c.green + 0.11f * c.blue

    @Test
    fun luzCenaTemValoresValidosEmTodosOsAmbientesEPeriodos() {
        for (a in Ambiente.entries) for (p in PeriodoDia.entries) for (k in 0 until 50) {
            val l = luzCena(a, p, k * 0.5f)
            for (c in listOf(l.tintaMultiplicativa, l.corRim, l.corSombra, l.corRebote)) {
                assertTrue("$a/$p cor $c", c.red in 0f..1f && c.green in 0f..1f && c.blue in 0f..1f && c.alpha in 0f..1f)
            }
            assertEquals(1f, l.tintaMultiplicativa.alpha, 0f)
            assertEquals("direção unitária", 1f, sqrt(l.direcaoLuz.x * l.direcaoLuz.x + l.direcaoLuz.y * l.direcaoLuz.y), 1e-3f)
            assertTrue(l.direcaoLuz.y > 0f) // a sombra sempre cai para o observador (luz de trás/lado)
            assertTrue(l.intensidadeSombra in 0f..0.9f && l.alongamento in 0.5f..3f && l.lado in -1f..1f)
        }
    }

    @Test
    fun noiteEscureceODragaoEReduzASombraSolar() {
        for (a in Ambiente.entries) {
            val dia = luzCena(a, PeriodoDia.TARDE, 3f)
            val noite = luzCena(a, PeriodoDia.NOITE, 3f)
            assertTrue("$a: noite não escurece", lum(noite.tintaMultiplicativa) < lum(dia.tintaMultiplicativa) - 0.15f)
            assertTrue("$a: noite esfria", noite.tintaMultiplicativa.blue > noite.tintaMultiplicativa.red)
        }
        val sol = luzCena(Ambiente.LAZER, PeriodoDia.TARDE, 3f)
        val lua = luzCena(Ambiente.LAZER, PeriodoDia.NOITE, 3f)
        assertTrue(lua.intensidadeSombra < sol.intensidadeSombra * 0.75f)
        assertTrue(lua.alongamento < sol.alongamento)
        // o tinte do ambiente NÃO pode matar o ciano do dragão (azul não cai abaixo de 0.7 de dia)
        for (a in Ambiente.entries) assertTrue("$a", luzCena(a, PeriodoDia.TARDE, 0f).tintaMultiplicativa.blue > 0.7f)
    }

    @Test
    fun fogoTremeAJanelaNao() {
        fun variacao(a: Ambiente): Float {
            var mn = 1f; var mx = 0f
            for (k in 0 until 240) { val r = luzCena(a, PeriodoDia.TARDE, k * 0.1f).corRim.alpha; mn = minOf(mn, r); mx = maxOf(mx, r) }
            return mx - mn
        }
        assertTrue(variacao(Ambiente.COMER) > 0.12f)
        assertTrue(variacao(Ambiente.CASA) > 0.08f)
        assertTrue(variacao(Ambiente.COMER) > variacao(Ambiente.LAZER))
    }

    @Test
    fun luzCenaFechaNoCiclo() {
        for (a in Ambiente.entries) {
            val x = luzCena(a, PeriodoDia.TARDE, 5.3f, CENARIO_CICLO_S)
            val y = luzCena(a, PeriodoDia.TARDE, 5.3f + CENARIO_CICLO_S, CENARIO_CICLO_S)
            assertEquals(x.corRim.alpha, y.corRim.alpha, 1e-3f)
            assertEquals(x.direcaoLuz.x, y.direcaoLuz.x, 1e-3f)
        }
    }

    @Test
    fun movimentoReduzidoCongelaALuz() {
        val a = luzCena(Ambiente.COMER, PeriodoDia.TARDE, 1f, reduzido = true)
        val b = luzCena(Ambiente.COMER, PeriodoDia.TARDE, 9f, reduzido = true)
        assertEquals(a, b)
    }

    @Test
    fun sombraCaiNaDirecaoDaLuz() {
        assumeTrue(canRaster())
        val px = 400
        val feet = Offset(200f, 250f)
        fun base(dir: Offset) = LuzCena(Color.White, Color.White, dir, 0f, 0.6f, 1.6f, Color.Black, Color.Transparent)
        fun media(luz: LuzCena, x0: Int, x1: Int, y0: Int, y1: Int): Float {
            val bm = ImageBitmap(px, px)
            CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bm), Size(px.toFloat(), px.toFloat())) {
                drawSombraProjetada(feet, 160f, luz)
            }
            val pm = bm.toPixelMap()
            var s = 0f; var n = 0
            for (y in y0 until y1 step 2) for (x in x0 until x1 step 2) { s += pm[x, y].alpha; n++ }
            return s / n
        }
        val dir = Offset(1f, 0f)
        val dir2 = Offset(-1f, 0f)
        // luz da esquerda (direção +x): sombra à direita dos pés; luz da direita: à esquerda
        assertTrue(media(base(dir), 230, 330, 235, 265) > media(base(dir), 70, 170, 235, 265) * 2f)
        assertTrue(media(base(dir2), 70, 170, 235, 265) > media(base(dir2), 230, 330, 235, 265) * 2f)
        // contato: forte junto aos pés, nada longe, nada acima da linha dos pés mais de 0.4 de largura (perspectiva achatada)
        assertTrue(media(base(dir), 180, 220, 240, 262) > 0.3f)
        assertTrue(media(base(dir), 0, 400, 0, 150) < 0.001f)
        // sem intensidade não desenha
        assertEquals(0f, media(base(dir).copy(intensidadeSombra = 0f), 0, 400, 0, 400), 0f)
    }

    @Test
    fun cenarioVivoDesenhaOsQuatroAmbientesEmTodosOsPeriodos() {
        assumeTrue(canRaster())
        val px = 320
        for (a in Ambiente.entries) for (p in PeriodoDia.entries) for (frente in listOf(false, true)) {
            val bm = ImageBitmap(px, px)
            CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bm), Size(px.toFloat(), px.toFloat())) {
                drawMundo(CenarioCatalogo.def(a), null, p, 4.2f, CENARIO_CICLO_S, CameraCena(300f, 128f), frente = frente)
            }
            val pm = bm.toPixelMap()
            var pintados = 0
            for (y in 0 until px step 4) for (x in 0 until px step 4) if (pm[x, y].alpha > 0.02f) pintados++
            assertTrue("$a/$p frente=$frente: $pintados", pintados > (if (frente) 5 else 1000))
        }
    }

    @Test
    fun elementosVivosSeMovemEFechamNoCiclo() {
        assumeTrue(canRaster())
        val px = 320
        fun quadro(a: Ambiente, t: Float): FloatArray {
            val bm = ImageBitmap(px, px)
            CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bm), Size(px.toFloat(), px.toFloat())) {
                drawMundo(CenarioCatalogo.def(a), null, PeriodoDia.TARDE, t, CENARIO_CICLO_S, CameraCena(300f, 128f), frente = false)
            }
            val pm = bm.toPixelMap()
            return FloatArray(80 * 80) { i -> val c = pm[(i % 80) * 4, (i / 80) * 4]; c.red + c.green + c.blue }
        }
        for (a in Ambiente.entries) {
            val x0 = quadro(a, 3f); val x1 = quadro(a, 3.4f)
            var d = 0f
            for (i in x0.indices) d += abs(x0[i] - x1[i])
            assertTrue("$a parado: $d", d > 5f)
        }
        // trabalho: só osciladores/ciclos inteiros -> volta ao mesmo quadro depois de 1 ciclo (as nuvens/pássaros do lazer andam em linha reta)
        val a = quadro(Ambiente.TRABALHO, 3f); val b = quadro(Ambiente.TRABALHO, 3f + CENARIO_CICLO_S)
        var d = 0f
        for (i in a.indices) d += abs(a[i] - b[i])
        assertTrue("trabalho não fecha o ciclo: $d", d / a.size < 0.01f)
    }
}
