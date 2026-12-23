package br.casal.gastos.mascot

import android.content.Context
import br.casal.gastos.cenario.CenarioCatalogo
import br.casal.gastos.cenario.TEMA_PADRAO
import br.casal.gastos.cenario.temaDe
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Fase 2: o catálogo de 67 skins, os arquivos de cada uma (puppet + cenários), as auras padrão e a ausência de resíduos do 3D. */
class CatalogoSkinsTest {
    private val raiz: File = listOf("src/main/assets", "app/src/main/assets", "../app/src/main/assets", "/home/claude/controle-gastos/app/src/main/assets")
        .map { File(it) }.first { File(it, "mascotes/catalogo.json").isFile }
    private val camadas = listOf("longe", "fundo", "chao", "meio", "frente")
    private val ambientes = listOf("trabalho", "lazer", "casa", "comer")

    private val catalogo: List<MascotSpecies> by lazy { MascotCatalog.parse(File(raiz, "mascotes/catalogo.json").readText()) }
    private val skins by lazy { catalogo.flatMap { sp -> sp.skins.map { sp.id to it } } }

    @Test
    fun catalogoTem67SkinsEEspecieRaposaSemDragaoVermelho() {
        assertEquals(67, skins.size)
        assertEquals(9, catalogo.size)
        assertEquals("Raposa", catalogo.first { it.id == "raposa" }.nome)
        assertNull(catalogo.first { it.id == "dragao" }.skins.firstOrNull { it.id == "vermelho" })
        assertEquals(67, skins.map { it.second.arquivo }.toSet().size) // chaves únicas
        for ((_, s) in skins) { assertTrue(s.nome, s.nome.isNotBlank()); assertTrue(s.id, s.descricao.length > 15) }
    }

    @Test
    fun cadaSkinTemPuppetRigETemaComOsQuatroAmbientesEAsCincoCamadas() {
        for ((e, s) in skins) {
            val tag = "$e/${s.id}"
            assertEquals(tag, "mascotes/sprites/$e/${s.id}", s.sprites)
            assertEquals(tag, temaDe(e, s.id), s.tema)
            for (suf in listOf(".webp", "_rim.webp", "_olhos.webp", ".json", "_rig.json")) assertTrue("falta $tag$suf", File(raiz, "mascotes/sprites/$e/${s.id}$suf").isFile)
            assertTrue("tema $tag sem cenário", CenarioCatalogo.temaDisponivel(s.tema))
            assertTrue(s.tema in CenarioCatalogo.temas())
            for (a in ambientes) for (k in camadas) {
                val d = File(raiz, "cenarios2d/${s.tema}/$a")
                assertTrue("falta ${s.tema}/$a/$k", File(d, "$k.webp").isFile || File(d, "$k.png").isFile)
            }
            // perfil e voa do catálogo = os do rig (sem o campo no rig: quadrúpede, voa se tem asa)
            val rig = MiniJson.parse(File(raiz, "mascotes/sprites/$e/${s.id}_rig.json").readText()) as Map<*, *>
            assertEquals(tag, (rig["perfil"] as? String) ?: "quadrupede", s.perfil)
            if (rig["voa"] is Boolean) assertEquals(tag, rig["voa"], s.voa)
        }
    }

    @Test
    fun todoTemaDoCatalogoExisteENenhumTemaSobra() {
        val doCatalogo = skins.map { it.second.tema }.toSet()
        assertEquals(doCatalogo, CenarioCatalogo.temas().toSet())
        assertTrue(TEMA_PADRAO in doCatalogo)
    }

    @Test
    fun auraPadraoDefinidaParaTodasEDragaoNegroContinuaDraconicaCiano() {
        val chaves = skins.map { "${it.first}/${it.second.id}" }.toSet()
        assertEquals("aura sem skin ou skin sem aura", chaves, MascotAura.PADROES.keys)
        for ((e, s) in skins) {
            val a = MascotAura.padraoPara(e, s.id)
            assertFalse("$e/${s.id}", a.isNone)
            assertEquals(a, MascotCatalog.defaultAuraFor(catalogo, s.arquivo))
        }
        assertEquals(MascotAura(AuraTipo.DRACONICA, AuraCor.CIANO), MascotAura.padraoPara("dragao", "negro"))
        assertEquals(MascotAura(AuraTipo.FOGO, AuraCor.LARANJA), MascotAura.padraoPara("dragao", "fogo"))
        assertEquals(MascotAura(AuraTipo.GELO, AuraCor.CIANO), MascotAura.padraoPara("Dragão", " GELO "))
        assertEquals(MascotAura.DEFAULT, MascotAura.padraoPara("dragao", "vermelho"))
        // pelo menos 6 tipos diferentes no conjunto (coerência temática, não tudo igual)
        assertTrue(MascotAura.PADROES.values.map { it.tipo }.toSet().size >= 6)
    }

    @Test
    fun preferenciaAntigaOuInexistenteCaiNumPadraoValido() {
        val antiga = "mascotes/pato_detetive." + "bin"
        assertEquals("pato_detetive", MascotCatalog.resolve(catalogo, antiga)?.arquivo)
        assertEquals("pato_detetive", MascotCatalog.resolve(catalogo, "pato_detetive")?.arquivo)
        val padrao = MascotCatalog.defaultSkin(catalogo)
        assertNotNull(padrao)
        for (ruim in listOf(null, "", "mascotes/dragao_vermelho." + "bin", "dragao_vermelho", "lixo", "x_y")) {
            assertEquals("$ruim", padrao, MascotCatalog.resolve(catalogo, ruim))
        }
        assertEquals("dragao_negro", MascotCatalog.temaFor(catalogo, "dragao_negro"))
        assertEquals("pato_chapeu_palha", MascotCatalog.temaFor(catalogo, "pato_chapeu_palha"))
        assertEquals(TEMA_PADRAO, MascotCatalog.temaFor(catalogo, "lixo"))
        assertEquals("raposa", MascotCatalog.findSpecies(catalogo, "raposa_nove_caudas")?.id)
    }

    @Test
    fun semResiduosDoPlayer3D() {
        val ass = File(raiz, "mascotes")
        assertEquals("sobraram modelos 3D", emptyList<String>(), ass.listFiles { f -> f.name.endsWith(".glb") }!!.map { it.name })
        assertFalse("pasta hd2d antiga", File(ass, "hd2d").exists())
        assertFalse("sobra do pipeline 3D", File(ass, "base_custom").exists())
        val fontes = File(raiz, "../java").walkTopDown().filter { it.isFile && it.extension == "kt" }
        for (f in fontes) {
            val t = f.readText()
            assertFalse("${f.name} cita .glb", t.contains("." + "glb"))
            assertFalse("${f.name} cita SceneView", t.contains("Scene" + "View"))
            assertFalse("${f.name} cita dragao_vermelho", t.contains("dragao_" + "vermelho"))
        }
        assertFalse(File(ass, "catalogo.json").readText().contains("." + "glb"))
    }
}
