package br.casal.gastos.cenario

import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.MascotClipNames
import br.casal.gastos.mascot.PuppetGait
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.abs
import kotlin.math.sqrt

/** Câmera presa às bordas, locomoção sem patinar e luz dependente da posição. */
class MundoTest {
    private val dt = 1f / 60f

    private fun simular(cam: CameraCena, s: Float, alvoX: (Float) -> Float, alvoY: Float = 330f, aoFim: (Float, CameraCena) -> Unit = { _, _ -> }) {
        var t = 0f
        while (t < s) { cam.atualizar(dt, alvoX(t), alvoY, false); aoFim(t, cam); t += dt }
    }

    @Test
    fun cameraFicaPresaAsBordasDoMundo() {
        val cam = CameraCena()
        // alvo muito além das duas bordas, horizontal e vertical: nunca passa do mundo
        simular(cam, 6f, { if (it < 3f) -900f else 2400f }, alvoY = -800f) { _, c ->
            assertTrue("x ${c.x}", c.x in 0f..CameraCena.MAX_X)
            assertTrue("y ${c.y}", c.y in 0f..CameraCena.MAX_Y)
        }
        assertEquals(CameraCena.MAX_X, cam.x, 0.5f)       // encostou na borda direita e parou (velocidade zerada)
        assertEquals(0f, cam.y, 0.5f)
        simular(cam, 4f, { -50f }, alvoY = 900f)
        assertEquals(0f, cam.x, 0.5f)
        assertEquals(CameraCena.MAX_Y, cam.y, 0.5f)
        assertEquals(0f, cam.velX, 0.01f)
    }

    @Test
    fun zonaMortaNaoMexeACameraEMolaSegueFora() {
        val cam = CameraCena(300f, 128f)
        val centro = 300f + Mundo.JANELA / 2f
        simular(cam, 2f, { centro + CameraCena.ZONA_X * 0.9f * kotlin.math.sin(it * 3f) }, alvoY = 330f)
        assertEquals("dentro da zona morta a câmera não anda", 300f, cam.x, 0.01f)
        // alvo sai da zona: a câmera anda suave (sem pulo) e chega com o alvo na borda da zona
        var anterior = cam.x; var maiorPasso = 0f
        simular(cam, 3f, { centro + 200f }, alvoY = 330f) { _, c -> maiorPasso = maxOf(maiorPasso, abs(c.x - anterior)); anterior = c.x }
        assertTrue("passo $maiorPasso", maiorPasso < 9f)
        assertEquals(centro + 200f - Mundo.JANELA / 2f - CameraCena.ZONA_X, cam.x, 1.5f)
    }

    @Test
    fun cameraSeguePassandoPeloMundoSemPerderODragaoDeVista() {
        val cam = CameraCena()
        val v = 90f
        var x0 = Mundo.X_MIN
        cam.centrar(x0, 330f)
        var t = 0f
        var minTela = 1e9f; var maxTela = -1e9f
        while (x0 < Mundo.X_MAX) {
            x0 += v * dt; t += dt
            cam.atualizar(dt, x0, 330f, false)
            val tela = x0 - cam.x
            minTela = minOf(minTela, tela); maxTela = maxOf(maxTela, tela)
        }
        // o dragão (largura ~170) fica inteiro na janela de 320 o tempo todo
        assertTrue("min $minTela max $maxTela", minTela > 85f && maxTela < Mundo.JANELA - 85f)
    }

    @Test
    fun movimentoReduzidoNaoUsaMola() {
        val cam = CameraCena()
        cam.atualizar(dt, 700f, 100f, true)
        assertEquals(0f, cam.velX, 0f)
        assertEquals(700f - 160f - CameraCena.ZONA_X, cam.x, 0.01f)
    }

    @Test
    fun mundoParaTelaEInverso() {
        val cam = CameraCena(200f, 100f)
        val p = mundoParaTela(500f, 392f, cam, 1f)
        assertEquals(300f, p.x, 1e-3f); assertEquals(292f, p.y, 1e-3f)
        val q = mundoParaTela(500f, 392f, cam, CenarioGeom.F_FUNDO)
        assertEquals(500f - 120f, q.x, 1e-3f)
        val b = telaParaMundo(q.x, q.y, cam, CenarioGeom.F_FUNDO)
        assertEquals(500f, b.x, 1e-3f)
    }

    // ------------------------------------------------------------------------------------------ locomoção

    @Test
    fun andarAtravessaOMundoVoltaEViraNasPontas() {
        val lo = Locomocao(Mundo.X_MIN)
        var viradas = 0
        var t = 0f
        var maxX = 0f; var minX = 1e9f
        // 40 s de andar na velocidade do pé de apoio
        while (t < 40f) {
            if (lo.atualizar(dt, dt, MascotClipNames.WALK)) viradas++
            maxX = maxOf(maxX, lo.x); minX = minOf(minX, lo.x)
            t += dt
        }
        assertTrue("x fora da faixa: $minX..$maxX", minX >= Mundo.X_MIN - 1e-3f && maxX <= Mundo.X_MAX + 1e-3f)
        assertTrue("chegou às duas pontas", maxX > Mundo.X_MAX - 2f && minX < Mundo.X_MIN + 2f)
        assertTrue("viradas $viradas", viradas >= 2)
    }

    @Test
    fun peDeApoioNaoPatinaComODeslocamentoDoCorpo() {
        // mundo: x_pe = x_corpo + dir * footX * escala. No apoio o pé tem que ficar PARADO no mundo (erro < 0.05 px).
        val lo = Locomocao(Mundo.X_MIN + 200f)
        val esc = CenarioGeom.ESCALA_SPRITE
        val out = FloatArray(2)
        var t = 0f
        var maxErro = 0f
        var emApoio = 0
        // acompanha cada pata: segmentos contínuos de apoio, medindo o desvio do x do pé no mundo
        val ini = FloatArray(4) { Float.NaN }
        val ant = BooleanArray(4)
        while (t < 6f) {
            lo.atualizar(dt, dt, MascotClipNames.WALK)
            t += dt
            if (lo.x > Mundo.X_MAX - 40f) break
            val dir = if (lo.esquerda) -1f else 1f
            for (leg in 0 until 4) {
                val ap = PuppetGait.inStance(leg, t)
                val ph = (((t / PuppetGait.WALK_T - PuppetGait.LEG_PHASE[leg]) % 1f) + 1f) % 1f
                PuppetGait.foot(ph, out)
                val mundoX = lo.x + dir * out[0] * esc
                if (ap && ant[leg] && !ini[leg].isNaN()) { maxErro = maxOf(maxErro, abs(mundoX - ini[leg])); emApoio++ }
                else if (ap) ini[leg] = mundoX
                else ini[leg] = Float.NaN
                ant[leg] = ap
            }
        }
        assertTrue("amostras em apoio: $emApoio", emApoio > 200)
        assertTrue("o pé de apoio patinou ${maxErro}px", maxErro < 0.05f)
    }

    @Test
    fun corpoSegueOTempoDeAnimacaoNaoOTempoReal() {
        val a = Locomocao(300f); val b = Locomocao(300f)
        repeat(60) { a.atualizar(dt, dt, MascotClipNames.WALK); b.atualizar(dt, 2f * dt, MascotClipNames.WALK) }
        assertEquals(2f * (a.x - 300f), b.x - 300f, 0.05f)
        // reduzido ou outro estado: não anda
        val c = Locomocao(300f)
        repeat(60) { c.atualizar(dt, dt, MascotClipNames.IDLE); c.atualizar(dt, dt, MascotClipNames.WALK, reduzido = true) }
        assertEquals(300f, c.x, 0f)
    }

    @Test
    fun voarAvancaSobeEDesceComPlaneioEPousa() {
        val lo = Locomocao(Mundo.X_MIN + 50f)
        var t = 0f
        var maxAlt = 0f; var maiorSalto = 0f; var ant = 0f
        while (t < 18f) {
            lo.atualizar(dt, dt, MascotClipNames.FLY)
            maxAlt = maxOf(maxAlt, lo.altitude); maiorSalto = maxOf(maiorSalto, abs(lo.altitude - ant)); ant = lo.altitude
            assertTrue(lo.altitude >= 0f && lo.altitude <= Locomocao.altVooMax + 0.5f)
            assertTrue(lo.x in Mundo.X_MIN..Mundo.X_MAX)
            t += dt
        }
        assertTrue("teto $maxAlt de ${Locomocao.altVooMax}", maxAlt > Locomocao.altVooMax * 0.9f)
        assertTrue("salto de altitude por quadro: $maiorSalto", maiorSalto < 3f)
        // pés (altitude + elevação máxima do ciclo) chegam a Y_VOO_MIN, não além
        val pesMin = Mundo.Y_CHAO - Locomocao.altVooMax - PuppetGait.FLY_LIFT_MAX * CenarioGeom.ESCALA_SPRITE
        assertEquals(Mundo.Y_VOO_MIN, pesMin, 0.01f)
        // pousa
        repeat(60 * 4) { lo.atualizar(dt, 0f, MascotClipNames.IDLE) }
        assertEquals(0f, lo.altitude, 0.5f)
    }

    @Test
    fun paradoEFelizFicamNoLugar() {
        val lo = Locomocao(400f)
        for (st in listOf(MascotClipNames.IDLE, MascotClipNames.HAPPY)) repeat(120) { lo.atualizar(dt, dt, st) }
        assertEquals(400f, lo.x, 0f)
        assertEquals(0f, lo.altitude, 0f)
    }

    @Test
    fun dtCicloTrataAVoltaDoRelogio() {
        assertEquals(0.05f, Locomocao.dtCiclo(0.2f, 0.25f, 0.9f), 1e-5f)
        assertEquals(0.1f, Locomocao.dtCiclo(0.85f, 0.05f, 0.9f), 1e-5f)
        assertEquals(0f, Locomocao.dtCiclo(0.5f, 0.1f, 0.9f), 1e-5f) // salto para trás grande = troca de estado
    }

    // ------------------------------------------------------------------------------------------ luz por posição

    @Test
    fun luzMudaComAPosicaoDoDragao() {
        val perto = luzCena(Ambiente.COMER, PeriodoDia.TARDE, 3f, pos = PosicaoNoMundo(380f))
        val longe = luzCena(Ambiente.COMER, PeriodoDia.TARDE, 3f, pos = PosicaoNoMundo(950f))
        assertTrue("rim ${perto.corRim.alpha} vs ${longe.corRim.alpha}", perto.corRim.alpha > longe.corRim.alpha + 0.05f)
        assertTrue(perto.intensidadeSombra > longe.intensidadeSombra)
        // a lareira (x=380, fundo) fica à esquerda do dragão em 520: luz vem da esquerda (lado < 0), sombra para a direita
        val dir = luzCena(Ambiente.COMER, PeriodoDia.TARDE, 3f, pos = PosicaoNoMundo(560f))
        val esq = luzCena(Ambiente.COMER, PeriodoDia.TARDE, 3f, pos = PosicaoNoMundo(200f))
        assertTrue("lado ${dir.lado} ${esq.lado}", dir.lado < 0f && esq.lado > 0f)
        assertTrue("dir ${dir.direcaoLuz} ${esq.direcaoLuz}", dir.direcaoLuz.x > 0f && esq.direcaoLuz.x < 0f)
        // mais quente perto do fogo: menos azul que longe
        assertTrue(perto.tintaMultiplicativa.blue <= longe.tintaMultiplicativa.blue + 1e-4f)
    }

    @Test
    fun luzPorPosicaoTemValoresValidosEmTodoOMundo() {
        for (a in Ambiente.entries) for (p in PeriodoDia.entries) for (x in 0..1024 step 64) for (alt in listOf(0f, 120f, 240f)) {
            val l = luzCena(a, p, 2f, pos = PosicaoNoMundo(x.toFloat(), alt, x.coerceAtMost(704).toFloat()))
            for (c in listOf(l.tintaMultiplicativa, l.corRim, l.corSombra, l.corRebote)) {
                assertTrue("$a/$p/$x cor $c", c.red in 0f..1f && c.green in 0f..1f && c.blue in 0f..1f && c.alpha in 0f..1f)
            }
            assertEquals(1f, sqrt(l.direcaoLuz.x * l.direcaoLuz.x + l.direcaoLuz.y * l.direcaoLuz.y), 1e-3f)
            assertTrue(l.direcaoLuz.y > 0f)
            assertTrue(l.intensidadeSombra in 0f..0.9f && l.alongamento in 0.5f..3f && l.lado in -1f..1f)
            assertTrue("$a azul ${l.tintaMultiplicativa.blue}", p == PeriodoDia.NOITE || l.tintaMultiplicativa.blue > 0.6f)
        }
    }

    @Test
    fun voarEnfraqueceSombraDeFogoMasMantemOSol() {
        val chao = luzCena(Ambiente.CASA, PeriodoDia.TARDE, 3f, pos = PosicaoNoMundo(700f, 0f))
        val alto = luzCena(Ambiente.CASA, PeriodoDia.TARDE, 3f, pos = PosicaoNoMundo(700f, 230f))
        assertTrue(alto.corRim.alpha < chao.corRim.alpha)
        val solChao = luzCena(Ambiente.LAZER, PeriodoDia.TARDE, 3f, pos = PosicaoNoMundo(300f, 0f))
        val solAlto = luzCena(Ambiente.LAZER, PeriodoDia.TARDE, 3f, pos = PosicaoNoMundo(300f, 230f))
        assertTrue(solAlto.corRim.alpha > solChao.corRim.alpha * 0.7f)
    }

    @Test
    fun geometriaDoMundoEPlacement() {
        val cam = CameraCena(100f, 128f)
        val pl = CenarioGeom.placement(cam, 260f)
        assertEquals(160f, pl.pesX, 1e-4f)
        assertEquals(Mundo.Y_CHAO - 128f, pl.pesY, 1e-4f)
        assertEquals(1024f, Mundo.LARGURA, 0f); assertEquals(448f, Mundo.ALTURA, 0f)
    }
}
