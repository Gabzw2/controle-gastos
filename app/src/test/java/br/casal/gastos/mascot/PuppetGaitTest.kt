package br.casal.gastos.mascot

import java.io.File
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** Andar e voar do Dragão Negro: pé de apoio parado no mundo, diagonal, voo acima do chão, nunca de costas, loop fechado. */
class PuppetGaitTest {
    private fun asset(name: String): String {
        val rel = "src/main/assets/mascotes/sprites/dragao/$name"
        val c = listOf(File(rel), File("app/$rel"), File("/home/claude/controle-gastos/app/$rel")).firstOrNull { it.exists() }
        return requireNotNull(c) { "asset $name nao achado" }.readText()
    }

    private val meta = PuppetMeta.parse(asset("negro.json"))!!
    private val skin = PuppetSkin.parse(asset("negro_rig.json"))!!
    private val rig = PuppetRig(meta, skin)
    private val input = PuppetInput()
    private val out = FloatArray(2)

    /** Pé de repouso da pata [leg] deformado pela pose (px de arte). */
    private fun foot(leg: Int, p: PuppetPose): Pair<Float, Float> {
        val (fx, fy) = skin.footRest(leg)
        rig.deform(fx, fy, p, out)
        return out[0] to out[1]
    }

    private fun walkPose(t: Float): PuppetPose = PuppetPose().also { PuppetGait.walk(t, it) }
    private fun flyPose(t: Float): PuppetPose = PuppetPose().also { PuppetGait.fly(t, it) }

    @Test fun skinHasFourLegsWithTwoSegmentsAndMoreThanThirteenBones() {
        assertTrue(skin.boneCount > 13)
        assertEquals(21, skin.boneCount)
        assertTrue(skin.hasLegs)
        for (n in listOf("coxaTP", "canelaTP", "coxaTL", "canelaTL", "bracoDP", "antebracoDP", "bracoDL", "antebracoDL")) assertTrue(n, skin.index(n) >= 0)
        for (leg in 0 until 4) assertTrue("alcance da pata $leg", skin.legReach(leg) > 45f)
    }

    @Test fun supportFootStaysStillInWorldCoordinates() {
        // o personagem anda no lugar e o chão rola a walkSpeed: no mundo, x = x_do_corpo + v t; no apoio isso é CONSTANTE (1 px)
        val v = PuppetGait.walkSpeed()
        val peY = meta.peY.toFloat()
        for (leg in 0 until 4) {
            var t = 0f
            var segStartX = Float.NaN
            var wasStance = false
            var worst = 0f
            var worstY = 0f
            var stanceFrames = 0
            while (t < 3 * PuppetGait.WALK_T) {
                // margem de 3% de fase para dentro do apoio (nas bordas o pé está pousando/saindo)
                val ph = ((t / PuppetGait.WALK_T - PuppetGait.LEG_PHASE[leg]) % 1f + 1f) % 1f
                val inside = ph in 0.02f..(PuppetGait.DUTY - 0.02f)
                if (inside) {
                    val (x, y) = foot(leg, walkPose(t))
                    val wx = x + v * t
                    if (!wasStance) segStartX = wx
                    worst = max(worst, abs(wx - segStartX))
                    worstY = max(worstY, abs(y - skin.footRest(leg).second))
                    stanceFrames++
                }
                wasStance = inside
                t += 1f / 60f
            }
            assertTrue("pata $leg ficou em apoio", stanceFrames > 60)
            assertTrue("pata $leg patinou ${worst} px no apoio", worst <= 1f)
            assertTrue("pata $leg saiu do chao ${worstY} px", worstY <= 1f)
        }
    }

    @Test fun supportFootStaysStillThroughTheAnimator() {
        val an = PuppetAnimator(meta)
        val v = PuppetGait.walkSpeed()
        // aquece 3 s e mede 2 ciclos (o animator mistura, tem molas e piscar: nada disso pode mexer os pés)
        var t = 0f
        while (t < 3f) { an.update(1f / 60f, MascotClipNames.WALK, t % PuppetGait.WALK_T); t += 1f / 60f }
        val start = t
        val segX = FloatArray(4) { Float.NaN }
        val was = BooleanArray(4)
        var worst = 0f
        while (t < start + 2 * PuppetGait.WALK_T) {
            val ts = t % PuppetGait.WALK_T
            an.update(1f / 60f, MascotClipNames.WALK, ts)
            for (leg in 0 until 4) {
                val ph = ((ts / PuppetGait.WALK_T - PuppetGait.LEG_PHASE[leg]) % 1f + 1f) % 1f
                val inside = ph in 0.03f..(PuppetGait.DUTY - 0.03f)
                if (inside) {
                    val (x, _) = foot(leg, an.pose)
                    val wx = x + v * t
                    if (!was[leg]) segX[leg] = wx
                    worst = max(worst, abs(wx - segX[leg]))
                }
                was[leg] = inside
            }
            t += 1f / 60f
        }
        assertTrue("pe patinou $worst px", worst <= 1f)
    }

    @Test fun diagonalPairsAlternate() {
        var t = 0f
        var sawA = false
        var sawB = false
        while (t < PuppetGait.WALK_T) {
            val p = walkPose(t)
            val air = BooleanArray(4) { p.footY[it] > 2f }
            // TP (0) e DL (3) levantam juntas; TL (1) e DP (2) juntas
            assertEquals("diagonal A em t=$t", air[0], air[3])
            assertEquals("diagonal B em t=$t", air[1], air[2])
            // e nunca as duas diagonais no ar ao mesmo tempo (andar, não pular)
            assertTrue("t=$t", !(air[0] && air[1]))
            if (air[0]) sawA = true
            if (air[1]) sawB = true
            t += 1f / 60f
        }
        assertTrue(sawA && sawB)
    }

    @Test fun swingFootRisesInAnArcAndLandsAtGroundSpeed() {
        val f = FloatArray(2)
        var peak = 0f
        var u = PuppetGait.DUTY
        while (u < 1f) { PuppetGait.foot(u, f); peak = max(peak, f[1]); u += 0.005f }
        assertEquals(PuppetGait.SWING_H, peak, 0.6f)
        // emenda do ciclo: o pé pousa onde o apoio começa e na mesma velocidade do chão
        PuppetGait.foot(0.9999f, f); val xEnd = f[0]
        PuppetGait.foot(0f, f); val xStart = f[0]
        assertEquals(xStart, xEnd, 0.2f)
    }

    @Test fun bodyBobsTwicePerCycleAndStaysSmall() {
        val ys = (0 until 120).map { walkPose(it / 120f * PuppetGait.WALK_T).crouch }
        var crossings = 0
        val mean = ys.average().toFloat()
        for (i in ys.indices) if ((ys[i] - mean) * (ys[(i + 1) % ys.size] - mean) < 0) crossings++
        assertEquals(4, crossings) // 2 máximos + 2 mínimos = 4 cruzamentos da média
        assertTrue("bob ${ys.max() - ys.min()}", ys.max() - ys.min() in 2f..8f)
    }

    @Test fun walkLoopsSeamlessly() {
        for (n in listOf(MascotClipNames.WALK, MascotClipNames.FLY)) {
            val T = PuppetStates.duration(n)
            for (t in listOf(0f, 0.17f, 0.61f)) {
                val a = PuppetPose(); val b = PuppetPose()
                PuppetStates.sample(n, t, input, a); PuppetStates.sample(n, t + T, input, b)
                for ((x, y) in listOf(a.wingA to b.wingA, a.wingTip to b.wingTip, a.wingF to b.wingF, a.tail4 to b.tail4, a.mane to b.mane,
                    a.headAng to b.headAng, a.breath to b.breath, a.lift to b.lift, a.crouch to b.crouch, a.pitch to b.pitch, a.sway to b.sway,
                    a.footX[0] to b.footX[0], a.footY[3] to b.footY[3], a.wingLen to b.wingLen)) assertEquals("$n t=$t", x, y, 1e-3f)
            }
        }
    }

    @Test fun animatorIsPeriodicAfterWarmUp() {
        for (n in listOf(MascotClipNames.WALK, MascotClipNames.FLY)) {
            val an = PuppetAnimator(meta)
            val T = PuppetStates.duration(n)
            var t = 0f
            while (t < 4 * T) { an.update(1f / 60f, n, t % T); t += 1f / 60f }
            val snap = ArrayList<FloatArray>()
            for (i in 0 until 3) {
                // mesmo instante do ciclo, ciclos consecutivos
                while (kotlin.math.abs((t % T) - 0.3f * T) > 0.5f / 60f) { an.update(1f / 60f, n, t % T); t += 1f / 60f }
                val p = an.pose
                snap.add(floatArrayOf(p.wingA, p.wingTip, p.tail4, p.mane, p.headAng, p.neck, p.breath, p.lift, p.crouch, p.sway, p.footX[0], p.footY[1]))
                an.update(1f / 60f, n, t % T); t += 1f / 60f
                t += 0f
                while ((t % T) > 0.3f * T) { an.update(1f / 60f, n, t % T); t += 1f / 60f }
            }
            for (i in snap[1].indices) assertEquals("$n campo $i", snap[1][i], snap[2][i], 2e-3f + 1e-3f * abs(snap[1][i]))
        }
    }

    @Test fun flightKeepsBodyAndFeetOffTheGround() {
        val T = PuppetGait.FLY_T
        val alt = meta.altura.toFloat()
        var minLift = 1e9f; var maxLift = 0f
        var t = 0f
        while (t < T) {
            val p = flyPose(t)
            minLift = min(minLift, p.lift); maxLift = max(maxLift, p.lift)
            assertTrue("pernas recolhidas", p.tuck == 1f)
            for (leg in 0 until 4) {
                val (_, y) = foot(leg, p)
                assertTrue("pe $leg em t=$t y=$y deveria estar bem acima do chao ${meta.peY}", y < meta.peY - 0.20f * alt)
            }
            t += 1f / 30f
        }
        assertTrue("corpo sobe >= 25% ($minLift)", minLift >= 0.25f * alt)
        assertTrue("corpo sobe <= 45% ($maxLift)", maxLift <= 0.45f * alt)
        assertTrue("varia entre as batidas e o planeio", maxLift - minLift > 20f)
    }

    @Test fun flightBeatsDownFastAndUpSlowThenGlides() {
        // descida (da crista ao vale) mais rápida que a subida; depois um planeio com asas abertas e leve descida do corpo
        fun firstWhere(from: Float, f: (Float) -> Boolean): Float { var t = from; while (t < from + PuppetGait.FLY_T) { if (f(t)) return t; t += 0.005f }; return -1f }
        val top = 0.0f
        val bottom = firstWhere(top) { PuppetGait.wingAngle(it) <= -0.45f }
        val backUp = firstWhere(bottom) { PuppetGait.wingAngle(it) >= 0.55f }
        assertTrue("descida ${bottom - top}s deve ser < subida ${backUp - bottom}s", (bottom - top) < 0.6f * (backUp - bottom))
        val g0 = 2.0f; val g1 = 3.0f
        var t = g0
        while (t < g1) { assertTrue("planeio com asas abertas em $t = ${PuppetGait.wingAngle(t)}", PuppetGait.wingAngle(t) in -0.05f..0.35f); t += 0.05f }
        assertTrue("desce no planeio", PuppetGait.flyLift(g1) < PuppetGait.flyLift(g0) - 3f)
        // a subida do corpo acontece nas descidas das asas
        assertTrue(PuppetGait.flyLift(0.3f) > PuppetGait.flyLift(0.0f) + 8f)
        val up = flyPose(0.6f); val down = flyPose(0.15f)
        assertTrue("asa encurta na subida ${up.wingLen} x ${down.wingLen}", up.wingLen < down.wingLen - 0.04f)
        assertTrue(up.wingLen >= 0.8f && down.wingLen <= 1f)
    }

    @Test fun neverFacesAwayAndNeverMirrorsInsideTheRig() {
        for (n in listOf(MascotClipNames.WALK, MascotClipNames.FLY)) {
            val an = PuppetAnimator(meta)
            val T = PuppetStates.duration(n)
            var t = 0f
            val xf = skin.newTransforms()
            while (t < 2 * T) {
                an.update(1f / 60f, n, t % T)
                val p = an.pose
                assertEquals(1f, p.turn, 1e-4f)                                     // sem virada: escala X do corpo = 1
                assertTrue(p.flipDisp == 1f || p.flipDisp == -1f || !p.flipDriven)
                skin.solve(p, xf)
                for (b in 0 until skin.boneCount) {                                   // nenhum osso espelha (determinante > 0)
                    val o = b * 6
                    val det = xf[o] * xf[o + 3] - xf[o + 1] * xf[o + 2]
                    assertTrue("$n osso ${skin.boneName(b)} det=$det", det > 0.4f)
                }
                // a cabeça segue à DIREITA do quadril e da cauda: o dragão olha para a frente (3/4), nunca de costas
                rig.deform(247f, 114f, p, out); val headX = out[0]
                rig.deform(62f, 198f, p, out); val tailX = out[0]
                rig.deform(200f, 240f, p, out); val hipX = out[0]
                assertTrue("$n cabeça à frente do corpo", headX > hipX && hipX > tailX)
                t += 1f / 30f
            }
        }
    }

    @Test fun flipKeepsScaleXAtPlusMinusOneOutsideTheTurn() {
        val an = PuppetAnimator(meta)
        an.setFlip(false)
        var t = 0f
        val T = PuppetGait.WALK_T
        var flipped = false
        var settled = 0
        while (t < 3f) {
            an.update(1f / 60f, MascotClipNames.WALK, t % T)
            if (t > 1f && !flipped) { an.setFlip(true); flipped = true }
            val p = an.pose
            val eff = p.turn * p.flipDisp
            assertTrue("largura efetiva ${eff} limitada a [-1, 1]", abs(eff) <= 1.0001f)
            if (p.turn == 1f) { settled++; assertEquals(1f, abs(p.flipDisp), 0f) }
            t += 1f / 60f
        }
        assertTrue(settled > 100)
        assertEquals(-1f, an.pose.flipDisp, 0f)
    }

    @Test fun otherStatesKeepTheirFeetPlanted() {
        // com IK, os pés dos 11 estados que não andam nem voam ficam no chão enquanto o corpo balança (os pulos o levantam de propósito)
        val an = PuppetAnimator(meta)
        val calm = listOf(MascotClipNames.IDLE, MascotClipNames.WAVE, MascotClipNames.TALK, MascotClipNames.THINK, MascotClipNames.SAD, MascotClipNames.SLEEP, MascotClipNames.ANGRY, MascotClipNames.SHY)
        for (n in calm) {
            val T = PuppetStates.duration(n)
            var t = 0f
            var worst = 0f
            while (t < T) {
                an.update(1f / 60f, n, t)
                for (leg in 0 until 4) {
                    val (x, y) = foot(leg, an.pose)
                    val (rx, ry) = skin.footRest(leg)
                    worst = max(worst, max(abs(x - rx), abs(y - ry)))
                }
                t += 1f / 60f
            }
            assertTrue("$n pé mexeu $worst px", worst <= 2.5f)
        }
    }
}
