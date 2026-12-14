package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** Campos opcionais do rig: "amplitude" (multiplicadores), "ganho" e "rigido" por osso. */
class PuppetAmplitudeTest {
    private fun comAmp(json: String, amp: String) = json.replaceFirst("\"ossos\"", "\"amplitude\":$amp,\"ossos\"")

    @Test fun padraoNaoMudaNada() {
        val s = PuppetSkin.parse(PerfilRigs.bipede(true), "pato")!!
        assertTrue(s.perfil.amp.isPadrao)
        val o = PuppetPose(); o.wingA = 0.8f; o.tail1 = 0.3f
        s.perfil.amp.apply(o, MascotClipNames.WALK)
        assertEquals(0.8f, o.wingA, 0f); assertEquals(0.3f, o.tail1, 0f)
    }

    @Test fun amplitudeEscalaAsaAcenoCaudaECadeia() {
        val s = PuppetSkin.parse(comAmp(PerfilRigs.bipede(true), "{\"asa\":0.5,\"aceno\":0.5,\"cauda\":0.2,\"cadeia\":0.5,\"cadeiaVoo\":0.5,\"corpo\":0.5}"), "pato")!!
        val a = s.perfil.amp
        val o = PuppetPose(); o.wingA = 1f; o.wingF = 1f; o.tail1 = 1f; o.seg[0] = 1f; o.lean = 1f
        a.apply(o, MascotClipNames.WALK)
        assertEquals(0.5f, o.wingA, 1e-6f); assertEquals(0.2f, o.tail1, 1e-6f); assertEquals(0.5f, o.seg[0], 1e-6f); assertEquals(0.5f, o.lean, 1e-6f)
        val w = PuppetPose(); w.wingA = 1f; a.apply(w, MascotClipNames.WAVE)
        assertEquals(0.25f, w.wingA, 1e-6f)
        val f = PuppetPose(); f.seg[0] = 1f; a.apply(f, MascotClipNames.FLY)
        assertEquals(0.25f, f.seg[0], 1e-6f)
    }

    @Test fun passoMenorEncurtaOCurso() {
        val base = PuppetSkin.parse(PerfilRigs.negroComo(null, null))!!.perfil
        val curto = PuppetSkin.parse(comAmp(PerfilRigs.negroComo(null, null), "{\"passo\":0.5}"))!!.perfil
        assertEquals(base.stride * 0.5f, curto.stride, 1e-4f)
    }
}
