package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class AuraTest {

    // ------------------------------------------------------------- serialização

    @Test
    fun serializaTipoECor() {
        assertEquals("BRILHO:DOURADO", MascotAura(AuraTipo.BRILHO, AuraCor.DOURADO).serialize())
        assertEquals("RAIOS:ARCO_IRIS", MascotAura(AuraTipo.RAIOS, AuraCor.ARCO_IRIS).serialize())
    }

    @Test
    fun todasAsCombinacoesFazemIdaEVolta() {
        for (t in AuraTipo.entries) for (c in AuraCor.entries) {
            val a = MascotAura(t, c)
            assertEquals(a, MascotAura.parse(a.serialize()))
        }
    }

    @Test
    fun parseAceitaMinusculasEEspacos() {
        assertEquals(MascotAura(AuraTipo.CHAMA, AuraCor.AZUL), MascotAura.parse(" chama : Azul "))
        assertEquals(MascotAura(AuraTipo.BRILHO, AuraCor.DOURADO), MascotAura.parse("Brilho:Dourado"))
    }

    @Test
    fun valorInvalidoVoltaAoPadrao() {
        val padrao = MascotAura(AuraTipo.BRILHO, AuraCor.DOURADO)
        assertEquals(padrao, MascotAura.DEFAULT)
        listOf(null, "", "   ", "BRILHO", "BRILHO:", ":DOURADO", "XYZ:DOURADO", "CHAMA:INEXISTENTE", "A:B:C", "CHAMA;AZUL")
            .forEach { assertEquals("para '$it'", padrao, MascotAura.parse(it)) }
    }

    @Test
    fun nenhumaEhValida() {
        val a = MascotAura.parse("NENHUMA:AZUL")
        assertTrue(a.isNone)
        assertFalse(MascotAura.DEFAULT.isNone)
    }

    // ------------------------------------------------------------- cores

    @Test
    fun hsvConhecido() {
        assertEquals(0xFFFF0000.toInt(), AuraColors.hsvToArgb(0f, 1f, 1f))
        assertEquals(0xFF00FF00.toInt(), AuraColors.hsvToArgb(120f, 1f, 1f))
        assertEquals(0xFF0000FF.toInt(), AuraColors.hsvToArgb(240f, 1f, 1f))
        assertEquals(0xFFFFFFFF.toInt(), AuraColors.hsvToArgb(77f, 0f, 1f))
        assertEquals(AuraColors.hsvToArgb(10f, 0.5f, 0.5f), AuraColors.hsvToArgb(370f, 0.5f, 0.5f))
    }

    @Test
    fun arcoIrisMudaComOTempoEFechaOCiclo() {
        val c0 = AuraCor.ARCO_IRIS.mainAt(0f)
        val c1 = AuraCor.ARCO_IRIS.mainAt(1.5f)
        val c2 = AuraCor.ARCO_IRIS.mainAt(3f)
        assertNotEquals(c0, c1)
        assertTrue(AuraColors.distance(c0, c2) > 150) // meia volta: cor bem diferente
        assertEquals(c0, AuraCor.ARCO_IRIS.mainAt(AuraColors.RAINBOW_PERIOD_S)) // volta completa
        assertEquals(0f, AuraColors.rainbowHue(0f), 1e-4f)
        assertEquals(180f, AuraColors.rainbowHue(AuraColors.RAINBOW_PERIOD_S / 2f), 1e-3f)
    }

    @Test
    fun arcoIrisFaseDesloca() {
        assertNotEquals(AuraCor.ARCO_IRIS.mainAt(1f, 0f), AuraCor.ARCO_IRIS.mainAt(1f, 0.5f))
        assertEquals(AuraColors.rainbowHue(1f, 0f), AuraColors.rainbowHue(1f, 1f), 1e-3f)
    }

    @Test
    fun coresFixasNaoDependemDoTempo() {
        for (c in AuraCor.entries.filter { !it.rainbow }) {
            assertEquals(c.main, c.mainAt(12.3f, 0.7f))
            assertEquals(c.glow, c.glowAt(3f))
            assertEquals(c.edge, c.edgeAt(5f))
        }
    }

    @Test
    fun paletaCompleta() {
        assertTrue(AuraCor.entries.size >= 13)
        for (c in AuraCor.entries) {
            assertEquals(0xFF, c.main ushr 24)
            assertEquals(0xFF, c.glow ushr 24)
            assertEquals(0xFF, c.edge ushr 24)
            if (!c.rainbow) assertNotEquals("glow == main em ${c.name}", c.main, c.glow)
        }
        // o Preto é escuro e tem borda clara
        val p = AuraCor.PRETO
        assertTrue(p.dark)
        fun lum(x: Int) = AuraColors.red(x) + AuraColors.green(x) + AuraColors.blue(x)
        assertTrue(lum(p.main) < 200)
        assertTrue(lum(p.edge) > 560)
    }

    // ------------------------------------------------------------- humor / pulso

    @Test
    fun humorFelizMaisForteERapidoQueTriste() {
        val h = AuraDynamics.forMood(MascotMood.HAPPY)
        val n = AuraDynamics.forMood(MascotMood.NEUTRAL)
        val s = AuraDynamics.forMood(MascotMood.SAD)
        assertTrue(h.intensity > n.intensity && n.intensity > s.intensity)
        assertTrue(h.speed > n.speed && n.speed > s.speed)
    }

    @Test
    fun pulseConsomeUmaVez() {
        val p = AuraPulse()
        assertEquals(0f, p.consume(), 0f)
        p.trigger(0.4f)
        p.trigger(1f)
        p.trigger(0.2f)
        assertEquals(1f, p.consume(), 0f)
        assertEquals(0f, p.consume(), 0f)
    }

    // ------------------------------------------------------------- pool de partículas

    @Test
    fun poolNuncaPassaDoMaximoERecicla() {
        val pool = ParticlePool(1000) // pedido acima do teto
        assertEquals(AURA_MAX_PARTICLES, pool.capacity)
        val seen = HashSet<Int>()
        repeat(500) {
            val i = pool.spawn()
            assertTrue(i in 0 until pool.capacity)
            seen.add(i)
            assertTrue(pool.aliveCount <= AURA_MAX_PARTICLES)
        }
        assertEquals(AURA_MAX_PARTICLES, pool.aliveCount)
        assertEquals(AURA_MAX_PARTICLES, seen.size)
        assertEquals(500 - AURA_MAX_PARTICLES, pool.recycledCount)
    }

    @Test
    fun poolReutilizaVagaLiberada() {
        val pool = ParticlePool(4)
        val a = pool.spawn(); pool.spawn(); pool.spawn(); pool.spawn()
        assertEquals(4, pool.aliveCount)
        pool.kill(a)
        assertEquals(3, pool.aliveCount)
        assertEquals(a, pool.spawn()) // pega a vaga livre sem reciclar
        assertEquals(0, pool.recycledCount)
        pool.kill(a); pool.kill(a) // matar duas vezes não desconta duas
        assertEquals(3, pool.aliveCount)
        pool.clear()
        assertEquals(0, pool.aliveCount)
    }

    @Test
    fun poolRecicla_aMaisVelha() {
        val pool = ParticlePool(3)
        val a = pool.spawn(); pool.life[a] = 1f; pool.age[a] = 0.9f
        val b = pool.spawn(); pool.life[b] = 1f; pool.age[b] = 0.1f
        val c = pool.spawn(); pool.life[c] = 1f; pool.age[c] = 0.5f
        assertEquals(a, pool.spawn())
        assertEquals(1, pool.recycledCount)
        assertEquals(0f, pool.age[a], 0f) // zerada
    }

    @Test
    fun simulacaoRespeitaOTetoParaTodosOsTipos() {
        for (tipo in AuraTipo.entries) {
            for (cap in listOf(AURA_MAX_PARTICLES, 24)) {
                val sim = AuraSim(tipo, cap, seed = 3)
                var maxAlive = 0
                repeat(60 * 20) { f ->
                    if (f % 97 == 0) sim.triggerPulse(1f)
                    sim.update(1f / 60f, AuraDynamics.forMood(MascotMood.HAPPY))
                    maxAlive = maxOf(maxAlive, sim.pool.aliveCount)
                    assertTrue(sim.pool.aliveCount <= cap)
                    assertTrue(sim.activeBolts() <= AURA_MAX_BOLTS)
                }
                assertTrue("$tipo: max=$maxAlive cap=$cap", maxAlive <= cap)
                if (tipo != AuraTipo.NENHUMA && tipo != AuraTipo.BRILHO && tipo != AuraTipo.RAIOS) {
                    assertTrue("$tipo deveria ter partículas", maxAlive > 0)
                }
            }
        }
    }

    @Test
    fun particulasMorremEDeixamVagasQuandoOTempoPassa() {
        val sim = AuraSim(AuraTipo.FAISCAS, AURA_MAX_PARTICLES, seed = 5)
        repeat(300) { sim.update(1f / 60f) }
        val vivas = sim.pool.aliveCount
        assertTrue(vivas > 0)
        // não há acúmulo: a população fica estável em vez de crescer sem limite
        repeat(600) { sim.update(1f / 60f) }
        assertTrue(sim.pool.aliveCount <= AURA_MAX_PARTICLES)
        for (i in 0 until sim.pool.capacity) {
            if (sim.pool.alive[i]) assertTrue(sim.pool.age[i] <= sim.pool.life[i])
        }
    }

    @Test
    fun humorTristeGeraMenosParticulasQueFeliz() {
        fun media(mood: MascotMood): Float {
            val sim = AuraSim(AuraTipo.CHAMA, AURA_MAX_PARTICLES, seed = 9)
            var soma = 0L
            repeat(600) {
                sim.update(1f / 60f, AuraDynamics.forMood(mood))
                if (it >= 300) soma += sim.pool.aliveCount
            }
            return soma / 300f
        }
        assertTrue(media(MascotMood.SAD) < media(MascotMood.HAPPY))
    }

    @Test
    fun estrelasMantemPopulacaoFixa() {
        val sim = AuraSim(AuraTipo.ESTRELAS, AURA_MAX_PARTICLES, seed = 2)
        repeat(600) { sim.update(1f / 60f) }
        assertEquals(10, sim.pool.aliveCount)
        val compacta = AuraSim(AuraTipo.ESTRELAS, 24, seed = 2)
        repeat(60) { compacta.update(1f / 60f) }
        assertTrue(compacta.pool.aliveCount in 3..10)
    }

    @Test
    fun raiosApareceme_somem() {
        val sim = AuraSim(AuraTipo.RAIOS, AURA_MAX_PARTICLES, seed = 4)
        var viuRaio = false
        var viuSemRaio = false
        repeat(60 * 10) {
            sim.update(1f / 60f)
            if (sim.activeBolts() > 0) viuRaio = true else viuSemRaio = true
        }
        assertTrue(viuRaio)
        assertTrue("raios devem ser esporádicos", viuSemRaio)
    }

    @Test
    fun settleCongelaRaioParaModoSemAnimacao() {
        val sim = AuraSim(AuraTipo.RAIOS, 24, seed = 4)
        sim.settle(AuraDynamics.forMood(MascotMood.NEUTRAL), freezeBolts = true)
        assertTrue(sim.activeBolts() > 0)
    }

    @Test
    fun pulsoDecai() {
        val sim = AuraSim(AuraTipo.BRILHO, 24)
        sim.triggerPulse(1f)
        assertTrue(sim.pulse > 0.9f)
        repeat(120) { sim.update(1f / 60f) }
        assertEquals(0f, sim.pulse, 1e-4f)
    }

    @Test
    fun semAlocacaoPorQuadroNaSimulacao() {
        // sanidade estrutural: nenhuma fila/lista cresce; capacidade fixa mesmo após muitos quadros
        val sim = AuraSim(AuraTipo.FUMACA, AURA_MAX_PARTICLES, seed = 8)
        repeat(60 * 60) { sim.update(1f / 60f) }
        assertEquals(AURA_MAX_PARTICLES, sim.pool.capacity)
        assertTrue(sim.pool.aliveCount <= AURA_MAX_PARTICLES)
    }
}
