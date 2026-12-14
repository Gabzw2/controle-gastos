package br.casal.gastos.mascot

import java.io.File
import kotlin.math.abs
import kotlin.math.hypot
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class PuppetSkinTest {
    private fun asset(name: String): String {
        val rel = "src/main/assets/mascotes/sprites/dragao/$name"
        val c = listOf(File(rel), File("app/$rel"), File("/home/claude/controle-gastos/app/$rel")).firstOrNull { it.exists() }
        return requireNotNull(c) { "asset $name nao achado" }.readText()
    }

    private val meta = PuppetMeta.parse(asset("negro.json"))!!
    private val skin = PuppetSkin.parse(asset("negro_rig.json"))!!
    private val rig = PuppetRig(meta, skin)
    private val out = FloatArray(2)
    private val out2 = FloatArray(2)

    private fun at(x: Float, y: Float, p: PuppetPose): Pair<Float, Float> { rig.deform(x, y, p, out); return out[0] to out[1] }

    @Test fun parsesBonesAndRejectsGarbage() {
        assertEquals(21, skin.boneCount) // 13 do corpo + 4 patas x 2 segmentos
        assertTrue(skin.index("cabeca") > skin.index("pescoco"))
        assertNull(PuppetSkin.parse("lixo"))
        assertNull(PuppetSkin.parse("""{"tam":320,"ossos":[],"regioes":[]}"""))
    }

    @Test fun weightsSumToOneAndAreNonNegative() {
        var y = 4f
        while (y < 320f) {
            var x = 4f
            while (x < 320f) {
                var s = 0f
                for (b in 0 until skin.boneCount) { val w = skin.weightAt(b, x, y); assertTrue(w >= -1e-4f); s += w }
                assertEquals("($x,$y)", 1f, s, 0.01f)
                x += 12f
            }
            y += 12f
        }
    }

    @Test fun regionsOwnTheirParts() {
        assertTrue(skin.weightAt(skin.index("canelaTL"), 115f, 292f) > 0.9f)         // pata de trás, longe
        assertTrue(skin.weightAt(skin.index("canelaTP"), 208f, 292f) > 0.9f)         // pata de trás, perto
        assertTrue(skin.weightAt(skin.index("antebracoDP"), 285f, 285f) > 0.9f)      // pata da frente, perto
        assertTrue(skin.weightAt(skin.index("antebracoDL"), 252f, 288f) > 0.9f)      // pata da frente, longe (o que aparece)
        assertTrue(skin.weightAt(skin.index("cabeca"), 247f, 114f) > 0.95f)          // olho
        assertTrue(skin.weightAt(skin.index("asaT2"), 30f, 118f) > 0.9f)             // ponta da asa de trás
        assertTrue(skin.weightAt(skin.index("cauda4"), 62f, 198f) > 0.9f)            // cristal
        assertTrue(skin.weightAt(skin.index("asaF"), 295f, 215f) > 0.9f)             // asa da frente
        assertTrue(skin.weightAt(skin.index("peito"), 232f, 228f) > 0.6f)            // barriga clara
    }

    @Test fun restPoseIsIdentity() {
        val p = PuppetPose()
        for ((x, y) in listOf(30f to 120f, 247f to 114f, 115f to 292f, 62f to 198f, 240f to 232f)) {
            val (nx, ny) = at(x, y, p)
            assertEquals(x, nx, 0.01f); assertEquals(y, ny, 0.01f)
        }
    }

    @Test fun feetStayPlantedWhateverTheBodyDoes() {
        val p = PuppetPose().apply {
            stretch = -0.15f; lean = 0.08f; sway = 6f; breath = 0.05f; belly = 0.06f; headAng = 0.2f
            wingA = 0.3f; tail1 = 0.2f; tail2 = 0.2f; tail3 = 0.2f; tail4 = 0.2f
        }
        // pés (IK): o ponto de apoio de cada pata continua no chão, a rotação do tronco e o balanço não o arrastam
        for (leg in 0 until 4) {
            val (fx, fy) = skin.footRest(leg)
            val (nx, ny) = at(fx, fy, p)
            assertEquals("pé $leg x", fx, nx, 1.0f); assertEquals("pé $leg y", fy, ny, 1.0f)
        }
    }

    @Test fun liftRaisesFeetToo() {
        val (fx, fy) = skin.footRest(1)
        val (_, ny) = at(fx, fy, PuppetPose().apply { lift = 20f })
        assertEquals(fy - 20f, ny, 0.8f)
    }

    @Test fun breathingDoesNotMoveHeadOrFeet() {
        val p = PuppetPose().apply { breath = 0.05f }
        for ((x, y) in listOf(247f to 114f, 262f to 40f, 117f to 293f)) {
            val (nx, ny) = at(x, y, p)
            assertEquals(x, nx, 0.6f); assertEquals(y, ny, 0.6f)
        }
        // mas o peito muda de tamanho
        val (cx, _) = at(252f, 230f, p)
        assertTrue("peito alarga ${cx - 252f}", cx - 252f > 1f)
    }

    @Test fun faceAndHornsAreRigidUnderSquashAndStretch() {
        fun dist(p: PuppetPose): Pair<Float, Float> {
            val (ex, ey) = at(247f, 114f, p); val (hx, hy) = at(265f, 40f, p); val (nx, ny) = at(290f, 128f, p)
            return hypot(ex - hx, ey - hy) to hypot(ex - nx, ey - ny)
        }
        val a = dist(PuppetPose())
        for (s in listOf(-0.14f, 0.1f)) {
            val b = dist(PuppetPose().apply { stretch = s; belly = 0.05f; breath = 0.04f })
            assertEquals(a.first, b.first, 0.8f); assertEquals(a.second, b.second, 0.8f)
        }
        // a cabeça gira como um corpo rígido (rotação de cabeça): distâncias iguais
        val c = dist(PuppetPose().apply { headAng = 0.25f; neck = 0.1f })
        assertEquals(a.first, c.first, 0.8f); assertEquals(a.second, c.second, 0.8f)
    }

    @Test fun headNodMovesTheSnoutDownAndHornsBack() {
        val p = PuppetPose().apply { headAng = 0.2f }
        val (_, y0) = at(295f, 130f, PuppetPose()); val (_, y1) = at(295f, 130f, p)
        assertTrue("focinho desce ${y1 - y0}", y1 - y0 > 8f)
    }

    @Test fun tailChainAmplifiesTowardTheTip() {
        val p = PuppetPose().apply { tail1 = 0.1f; tail2 = 0.1f; tail3 = 0.1f; tail4 = 0.1f }
        val base = at(115f, 258f, p).let { hypot(it.first - 115f, it.second - 258f) }
        val mid = at(48f, 243f, p).let { hypot(it.first - 48f, it.second - 243f) }
        val tip = at(62f, 198f, p).let { hypot(it.first - 62f, it.second - 198f) }
        assertTrue("base $base mid $mid tip $tip", base < mid && mid < tip)
    }

    @Test fun wingRotatesAroundShoulderAndTipRipples() {
        val up = PuppetPose().apply { wingA = 0.2f }
        val (_, shoulderY) = at(182f, 172f, up)
        assertEquals(172f, shoulderY, 3f)                 // perto do ombro quase parado
        val (_, tipY) = at(30f, 118f, up)
        assertTrue("ponta sobe ${118f - tipY}", 118f - tipY > 8f)
        val ripple = PuppetPose().apply { wingTip = 0.2f }
        val (_, innerY) = at(150f, 150f, ripple)
        val (_, outerY) = at(30f, 118f, ripple)
        assertTrue(abs(118f - outerY) > abs(150f - innerY) + 3f)
    }

    @Test fun meshIsDenseAndFinite() {
        assertEquals((PuppetRig.SKIN_COLS + 1) * (PuppetRig.SKIN_ROWS + 1), rig.vertexCount)
        assertTrue(rig.vertexCount > 1500)
        val g = PuppetLayout.fit(400f, 400f, meta)
        val pos = FloatArray(rig.vertexCount * 2)
        val p = PuppetPose().apply { stretch = 0.1f; lean = 0.05f; headAng = 0.3f; wingA = 0.4f; wingFold = 1f; tail4 = 0.5f; breath = 0.05f }
        rig.buildPositions(p, g, pos)
        assertTrue(pos.all { it.isFinite() })
        assertNotNull(rig.skin)
    }

    @Test fun eyesStayGluedToTheFace() {
        val p = PuppetPose().apply { headAng = 0.3f; headDy = 5f; stretch = -0.1f }
        val g = PuppetLayout.fit(400f, 400f, meta)
        val eyes = FloatArray(rig.eyeVertexCount * 2)
        rig.buildEyePositions(p, g, 0f, 0f, eyes)
        val ec = rig.eyeCenter()!!
        rig.mapPoint(ec.first, ec.second, p, g, out2)
        val cx = (0 until rig.eyeVertexCount).sumOf { eyes[it * 2].toDouble() } / rig.eyeVertexCount
        val cy = (0 until rig.eyeVertexCount).sumOf { eyes[it * 2 + 1].toDouble() } / rig.eyeVertexCount
        assertEquals(out2[0].toDouble(), cx, 1.5)
        assertEquals(out2[1].toDouble(), cy, 1.5)
    }
}
