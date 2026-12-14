package br.casal.gastos.mascot

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.graphics.toPixelMap
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test

/** Aura "cinematográfica": tipo DRACONICA, padrão dos dragões, arcos procedurais, runas e desenho nas 3 camadas. */
class AuraCinematicTest {
    private fun canRaster(): Boolean = try { ImageBitmap(4, 4); true } catch (t: Throwable) { false }

    @Test
    fun draconicaTemRotuloEIdaEVolta() {
        assertEquals("Dracônica", AuraTipo.DRACONICA.rotulo)
        for (cor in AuraCor.entries) {
            val a = MascotAura(AuraTipo.DRACONICA, cor)
            assertEquals(a, MascotAura.parse(a.serialize()))
        }
        assertEquals("DRACONICA:CIANO", MascotAura.DRACONICA_CIANO.serialize())
    }

    @Test
    fun padraoParaDragaoNegroEDraconicaCiano() {
        assertEquals(MascotAura(AuraTipo.DRACONICA, AuraCor.CIANO), MascotAura.padraoPara("dragao", "negro"))
        assertEquals(MascotAura.DRACONICA_CIANO, MascotAura.padraoPara(" Dragão ", " NEGRO "))
        assertEquals(MascotAura.DEFAULT, MascotAura.padraoPara("dragao", "verde"))
        assertEquals(MascotAura.DEFAULT, MascotAura.padraoPara("pato", "negro"))
        assertEquals(MascotAura.DEFAULT, MascotAura.padraoPara(null, null))
    }

    @Test
    fun arcosSaoDeterministicosERefazemACadaPasso() {
        val a = FloatArray(AuraArcs.TRUNK_PTS * 2); val ab = FloatArray(AuraArcs.BRANCHES * AuraArcs.BRANCH_PTS * 2)
        val b = FloatArray(a.size); val bb = FloatArray(ab.size)
        AuraArcs.build(AuraTipo.TROVAO, 2, 40, a, ab)
        AuraArcs.build(AuraTipo.TROVAO, 2, 40, b, bb)
        assertTrue(a.contentEquals(b) && ab.contentEquals(bb))
        AuraArcs.build(AuraTipo.TROVAO, 2, 41, b, bb)
        assertTrue(!a.contentEquals(b))
        for (v in a + ab + b + bb) assertTrue(v.isFinite())
        // o passo muda a cada ~0.1-0.2 s
        for (slot in 0 until 6) {
            val p = AuraArcs.period(slot)
            assertTrue("slot $slot período $p", p in 0.1f..0.2f)
            assertNotEquals(AuraArcs.step(slot, 1f), AuraArcs.step(slot, 1f + p * 1.01f))
        }
    }

    @Test
    fun brilhoEEnergiaDosArcosFicamEmFaixa() {
        for (tipo in AuraTipo.entries) for (compact in listOf(false, true)) {
            assertTrue(AuraArcs.slots(tipo, compact) <= AuraArcs.slots(tipo, false))
            var soma = 0f
            for (k in 0 until 400) {
                val t = k * 0.037f
                val e = AuraArcs.energy(tipo, t, compact)
                assertTrue("$tipo e=$e", e in 0f..1.2f)
                soma += e
                for (s in 0 until AuraArcs.slots(tipo, compact)) assertTrue(AuraArcs.alpha(tipo, s, t) in 0f..1f)
            }
            if (tipo == AuraTipo.TROVAO || tipo == AuraTipo.DRACONICA) assertTrue("$tipo sem arcos", soma > 20f)
        }
    }

    @Test
    fun rimDaDraconicaCintilaComOsArcos() {
        val fx = AuraFx(MascotAura.DRACONICA_CIANO, compact = false, reducedMotion = false, seed = 4)
        var min = 1f; var max = 0f
        repeat(240) {
            fx.update(1f / 30f, 0f)
            val a = fx.rimColor.alpha
            min = minOf(min, a); max = maxOf(max, a)
            assertTrue(a in 0.05f..0.9f)
        }
        assertTrue("rim estático: $min..$max", max - min > 0.2f)
    }

    @Test
    fun runasSaoGeometriaValidaParaTodosOsElementos() {
        val rb = AuraRuneBuilder()
        for (tipo in AuraTipo.entries.filter { it != AuraTipo.NENHUMA }) for (id in 0 until 40) {
            val n = rb.build(tipo, id)
            assertTrue("$tipo/$id vazia", n >= 4 && n <= AuraRuneBuilder.MAX && n % 2 == 0)
            for (k in 0 until n step 2) {
                val x = rb.out[k]; val y = rb.out[k + 1]
                if (x.isNaN()) { assertTrue(y.isNaN()); continue }
                assertTrue("$tipo/$id ($x,$y)", x in -1.3f..1.3f && y in -1.3f..1.3f)
            }
        }
        // runas diferem entre si e entre elementos
        rb.build(AuraTipo.DRACONICA, 1); val a = rb.out.copyOf(40)
        rb.build(AuraTipo.GELO, 1); val b = rb.out.copyOf(40)
        assertTrue(!a.contentEquals(b))
    }

    @Test
    fun resolucaoDoRasterEReduzidaNoCardGrande() {
        assertEquals(1, AuraRaster.downscale(270f))
        assertEquals(2, AuraRaster.downscale(470f))
    }

    @Test
    fun todasAsAurasDesenhamAsTresCamadasEmOs2Tamanhos() {
        assumeTrue(canRaster())
        for ((px, compact) in listOf(360 to true, 780 to false)) {
            val feet = Offset(px / 2f, px * 0.86f)
            val body = px * 0.6f
            for (tipo in AuraTipo.entries.filter { it != AuraTipo.NENHUMA }) {
                val fx = AuraFx(MascotAura(tipo, AuraCor.CIANO), compact, reducedMotion = false, seed = 9)
                repeat(40) { fx.update(1f / 20f, 0f) }
                val raster = AuraRaster()
                val target = ImageBitmap(px, px)
                CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(target), Size(px.toFloat(), px.toFloat())) {
                    raster.prepare(fx, feet, body, 1f, px.toFloat(), px.toFloat())
                    raster.drawGround(this, fx, feet); raster.drawBack(this, fx, feet); raster.drawFront(this, fx, feet)
                }
                val pm = target.toPixelMap()
                var painted = 0
                for (y in 0 until px step 3) for (x in 0 until px step 3) if (pm[x, y].alpha > 0.05f) painted++
                assertTrue("$tipo $px: quase nada desenhado ($painted)", painted > 200)
                // o chão fica embaixo (em volta dos pés), nunca acima do corpo
                val groundOnly = ImageBitmap(px, px)
                CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(groundOnly), Size(px.toFloat(), px.toFloat())) {
                    raster.drawGround(this, fx, feet)
                }
                val gp = groundOnly.toPixelMap()
                var acima = 0
                for (y in 0 until (feet.y - body * 0.3f).toInt() step 3) for (x in 0 until px step 3) if (gp[x, y].alpha > 0.35f) acima++
                assertTrue("$tipo: chão sobe demais ($acima)", acima < 40)
            }
        }
    }

    @Test
    fun reducedMotionDesenhaQuadroEstatico() {
        assumeTrue(canRaster())
        val px = 400
        val feet = Offset(200f, 340f)
        fun frame(): IntArray {
            val fx = AuraFx(MascotAura.DRACONICA_CIANO, compact = false, reducedMotion = true, seed = 1)
            fx.update(0.5f, 0f)
            val bm = ImageBitmap(px, px)
            CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bm), Size(px.toFloat(), px.toFloat())) {
                drawAuraGround(fx, feet, 240f); drawAuraBack(fx, feet, 240f); drawAuraFront(fx, feet, 240f)
            }
            val pm = bm.toPixelMap()
            return IntArray(px * px / 16) { i -> val x = (i % (px / 4)) * 4; val y = (i / (px / 4)) * 4; pm[x, y].alpha.let { (it * 255).toInt() } }
        }
        assertTrue(frame().contentEquals(frame()))
    }
}
