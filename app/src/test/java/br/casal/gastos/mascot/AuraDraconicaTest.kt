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
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test

/** Aura dracônica com profundidade: pulse orgânico, camadas separadas, pouca poluição, movimento contínuo. */
class AuraDraconicaTest {
    private fun canRaster(): Boolean = try { ImageBitmap(4, 4); true } catch (t: Throwable) { false }

    private val px = 480
    private val feet = Offset(240f, 410f)
    private val body = 300f

    private fun fx(): AuraFx = AuraFx(MascotAura.DRACONICA_CIANO, compact = false, reducedMotion = false, seed = 3)

    private fun advance(f: AuraFx, seconds: Float) {
        var t = 0f
        while (t < seconds) { f.update(1f / 20f, 0f); t += 1f / 20f }
    }

    private enum class Camada { CHAO, TRAS, FRENTE }

    private fun draw(f: AuraFx, camada: Camada): ImageBitmap {
        val bm = ImageBitmap(px, px)
        CanvasDrawScope().draw(Density(1f), LayoutDirection.Ltr, Canvas(bm), Size(px.toFloat(), px.toFloat())) {
            when (camada) {
                Camada.CHAO -> drawAuraGround(f, feet, body)
                Camada.TRAS -> drawAuraBack(f, feet, body)
                Camada.FRENTE -> drawAuraFront(f, feet, body)
            }
        }
        return bm
    }

    private fun alphas(bm: ImageBitmap, step: Int = 4): FloatArray {
        val pm = bm.toPixelMap()
        val n = px / step
        return FloatArray(n * n) { i -> pm[(i % n) * step, (i / n) * step].alpha }
    }

    @Test
    fun pulseOrganicoNaoEPeriodicoEFicaEm01() {
        val f = fx(); advance(f, 1f)
        val pen = f.pen
        val ctx = AuraPenProbe(pen, f)
        var mn = 1f; var mx = 0f
        val v = FloatArray(900) { k -> ctx.at(k * 0.05f).also { mn = minOf(mn, it); mx = maxOf(mx, it) } }
        assertTrue("faixa $mn..$mx", mn >= 0f && mx <= 1f && mx - mn > 0.5f)
        // não é periódico em nenhuma volta curta: a diferença para a versão deslocada nunca zera em 2..12 s
        for (lag in listOf(40, 80, 130, 200, 240)) {
            var d = 0f
            for (k in 0 until 600) d += kotlin.math.abs(v[k] - v[k + lag])
            assertTrue("periódico em $lag", d / 600f > 0.02f)
        }
    }

    @Test
    fun desenhoEDeterministicoEContinuo() {
        assumeTrue(canRaster())
        val a = fx(); val b = fx()
        advance(a, 3f); advance(b, 3f)
        for (c in Camada.entries) assertTrue("$c", alphas(draw(a, c)).contentEquals(alphas(draw(b, c))))
        // quadro seguinte (1/20 s): muda pouco (sem estalos), mas muda (a aura respira o tempo todo)
        for (c in listOf(Camada.CHAO, Camada.TRAS)) {
            val x0 = alphas(draw(a, c))
            a.update(1f / 20f, 0f)
            val x1 = alphas(draw(a, c))
            var d = 0f; var ch = 0
            for (i in x0.indices) { d += kotlin.math.abs(x0[i] - x1[i]); if (x0[i] != x1[i]) ch++ }
            assertTrue("$c não se mexe", ch > 30)
            assertTrue("$c muda demais entre quadros: ${d / x0.size}", d / x0.size < 0.03f)
        }
    }

    @Test
    fun frenteELeveEForaDoRosto() {
        assumeTrue(canRaster())
        val f = fx(); advance(f, 2f)
        var cobertura = 0f
        var rosto = 0f
        val frames = 40
        repeat(frames) {
            advance(f, 0.35f)
            val pm = draw(f, Camada.FRENTE).toPixelMap()
            var pintados = 0; var tot = 0
            for (y in 0 until px step 3) for (x in 0 until px step 3) { tot++; if (pm[x, y].alpha > 0.12f) pintados++ }
            cobertura += pintados.toFloat() / tot
            // rosto: centro (+0.33B, 0.70B) do corpo, caixa pequena em volta
            val cx = feet.x + 0.33f * body; val cy = feet.y - 0.70f * body
            var s = 0f; var n = 0
            for (y in (cy - 0.10f * body).toInt()..(cy + 0.10f * body).toInt() step 2) for (x in (cx - 0.10f * body).toInt()..(cx + 0.10f * body).toInt() step 2) { s += pm[x, y].alpha; n++ }
            rosto += s / n
        }
        assertTrue("frente poluída: ${cobertura / frames}", cobertura / frames < 0.05f)
        assertTrue("frente cruza o rosto: ${rosto / frames}", rosto / frames < 0.03f)
    }

    @Test
    fun traseiraNaoDesenhaArcosNoCentro() {
        assumeTrue(canRaster())
        // os arcos vivem num anel em volta da silhueta: o miolo (0.25 B) só recebe halo suave, nunca traço claro
        val f = fx(); advance(f, 1f)
        var maxCentro = 0f
        repeat(60) {
            advance(f, 0.13f)
            val pm = draw(f, Camada.TRAS).toPixelMap()
            val cx = feet.x - 0.02f * body; val cy = feet.y - 0.47f * body
            for (y in (cy - 0.25f * body).toInt()..(cy + 0.25f * body).toInt() step 2) for (x in (cx - 0.25f * body).toInt()..(cx + 0.25f * body).toInt() step 2) {
                val c = pm[x, y]
                maxCentro = maxOf(maxCentro, minOf(c.red, c.green, c.blue) * c.alpha)
            }
        }
        assertTrue("traço claro no centro: $maxCentro", maxCentro < 0.5f)
    }

    @Test
    fun chaoGiraDevagarEContinuamente() {
        assumeTrue(canRaster())
        val f = fx(); advance(f, 2f)
        val ref = alphas(draw(f, Camada.CHAO))
        val difs = ArrayList<Float>()
        repeat(6) {
            advance(f, 1.0f)
            val cur = alphas(draw(f, Camada.CHAO))
            var d = 0f
            for (i in ref.indices) d += kotlin.math.abs(ref[i] - cur[i])
            difs.add(d / ref.size)
        }
        assertTrue("chão parado ${difs}", difs.all { it > 0.0005f })
    }

    @Test
    fun comMovimentoReduzidoOQuadroEEstatico() {
        assumeTrue(canRaster())
        fun frame(): FloatArray {
            val f = AuraFx(MascotAura.DRACONICA_CIANO, compact = false, reducedMotion = true, seed = 1)
            f.update(0.5f, 0f)
            return alphas(draw(f, Camada.TRAS)) + alphas(draw(f, Camada.FRENTE)) + alphas(draw(f, Camada.CHAO))
        }
        assertTrue(frame().contentEquals(frame()))
    }

    @Test
    fun compactoDesenhaMenosQueONormal() {
        assumeTrue(canRaster())
        fun calls(compact: Boolean): Int {
            val f = AuraFx(MascotAura.DRACONICA_CIANO, compact, reducedMotion = false, seed = 1)
            advance(f, 2f)
            f.pen.drawCalls = 0
            for (c in Camada.entries) draw(f, c)
            return f.pen.drawCalls
        }
        val n = calls(false); val c = calls(true)
        assertTrue("normal=$n compacto=$c", c < n && c > 30)
    }

    @Test
    fun todasAsCoresDaDraconicaDesenham() {
        assumeTrue(canRaster())
        for (cor in AuraCor.entries) {
            val f = AuraFx(MascotAura(AuraTipo.DRACONICA, cor), compact = false, reducedMotion = false, seed = 2)
            advance(f, 1.5f)
            var pintados = 0
            for (c in Camada.entries) for (a in alphas(draw(f, c), 6)) if (a > 0.05f) pintados++
            assertTrue("$cor: $pintados", pintados > 300)
        }
        assertEquals(AuraTipo.DRACONICA, MascotAura.padraoPara("dragao", "negro").tipo)
    }
}

/** Acesso de teste à respiração orgânica da caneta num instante qualquer (a caneta lê o tempo da aura). */
private class AuraPenProbe(private val pen: AuraPen, private val fx: AuraFx) {
    fun at(t: Float): Float {
        pen.t = t
        return pen.organic(0f)
    }
}
