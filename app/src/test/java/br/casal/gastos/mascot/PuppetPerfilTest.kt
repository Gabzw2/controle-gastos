package br.casal.gastos.mascot

import kotlin.math.abs
import kotlin.math.hypot
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** Perfis de movimento (quadrupede, sentado, bipede, slime, serpente) com rigs sintéticos (sem a arte real). */
class PuppetPerfilTest {
    private val meta = PuppetMeta.parse(PerfilRigs.META)!!
    private fun skin(json: String, especie: String? = null) = PuppetSkin.parse(json, especie)!!

    private val rigs: Map<String, PuppetSkin> by lazy {
        mapOf(
            "quadrupede" to skin(PerfilRigs.negroComo(null, null)),
            "sentado" to skin(PerfilRigs.negroComo("sentado", false)),
            "bipede/pato" to skin(PerfilRigs.bipede(true), "pato"),
            "bipede/pinguim" to skin(PerfilRigs.bipede(false), "pinguim"),
            "bipede/coruja" to skin(PerfilRigs.bipede(true), "coruja"),
            "slime" to skin(PerfilRigs.slime(false)),
            "serpente" to skin(PerfilRigs.serpente(true)),
        )
    }

    private fun metaFor(key: String): PuppetMeta = if (key == "quadrupede" || key == "sentado") {
        PuppetMeta.parse("""{"versao":3,"tam":320,"peY":300,"caixa":[8,34,311,300],"olhos":[238,104,256,124],"cabecaY":162}""")!!
    } else meta

    @Test fun perfilEVoaLidosDoRig() {
        assertEquals("quadrupede", rigs.getValue("quadrupede").perfil.id)
        assertTrue(rigs.getValue("quadrupede").voa)                       // padrão: tem asaT
        assertEquals("sentado", rigs.getValue("sentado").perfil.id)
        assertFalse(rigs.getValue("sentado").voa)
        assertEquals("bipede", rigs.getValue("bipede/pato").perfil.id)
        assertEquals("slime", rigs.getValue("slime").perfil.id)
        assertEquals("serpente", rigs.getValue("serpente").perfil.id)
        assertEquals(2, rigs.getValue("bipede/pato").legCount)
        assertEquals(4, rigs.getValue("quadrupede").legCount)
        assertEquals(0, rigs.getValue("slime").legCount)
        assertEquals(6, rigs.getValue("serpente").segCount)
        // sem "perfil" => quadrupede; "voa" ausente e sem asas => false; perfil desconhecido => quadrupede
        assertEquals("quadrupede", skin(PerfilRigs.negroComo("coisa", null)).perfil.id)
        assertFalse(skin(PerfilRigs.slime(null)).voa)
        assertTrue(skin(PerfilRigs.bipede(null)).voa)                    // tem asaP
    }

    @Test fun estiloDoBipedePorEspecieEPeloJson() {
        assertEquals("gingado", rigs.getValue("bipede/pinguim").perfil.estilo)
        assertEquals("balanco", rigs.getValue("bipede/pato").perfil.estilo)
        assertEquals("pulinhos", rigs.getValue("bipede/coruja").perfil.estilo)
        assertEquals("gingado", skin(PerfilRigs.bipede(true, "gingado"), "pato").perfil.estilo)
    }

    @Test fun dragaoNegroContinuaComOsNumerosDoPiloto() {
        val p = rigs.getValue("quadrupede").perfil
        assertEquals(PuppetGait.walkSpeed(), p.walkSpeed, 1e-4f)
        assertEquals(PuppetGait.WALK_T, p.walkT, 0f)
        assertEquals(PuppetGait.STRIDE, p.stride, 0f)
        assertEquals(PuppetGait.FLY_T, p.flyT, 0f)
        assertEquals(PuppetGait.walkTravel(), p.walkTravel, 1e-3f)
    }

    @Test fun estadosDisponiveisEstadoVoarSoParaQuemVoa() {
        for ((k, s) in rigs) {
            val e = PuppetStates.estadosDisponiveis(s)
            assertTrue(k, e.containsAll(MascotClipNames.ALL))
            assertEquals(k, s.voa, MascotClipNames.FLY in e)
            assertEquals(k, MascotClipNames.ALL.size + (if (s.voa) 1 else 0), e.size)
        }
        assertTrue(MascotClipNames.FLY in PuppetStates.estadosDisponiveis(null as PuppetSkin?))
        assertEquals(13, MascotClipNames.ALL.size)
    }

    @Test fun voarSemVoaCaiEmAndar() {
        for (k in listOf("sentado", "bipede/pinguim", "slime")) {
            val p = rigs.getValue(k).perfil
            assertEquals(MascotClipNames.WALK, PuppetStates.efetivo(MascotClipNames.FLY, p))
            assertEquals(p.walkT, PuppetStates.duration(MascotClipNames.FLY, p), 0f)
            assertEquals(p.walkT, PuppetStates.playerClips(p).getValue(MascotClipNames.FLY).durationSec, 0f)
            val a = PuppetPose(); val b = PuppetPose()
            val inp = PuppetInput()
            PuppetStates.sample(MascotClipNames.FLY, 0.37f, inp, a, p)
            PuppetStates.sample(MascotClipNames.WALK, 0.37f, inp, b, p)
            assertEquals(k, b.lift, a.lift, 0f); assertEquals(k, b.shiftX, a.shiftX, 0f); assertEquals(k, b.crouch, a.crouch, 0f)
            // o animator também mapeia
            val an = PuppetAnimator(meta, perfil = p)
            an.update(0.016f, MascotClipNames.FLY, 0.1f)
            assertEquals(MascotClipNames.WALK, an.state)
        }
        val voa = rigs.getValue("bipede/pato").perfil
        assertEquals(MascotClipNames.FLY, PuppetStates.efetivo(MascotClipNames.FLY, voa))
        assertEquals(voa.flyT, PuppetStates.duration(MascotClipNames.FLY, voa), 0f)
    }

    @Test fun velocidadesPorPerfil() {
        val v = rigs.mapValues { it.value.perfil.walkSpeed }
        for ((k, x) in v) assertTrue("$k $x", x in 20f..140f)
        assertNotEquals(v.getValue("slime"), v.getValue("serpente"))
        // pinguim mais lento que pato
        assertTrue(v.getValue("bipede/pinguim") < v.getValue("bipede/pato"))
        // pulos: velocidade média = distância dos pulos por ciclo
        val s = rigs.getValue("slime").perfil
        assertEquals(s.stride * s.hops / s.walkT, s.walkSpeed, 1e-4f)
    }

    // ------------------------------------------------------------------------------------------------ laço fechado
    private fun fields(p: PuppetPose): FloatArray {
        val l = ArrayList<Float>()
        l += listOf(p.lift, p.stretch, p.lean, p.sway, p.headDx, p.headDy, p.belly, p.breath, p.neck, p.headAng, p.mane, p.wingA, p.wingTip,
            p.wingF, p.tail1, p.tail2, p.tail3, p.tail4, p.crouch, p.pitch, p.tuck, p.wingLen, p.wingFLen, p.shiftX, p.baseSpread)
        for (i in 0 until 4) { l += p.footX[i]; l += p.footY[i] }
        for (i in 0 until PuppetPose.SEGS) l += p.seg[i]
        return l.toFloatArray()
    }

    @Test fun andarEVoarFechamEmLaco() {
        for ((k, s) in rigs) {
            val p = s.perfil
            val inp = PuppetInput()
            val a = PuppetPose(); val b = PuppetPose()
            for (state in listOf(MascotClipNames.WALK, MascotClipNames.FLY)) {
                if (state == MascotClipNames.FLY && !p.voa) continue
                val T = PuppetStates.duration(state, p)
                var t = 0f
                while (t < T) {
                    PuppetStates.sample(state, t, inp, a, p)
                    PuppetStates.sample(state, t + T, inp, b, p)
                    val fa = fields(a); val fb = fields(b)
                    for (i in fa.indices) assertEquals("$k $state t=$t campo $i", fa[i], fb[i], 2e-3f)
                    // e a pose da volta do ciclo encosta na do começo (sem salto)
                    t += 0.07f
                }
                PuppetStates.sample(state, 0f, inp, a, p)
                PuppetStates.sample(state, T - 0.001f, inp, b, p)
                val fa = fields(a); val fb = fields(b)
                for (i in fa.indices) assertEquals("$k $state emenda campo $i", fa[i], fb[i], 0.35f)
            }
        }
    }

    // ------------------------------------------------------------------------------------------------ sem patinar
    private val xf = FloatArray(0)

    /** Pé [leg] em coordenadas de mundo (x do quadro + v*t), com a pose sorteada no tempo [t]. */
    private fun footWorldAt(s: PuppetSkin, leg: Int, t: Float, inp: PuppetInput, pose: PuppetPose, out: FloatArray): Boolean {
        PuppetStates.sample(MascotClipNames.WALK, t, inp, pose, s.perfil)
        val m = s.newTransforms()
        s.solve(pose, m)
        s.footWorld(leg, m, out)
        out[0] += s.perfil.walkSpeed * t
        return true
    }

    @Test fun peDeApoioFicaParadoNoMundo() {
        for ((k, s) in rigs) {
            val p = s.perfil
            if (s.legCount == 0 || p.id == PuppetPerfil.SERPENTE_ID) continue
            val inp = PuppetInput()
            val pose = PuppetPose()
            val out = FloatArray(2)
            for (leg in 0 until 4) {
                if (!s.hasLeg(leg)) continue
                var refX = 0f; var refY = 0f; var inContact = false
                var contacts = 0
                var worst = 0f
                val rest = s.footRest(leg)
                val dt = 1f / 240f
                var t = 0f
                val total = p.walkT * 2f
                while (t < total) {
                    footWorldAt(s, leg, t, inp, pose, out)
                    val contact = if (p.isHop) pose.lift <= 1e-4f && pose.footY[leg] <= 1e-4f else PuppetGait.inStance(leg, t, p)
                    if (contact) {
                        if (!inContact) { inContact = true; refX = out[0]; refY = out[1]; contacts++ }
                        worst = maxOf(worst, abs(out[0] - refX), abs(out[1] - refY))
                        assertEquals("$k perna $leg y no chão t=$t", rest.second, out[1], 2.0f)
                    } else inContact = false
                    t += dt
                }
                assertTrue("$k perna $leg tocou o chão", contacts >= 2)
                assertTrue("$k perna $leg patinou $worst px", worst < 1.6f)
            }
        }
    }

    @Test fun pulosSoAvancamNoAr() {
        for (k in listOf("sentado", "slime", "bipede/coruja")) {
            val p = rigs.getValue(k).perfil
            assertTrue(k, p.isHop)
            val inp = PuppetInput()
            val pose = PuppetPose()
            var prev = 0f
            var avancoNoAr = 0f
            var avancoNoChao = 0f
            val dt = 1f / 240f
            var t = 0f
            PuppetStates.sample(MascotClipNames.WALK, 0f, inp, pose, p)
            prev = p.walkSpeed * 0f + pose.shiftX
            while (t < p.walkT) {
                t += dt
                PuppetStates.sample(MascotClipNames.WALK, t, inp, pose, p)
                val s = p.walkSpeed * t + pose.shiftX              // posição do corpo no mundo (Locomocao + deslocamento da pose)
                val d = s - prev
                prev = s
                if (pose.lift > 1e-4f) avancoNoAr += d else avancoNoChao += abs(d)
            }
            assertTrue("$k nao avancou no ar", avancoNoAr > 0.95f * p.stride * p.hops)
            assertTrue("$k anda no chao ($avancoNoChao px)", avancoNoChao < 0.04f * p.stride * p.hops)
        }
    }

    // ------------------------------------------------------------------------------------------------ 14 estados em todo perfil
    @Test fun todosOsEstadosFuncionamEmTodosOsPerfis() {
        for ((k, s) in rigs) {
            val m = metaFor(k)
            val rig = PuppetRig(m, s)
            val g = PuppetGeometry(m, 1f, 0f, 0f)
            val rest = FloatArray(rig.vertexCount * 2)
            rig.buildPositions(PuppetPose(), g, rest)
            val pos = FloatArray(rest.size)
            val estados = if (s.voa) MascotClipNames.ALL_PUPPET else MascotClipNames.ALL_PUPPET // Voar sem voa também não pode quebrar
            for (state in estados) {
                val an = PuppetAnimator(m, perfil = s.perfil)
                an.setFlip(false)
                val dur = PuppetStates.duration(state, s.perfil)
                var t = 0f
                var worstEdge = 0f
                var n = 0
                while (t < dur * 1.5f) {
                    an.update(1f / 60f, state, t % dur)
                    t += 1f / 60f
                    if (n++ % 6 != 0) continue
                    rig.buildPositions(an.pose, g, pos)
                    for (i in pos.indices) {
                        assertTrue("$k $state NaN", pos[i].isFinite())
                        assertTrue("$k $state fugiu: ${pos[i]}", abs(pos[i]) < 900f)
                    }
                    // nada rasgando: as arestas da malha não podem esticar além de um limite
                    val cols = rig.cols + 1
                    for (r in 0..rig.rows) for (c in 0 until rig.cols) {
                        val a = r * cols + c
                        val l0 = hypot(rest[a * 2] - rest[(a + 1) * 2], rest[a * 2 + 1] - rest[(a + 1) * 2 + 1]).coerceAtLeast(2f)
                        val l1 = hypot(pos[a * 2] - pos[(a + 1) * 2], pos[a * 2 + 1] - pos[(a + 1) * 2 + 1])
                        worstEdge = maxOf(worstEdge, l1 / l0)
                    }
                    for (f in listOf(an.pose.eyeClosed, an.pose.eyeGlow, an.pose.lift)) assertTrue("$k $state pose", f.isFinite())
                }
                // (arestas pequenas junto ao pivô de um membro girado esticam: o piloto aprovado chega a ~7x em comemorar; a costura dura do rig sintético, sem rampa de pescoço, passa de 12x na cabeça da serpente dormindo; o limite pega malha rasgada de verdade (centenas de px))
                if (System.getenv("VER_ARESTAS") == "1") println("ARESTA $k $state $worstEdge")
                assertTrue("$k $state aresta esticou ${worstEdge}x", worstEdge < 14f)
            }
        }
    }

    @Test fun ossosAusentesNaoQuebram() {
        // slime sem pernas/asas/cauda, serpente sem bracoD, rig mínimo: nenhum estado dá erro nem NaN
        val minimo = """{"tam":320,"base":"torso","ossos":[{"nome":"raiz","pai":null,"pivo":[160,300]},{"nome":"torso","pai":"raiz","pivo":[160,290]}],"regioes":[]}"""
        val s = skin(minimo)
        assertEquals(0, s.legCount); assertFalse(s.voa); assertEquals(0, s.segCount)
        val rig = PuppetRig(meta, s)
        val g = PuppetGeometry(meta, 1f, 0f, 0f)
        val pos = FloatArray(rig.vertexCount * 2)
        for (state in MascotClipNames.ALL_PUPPET) {
            val an = PuppetAnimator(meta, perfil = s.perfil)
            for (f in 0 until 90) { an.update(1f / 60f, state, f / 60f); rig.buildPositions(an.pose, g, pos) }
            assertTrue(state, pos.all { it.isFinite() })
        }
    }

    @Test fun slimeAchataEEsticaMaisQueOsOutros() {
        val inp = PuppetInput()
        val a = PuppetPose(); val b = PuppetPose()
        PuppetStates.sample(MascotClipNames.HAPPY, 0.13f, inp, a, rigs.getValue("slime").perfil)
        PuppetStates.sample(MascotClipNames.HAPPY, 0.13f, inp, b, rigs.getValue("bipede/pato").perfil)
        assertTrue(abs(a.stretch) > 1.5f * abs(b.stretch))
        assertTrue(a.baseSpread > 0f)
    }

    @Test fun bipedeLevantaAsasEmFelizEAcenando() {
        val p = rigs.getValue("bipede/pato").perfil
        val inp = PuppetInput()
        val o = PuppetPose()
        PuppetStates.sample(MascotClipNames.HAPPY, 0.7f, inp, o, p)
        assertTrue(o.wingA > 0.5f)
        PuppetStates.sample(MascotClipNames.WAVE, 1.0f, inp, o, p)
        assertTrue(o.wingA > 0.95f)
    }

    @Test fun serpenteEnrolaDormindoEOndulaNoAndar() {
        val p = rigs.getValue("serpente").perfil
        val inp = PuppetInput()
        val o = PuppetPose()
        PuppetStates.sample(MascotClipNames.SLEEP, 1f, inp, o, p)
        assertTrue(o.seg.take(6).all { it > 0.3f })
        PuppetStates.sample(MascotClipNames.WALK, 0.5f, inp, o, p)
        assertTrue(o.seg.take(6).any { abs(it) > 0.1f })
        // voa: sobe e desce de verdade
        var mn = 1e9f; var mx = -1e9f
        var t = 0f
        while (t < p.flyT) { PuppetStates.sample(MascotClipNames.FLY, t, inp, o, p); mn = minOf(mn, o.lift); mx = maxOf(mx, o.lift); t += 0.05f }
        assertTrue(mx - mn > 20f)
    }

    @Test fun bipedeVoandoBateAsasECorpoOscila() {
        val p = rigs.getValue("bipede/pato").perfil
        val inp = PuppetInput()
        val o = PuppetPose()
        var wMin = 1e9f; var wMax = -1e9f; var lMin = 1e9f; var lMax = -1e9f
        var t = 0f
        while (t < p.flyT) {
            PuppetStates.sample(MascotClipNames.FLY, t, inp, o, p)
            wMin = minOf(wMin, o.wingA); wMax = maxOf(wMax, o.wingA); lMin = minOf(lMin, o.lift); lMax = maxOf(lMax, o.lift)
            assertEquals(1f, o.tuck, 0f)
            t += 0.02f
        }
        assertTrue(wMax - wMin > 1.2f)
        assertTrue(lMax - lMin > 6f)
        assertTrue(lMin >= p.flyLiftMin - 1f && lMax <= p.flyLiftMax + 1f)
    }
}
