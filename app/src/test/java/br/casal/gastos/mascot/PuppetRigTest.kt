package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class PuppetRigTest {
    private val json = """{"versao":3,"tam":320,"peY":300,"caixa":[10,30,310,300],"olhos":[205,87,233,109],"cabecaY":114,"provisorio":true}"""
    private val meta = PuppetMeta.parse(json)!!
    private val rig = PuppetRig(meta)
    private val out = FloatArray(2)

    @Test fun parseMeta() {
        assertEquals(320, meta.tam); assertEquals(300, meta.peY); assertEquals(114, meta.cabecaY)
        assertEquals(270, meta.altura); assertTrue(meta.provisorio); assertNotNull(meta.olhos)
        assertNull(PuppetMeta.parse("{}")); assertNull(PuppetMeta.parse("lixo"))
        assertNull(PuppetMeta.parse("""{"tam":320,"caixa":[5,5,5,5]}"""))
        assertNull(PuppetMeta.parse("""{"tam":320,"peY":300,"caixa":[10,30,310,300],"olhos":null}""")?.olhos)
    }

    @Test fun paths() {
        assertEquals("mascotes/sprites/dragao/negro.json", PuppetPaths.json("dragao", "negro"))
        assertEquals("dragao" to "negro", PuppetPaths.speciesAndSkin("mascotes/hd2d/dragao/negro"))
        assertNull(PuppetPaths.speciesAndSkin("x"))
    }

    @Test fun feetStayAnchored() {
        val p = PuppetPose().apply { stretch = -0.2f; lean = 0.1f; sway = 9f; belly = 0.1f; headDy = 8f; wing = 3f }
        for (x in listOf(40f, 160f, 280f)) {
            rig.deform(x, 300f, p, out)
            assertEquals(300f, out[1], 0.5f)
            assertEquals(x, out[0], 0.5f)
        }
    }

    @Test fun areaIsPreservedInTrunk() {
        val p = PuppetPose().apply { stretch = 0.10f }
        val cx = meta.centroX
        // meio do tronco: largura x altura preservadas
        rig.deform(cx + 50f, 220f, p, out)
        val sx = (out[0] - cx) / 50f
        rig.deform(cx, 200f, p, out); val y1 = out[1]
        rig.deform(cx, 240f, p, out); val y2 = out[1]
        val sy = (y2 - y1) / 40f
        assertEquals(1f, sx * sy, 0.08f)
    }

    @Test fun headFollowsTrunkAndAddsOffset() {
        val p = PuppetPose().apply { headDy = 6f; headDx = 4f }
        rig.deform(150f, 60f, p, out)
        assertEquals(66f, out[1], 0.5f); assertEquals(154f, out[0], 0.5f)
        rig.deform(150f, 250f, p, out) // tronco baixo quase não sente
        assertEquals(250f, out[1], 0.6f)
    }

    @Test fun leanIsShearNotRotation() {
        val p = PuppetPose().apply { lean = 0.1f }
        rig.deform(160f, 200f, p, out); assertEquals(160f + 10f, out[0], 0.5f); assertEquals(200f, out[1], 0.01f)
    }

    @Test fun liftMovesWholeBodyUp() {
        val p = PuppetPose().apply { lift = 20f }
        rig.deform(160f, 300f, p, out); assertEquals(280f, out[1], 0.01f)
    }

    @Test fun meshIsWellFormed() {
        assertEquals((PuppetRig.COLS + 1) * (PuppetRig.ROWS + 1), rig.vertexCount)
        assertTrue(rig.indices.all { it in 0 until rig.vertexCount })
        assertEquals(PuppetRig.COLS * PuppetRig.ROWS * 6, rig.indices.size)
        val g = PuppetLayout.fit(400f, 400f, meta)
        val pos = FloatArray(rig.vertexCount * 2)
        rig.buildPositions(PuppetPose(), g, pos)
        assertTrue(pos.all { it.isFinite() })
        // sem deformação o vértice dos pés cai na linha dos pés da geometria
        assertEquals(g.feetY, g.screenY(300f), 0.01f)
    }

    @Test fun flipMirrorsAroundFeet() {
        val g = PuppetLayout.fit(400f, 400f, meta)
        val a = g.screenX(meta.centroX + 30f)
        g.flip = -1f
        assertEquals(g.feetX - (a - g.feetX), g.screenX(meta.centroX + 30f), 0.01f)
    }

    @Test fun eyeSquashAnchorsAtBase() {
        val g = PuppetLayout.fit(400f, 400f, meta)
        val open = FloatArray(rig.eyeVertexCount * 2); val shut = FloatArray(open.size)
        rig.buildEyePositions(PuppetPose(), g, 0f, 0f, open); rig.buildEyePositions(PuppetPose(), g, 0.9f, 0f, shut)
        val last = open.size - 1 // y do último vértice (base)
        assertEquals(open[last], shut[last], 0.01f)
        assertTrue(shut[1] > open[1]) // topo desceu
    }

    @Test fun placementPutsFeetOnSceneGround() {
        // cena 320 (pés em 160,280; sprite de 230): numa área quadrada de 640 a escala é 2x
        val place = PuppetPlacement(320f, 160f, 280f, 230f)
        val g = PuppetLayout.fit(640f, 640f, meta, place)
        assertEquals(320f, g.feetX, 0.01f)
        assertEquals(560f, g.feetY, 0.01f)
        assertEquals(230f * 2f / meta.tam, g.scale, 1e-4f)
        // área larga ("cobrir"): a arte é centrada, então os pés ficam no centro horizontal da área
        val wide = PuppetLayout.fit(800f, 400f, meta, place)
        assertEquals(400f, wide.feetX, 0.01f)
        assertEquals((400f - 800f) / 2f + 280f * 2.5f, wide.feetY, 0.01f)
    }
}
