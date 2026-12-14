package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class MascotPathsTest {
    @Test
    fun spriteFilesFollowTheContract() {
        val dir = MascotPaths.defaultSpritesDir("dragao", "negro")
        assertEquals("mascotes/sprites/dragao/negro", dir)
        assertEquals("mascotes/sprites/dragao/negro/idle.png", MascotPaths.strip(dir, "idle"))
        assertEquals("mascotes/sprites/dragao/negro/idle_rim.png", MascotPaths.rim(dir, "idle"))
        assertEquals("mascotes/sprites/dragao/negro/sprite.json", MascotPaths.spriteJson(dir))
        assertEquals("a/b/falar.png", MascotPaths.strip("a/b/", "falar")) // barra final não duplica
    }

    @Test
    fun oldIdentityAndKeyMapToTheSpritesFolder() {
        // identidade antiga das preferências = "mascotes/<especie>_<skin>.<extensão>" (a extensão não importa)
        val antiga = "mascotes/pato_psicopato." + "bin"
        assertEquals("pato_psicopato", MascotPaths.chave(antiga))
        assertEquals("mascotes/sprites/pato/psicopato", MascotPaths.spritesDirFromFile(antiga))
        assertEquals("mascotes/sprites/unicornio/sombrio", MascotPaths.spritesDirFromFile("unicornio_sombrio"))
        assertEquals("mascotes/sprites/pato/chapeu_palha", MascotPaths.spritesDirFromFile("pato_chapeu_palha"))
        assertNull(MascotPaths.spritesDirFromFile(null))
        assertNull(MascotPaths.spritesDirFromFile("mascotes/semsublinhado." + "bin"))
        assertNull(MascotPaths.spritesDirFromFile("mascotes/_x." + "bin"))
    }

    @Test
    fun keyRoundTripsWithTheDerivation() {
        val k = MascotPaths.chave("gato", "ninja")
        assertEquals("gato_ninja", k)
        assertEquals(MascotPaths.defaultSpritesDir("gato", "ninja"), MascotPaths.spritesDirFromFile(k))
    }
}
