package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test

/** Cache em bitmap das camadas da aura: pixel mínimo no compacto, e custo por quadro. (Precisa de ImageBitmap: JVM desktop.) */
class AuraRasterTest {
    private fun canRaster(): Boolean = try { ImageBitmap(4, 4); true } catch (t: Throwable) { false }

    @Test
    fun compactAuraNeverUsesPixelsSmallerThan2px() {
        assertEquals(2f, auraPixel(true, 1f, 118f), 0f)
        assertEquals(1f, auraPixel(false, 1f, 118f), 0f)
        assertEquals(3f, auraPixel(true, 3f, 300f), 0f)
    }

    @Test
    fun steadyFramesDoNotRedrawAndCostFarLessThanDirectDrawing() {
        assumeTrue(canRaster())
        val w = 330f; val h = 330f; val body = 170f; val pp = 2f
        val feet = Offset(w / 2f, h * 0.86f)
        val target = ImageBitmap(w.toInt(), h.toInt())
        val cv = Canvas(target)
        val ds = CanvasDrawScope()
        for (tipo in AuraTipo.entries.filter { it != AuraTipo.NENHUMA }) {
            val fx = AuraFx(MascotAura(tipo, AuraCor.entries[0]), compact = true, reducedMotion = false)
            fx.update(1f / 20f, 0f)
            fx.pen.drawCalls = 0
            ds.draw(Density(1f), LayoutDirection.Ltr, cv, Size(w, h)) {
                drawAuraGround(fx, feet, body, pp); drawAuraBack(fx, feet, body, pp); drawAuraFront(fx, feet, body, pp)
            }
            val direct = fx.pen.drawCalls
            assertTrue("$tipo direto desenha muito: $direct", direct > 30)

            val raster = AuraRaster()
            assertTrue(raster.prepare(fx, feet, body, pp, w, h))
            // quadros seguintes sem passo da aura: nada é redesenhado, só 3 drawImage
            fx.pen.drawCalls = 0
            repeat(2) { // 2 quadros de tela por passo de 1/20 s (a 60 Hz seriam 3)
                assertFalse(raster.prepare(fx, feet, body, pp, w, h))
                ds.draw(Density(1f), LayoutDirection.Ltr, cv, Size(w, h)) {
                    raster.drawGround(this, fx, feet); raster.drawBack(this, fx, feet); raster.drawFront(this, fx, feet)
                }
            }
            assertEquals(0, fx.pen.drawCalls)
            assertEquals(1, raster.renders)
            // novo passo: redesenha uma vez
            fx.update(1f / 20f, 0f)
            assertTrue(raster.prepare(fx, feet, body, pp, w, h))
            assertEquals(2, raster.renders)
        }
    }

    @Test
    fun liftOnlyMovesBackAndFrontWithoutRedrawing() {
        assumeTrue(canRaster())
        val w = 330f; val h = 330f
        val feet = Offset(165f, 280f)
        val fx = AuraFx(MascotAura(AuraTipo.LUZ, AuraCor.DOURADO), compact = true, reducedMotion = false)
        val raster = AuraRaster()
        assertTrue(raster.prepare(fx, feet, 170f, 2f, w, h))
        fx.setLift(0.5f) // abaixo de 1 quadradinho: o chão também não muda
        assertFalse(raster.prepare(fx, feet, 170f, 2f, w, h))
        fx.setLift(30f) // o chão encolhe com a elevação: refaz só o chão
        assertTrue(raster.prepare(fx, feet, 170f, 2f, w, h))
    }

    @Test
    fun walkingOnlyMovesTheCachedLayersUntilTheNextAuraStep() {
        assumeTrue(canRaster())
        val w = 541f; val h = 541f; val body = 400f // corpo grande: bitmap reduzido, onde a paridade do pé importa
        val fx = AuraFx(MascotAura(AuraTipo.LUZ, AuraCor.DOURADO), compact = false, reducedMotion = false)
        val raster = AuraRaster()
        assertTrue(raster.prepare(fx, Offset(270f, 460f), body, 2f, w, h))
        for (passo in 1..3) assertFalse(raster.prepare(fx, Offset(270f + passo * 1.7f, 460f - passo), body, 2f, w, h))
        assertEquals(1, raster.renders)
        fx.update(1f / 20f, 0f)
        assertTrue(raster.prepare(fx, Offset(276f, 457f), body, 2f, w, h))
        // salto (troca de lugar) não é passo: redesenha na hora
        assertTrue(raster.prepare(fx, Offset(400f, 457f), body, 2f, w, h))
    }

    @Test
    fun reducedMotionRedrawsWhenTheFeetMove() {
        assumeTrue(canRaster())
        val fx = AuraFx(MascotAura(AuraTipo.LUZ, AuraCor.DOURADO), compact = true, reducedMotion = true)
        val raster = AuraRaster()
        assertTrue(raster.prepare(fx, Offset(165f, 280f), 170f, 2f, 330f, 330f))
        assertTrue(raster.prepare(fx, Offset(166f, 280f), 170f, 2f, 330f, 330f))
    }
}
