package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.graphics.toPixelMap
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File

/** Sistema de TEMAS dos cenários: catálogo por (tema, ambiente), fallback para o piloto, metadados gerados e desenho dos vivos. */
class CenarioTemasTest {
    private fun canRaster(): Boolean = try { ImageBitmap(4, 4); true } catch (t: Throwable) { false }

    private val larguraPlano = mapOf(Plano.LONGE to 512f, Plano.FUNDO to 768f, Plano.MEIO to 1024f)

    @Test
    fun temaDeJuntaEspecieESkin() {
        assertEquals("dragao_fogo", temaDe("dragao", "fogo"))
        assertEquals("pato_chapeu_palha", temaDe("pato", "chapeu_palha"))
        assertEquals("dragao_negro", TEMA_PADRAO)
    }

    @Test
    fun apiAntigaEAtalhoDoTemaPadrao() {
        for (a in Ambiente.entries) {
            val d = CenarioCatalogo.def(a)
            assertEquals(TEMA_PADRAO, d.tema)
            assertEquals("cenarios2d/dragao_negro/${a.name.lowercase()}", d.pasta)
            assertEquals(d, CenarioCatalogo.def(TEMA_PADRAO, a))
        }
    }

    @Test
    fun temaInexistenteCaiNoPadrao() {
        assertFalse(CenarioCatalogo.temaDisponivel("zzz_nao_existe"))
        assertEquals(TEMA_PADRAO, CenarioCatalogo.resolverTema("zzz_nao_existe"))
        for (a in Ambiente.entries) assertEquals(CenarioCatalogo.def(a), CenarioCatalogo.def("zzz_nao_existe", a))
        assertTrue(CenarioCatalogo.temaDisponivel(TEMA_PADRAO))
        assertTrue(CenarioCatalogo.temas().contains(TEMA_PADRAO))
    }

    @Test
    fun todosOsTemasGeradosTemOsQuatroAmbientesConsistentes() {
        for (t in CenarioCatalogo.temas()) for (a in Ambiente.entries) {
            val d = CenarioCatalogo.def(t, a)
            assertEquals(t, d.tema); assertEquals(a, d.ambiente)
            assertEquals("cenarios2d/$t/${a.name.lowercase()}", d.pasta)
            val tag = "$t/$a"
            for (l in d.luzes) {
                val w = larguraPlano.getValue(l.plano)
                assertTrue("$tag luz x=${l.x}", l.x in -40f..(w + 40f) && l.y in -40f..488f && l.raio > 0f && l.forca in 0f..1.5f)
            }
            for (f in d.fontes) {
                val w = larguraPlano.getValue(f.plano)
                assertTrue("$tag fonte x=${f.x}", f.x in -40f..(w + 40f) && f.y in -40f..488f && f.raio > 0f && f.forca in 0f..1.5f)
            }
            var n = 0
            for (e in d.emissores) { n += e.n; assertTrue("$tag emissor", e.n in 1..200 && e.periodo > 0f) }
            assertTrue("$tag partículas demais: $n", n <= 220)
            for (v in d.vivos) assertTrue("$tag vivo $v", v.n in 1..80 && v.alfa in 0f..1.5f)
            if (t != TEMA_PADRAO) assertTrue("$tag precisa de fontes de luz", d.fontes.isNotEmpty() && d.luzes.isNotEmpty())
        }
    }

    @Test
    fun arquivosDoTemaExistemNoDisco() {
        val raiz = listOf("src/main/assets", "app/src/main/assets", "../app/src/main/assets", "/home/claude/controle-gastos/app/src/main/assets")
            .map { File(it) }.firstOrNull { File(it, "cenarios2d").isDirectory }
        assumeTrue(raiz != null)
        for (t in CenarioCatalogo.temas()) for (a in Ambiente.entries) for (k in listOf("longe", "fundo", "chao", "meio", "frente")) {
            val d = File(raiz, "cenarios2d/$t/${a.name.lowercase()}")
            assertTrue("falta $d/$k", File(d, "$k.webp").isFile || File(d, "$k.png").isFile)
        }
    }

    @Test
    fun cenarioDeCadaTemaDesenhaSemCamadasComVivos() {
        assumeTrue(canRaster())
        val px = 320
        for (t in CenarioCatalogo.temas()) for (a in Ambiente.entries) for (frente in listOf(false, true)) {
            val bm = ImageBitmap(px, px)
            val per = PeriodoDia.entries[(t.length + a.ordinal) % 3]
            CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bm), Size(px.toFloat(), px.toFloat())) {
                drawMundo(CenarioCatalogo.def(t, a), null, per, 4.2f + a.ordinal, CENARIO_CICLO_S, CameraCena(300f, 128f), frente = frente)
            }
            if (!frente) {
                val pm = bm.toPixelMap()
                var pintados = 0
                for (y in 0 until px step 4) for (x in 0 until px step 4) if (pm[x, y].alpha > 0.02f) pintados++
                assertTrue("$t/$a: $pintados", pintados > 1000)
            }
        }
    }

    @Test
    fun vivosGenericosMudamComOTempo() {
        assumeTrue(canRaster())
        val px = 320
        fun soma(def: CenarioDef, t: Float): FloatArray {
            val bm = ImageBitmap(px, px)
            CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bm), Size(px.toFloat(), px.toFloat())) {
                drawMundo(def, null, PeriodoDia.NOITE, t, CENARIO_CICLO_S, CameraCena(300f, 128f), frente = false)
            }
            val pm = bm.toPixelMap()
            return FloatArray(80 * 80) { i -> val c = pm[(i % 80) * 4, (i / 80) * 4]; c.red + c.green + c.blue }
        }
        for (t in CenarioCatalogo.temas().filter { it != TEMA_PADRAO }) for (a in Ambiente.entries) {
            val d = CenarioCatalogo.def(t, a)
            assertNotNull(d)
            val x0 = soma(d, 3f); val x1 = soma(d, 3.7f)
            var dif = 0f
            for (i in x0.indices) dif += kotlin.math.abs(x0[i] - x1[i])
            assertTrue("$t/$a parado: $dif", dif > 1f)
        }
    }
}
