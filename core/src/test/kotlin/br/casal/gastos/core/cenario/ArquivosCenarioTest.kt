package br.casal.gastos.core.cenario

import org.junit.Assert.*
import org.junit.Test

class ArquivosCenarioTest {
    private val nada: (String) -> Boolean = { false }

    @Test fun escritorioECasa() {
        assertEquals("cenarios/escritorio.glb", ArquivosCenario.arquivo(Lugar.ESCRITORIO, "pato", "pirata", nada))
        assertEquals("cenarios/casa.glb", ArquivosCenario.arquivo(Lugar.CASA, "pato", "pirata", nada))
    }

    @Test fun lazerDaSkin() {
        val f = ArquivosCenario.arquivo(Lugar.LAZER, "pato", "pirata") { it == "cenarios/lazer_pato_pirata.glb" }
        assertEquals("cenarios/lazer_pato_pirata.glb", f)
    }

    @Test fun lazerFallbackClassico() {
        val f = ArquivosCenario.arquivo(Lugar.LAZER, "pato", "vampiro") { it == "cenarios/lazer_pato_classico.glb" }
        assertEquals("cenarios/lazer_pato_classico.glb", f)
    }

    @Test fun lazerFallbackCasa() {
        assertEquals("cenarios/casa.glb", ArquivosCenario.arquivo(Lugar.LAZER, "pato", "vampiro", nada))
        assertEquals("cenarios/casa.glb", ArquivosCenario.arquivo(Lugar.LAZER, null, null) { true })
    }

    @Test fun lazerSemSkinTentaClassico() {
        val f = ArquivosCenario.arquivo(Lugar.LAZER, "gato", null) { it == "cenarios/lazer_gato_classico.glb" }
        assertEquals("cenarios/lazer_gato_classico.glb", f)
    }

    @Test fun idsDoMascote() {
        assertEquals("pato" to "psicopato", ArquivosCenario.idsDoArquivoMascote("mascotes/pato_psicopato.glb"))
        assertEquals("pato" to "vampiro_x", ArquivosCenario.idsDoArquivoMascote("mascotes/pato_vampiro_x.glb"))
        assertNull(ArquivosCenario.idsDoArquivoMascote("mascotes/pato.glb"))
        assertNull(ArquivosCenario.idsDoArquivoMascote("mascotes/_x.glb"))
        assertNull(ArquivosCenario.idsDoArquivoMascote("mascotes/pato_.glb"))
    }
}
