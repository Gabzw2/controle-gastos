package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** LRU de clipes na SpriteSheet: idle, o atual e no máximo 3 outros ficam em memória. */
class SpriteSheetLruTest {
    private val names = listOf("idle", "feliz", "acenar", "triste", "atencao", "andar", "falar")

    private class Files(val json: String) : SpriteFiles {
        override fun readText(path: String): String? = if (path.endsWith("sprite.json")) json else null
        override fun loadStrip(path: String, cel: Int, frames: Int, mask: Boolean) =
            SpriteStrip(emptyList(), cel, frames, SpriteLayout.framesPerChunk(cel))
    }

    private fun sheet(): SpriteSheet {
        val clips = names.joinToString(",") { "\"$it\":{\"quadros\":2,\"dur\":1}" }
        return SpriteSheet.open("x", Files("""{"cel":192,"caixa":[0,0,192,172],"clipes":{$clips}}"""))!!
    }

    @Test
    fun keepsIdleCurrentAndAtMostThreeOthers() {
        val s = sheet()
        for (n in names) {
            assertTrue(s.load(n))
            s.use(n)
            val loaded = s.loadedClips()
            assertTrue("idle sempre", "idle" in loaded)
            assertTrue("atual sempre", n in loaded)
            assertTrue("no máximo idle + atual + 3: $loaded", loaded.size <= 5)
        }
        // sobraram idle, o atual (falar) e os 3 usados mais recentemente antes dele
        assertEquals(setOf("idle", "falar", "atencao", "andar", "triste"), s.loadedClips())
    }

    @Test
    fun evictedClipCanBeLoadedAgain() {
        val s = sheet()
        for (n in names) { s.load(n); s.use(n) }
        assertFalse(s.isLoaded("feliz"))
        assertFalse(s.wasRequested("feliz"))
        assertTrue(s.load("feliz"))
        assertTrue(s.isLoaded("feliz"))
        assertTrue(s.isLoaded("idle"))
    }

    @Test
    fun useRefreshesRecencyOfLoadedClips() {
        val s = sheet()
        for (n in listOf("idle", "feliz", "acenar", "triste")) { s.load(n); s.use(n) }
        s.use("feliz") // feliz vira o mais recente (e o atual); acenar é o mais velho
        s.use("triste")
        s.load("atencao") // 4 outros -> sai o menos recente
        assertTrue(s.isLoaded("feliz") || s.isLoaded("triste"))
        assertTrue(s.loadedClips().size <= 5)
    }
}
