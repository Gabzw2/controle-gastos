package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class MascotPathsTest {
    @Test
    fun spriteFilesFollowTheContract() {
        val dir = MascotPaths.defaultSpritesDir("dragao", "negro")
        assertEquals("mascotes/hd2d/dragao/negro", dir)
        assertEquals("mascotes/hd2d/dragao/negro/idle.png", MascotPaths.strip(dir, "idle"))
        assertEquals("mascotes/hd2d/dragao/negro/idle_rim.png", MascotPaths.rim(dir, "idle"))
        assertEquals("mascotes/hd2d/dragao/negro/sprite.json", MascotPaths.spriteJson(dir))
        assertEquals("a/b/falar.png", MascotPaths.strip("a/b/", "falar")) // barra final não duplica
    }

    @Test
    fun oldFileIdentityMapsToTheSpritesFolder() {
        assertEquals("mascotes/hd2d/pato/psicopato", MascotPaths.spritesDirFromFile("mascotes/pato_psicopato.glb"))
        assertEquals("mascotes/hd2d/unicornio/sombrio", MascotPaths.spritesDirFromFile("mascotes/unicornio_sombrio.glb"))
        assertNull(MascotPaths.spritesDirFromFile(null))
        assertNull(MascotPaths.spritesDirFromFile("mascotes/semsublinhado.glb"))
        assertNull(MascotPaths.spritesDirFromFile("mascotes/_x.glb"))
    }

    @Test
    fun defaultFileRoundTripsWithTheDerivation() {
        val f = MascotPaths.defaultFile("gato", "ninja")
        assertEquals("mascotes/gato_ninja.glb", f)
        assertEquals(MascotPaths.defaultSpritesDir("gato", "ninja"), MascotPaths.spritesDirFromFile(f))
    }
}
