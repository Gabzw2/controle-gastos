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
        assertEquals("LUZ:DOURADO", MascotAura(AuraTipo.LUZ, AuraCor.DOURADO).serialize())
        assertEquals("TROVAO:ARCO_IRIS", MascotAura(AuraTipo.TROVAO, AuraCor.ARCO_IRIS).serialize())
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
        assertEquals(MascotAura(AuraTipo.FOGO, AuraCor.AZUL), MascotAura.parse(" fogo : Azul "))
        assertEquals(MascotAura(AuraTipo.LUZ, AuraCor.DOURADO), MascotAura.parse("Luz:Dourado"))
    }

    @Test
    fun valorInvalidoVoltaAoPadrao() {
        val padrao = MascotAura(AuraTipo.LUZ, AuraCor.DOURADO)
        assertEquals(padrao, MascotAura.DEFAULT)
        listOf(null, "", "   ", "LUZ", "LUZ:", ":DOURADO", "XYZ:DOURADO", "FOGO:INEXISTENTE", "A:B:C", "FOGO;AZUL")
            .forEach { assertEquals("para '$it'", padrao, MascotAura.parse(it)) }
    }

    @Test
    fun nomesAntigosMigram() {
        val mapa = mapOf(
            "CHAMA" to AuraTipo.FOGO, "RAIOS" to AuraTipo.TROVAO, "BOLHAS" to AuraTipo.GELO,
            "BRILHO" to AuraTipo.LUZ, "FUMACA" to AuraTipo.TREVAS, "FAISCAS" to AuraTipo.VENTO,
            "ESTRELAS" to AuraTipo.COSMICO,
        )
        for ((antigo, novo) in mapa) {
            assertEquals(novo, AuraTipo.fromName(antigo))
            assertEquals(novo, AuraTipo.fromName(" ${antigo.lowercase()} "))
            assertEquals(MascotAura(novo, AuraCor.ROXO), MascotAura.parse("$antigo:ROXO"))
        }
        for (t in AuraTipo.entries) assertEquals(t, AuraTipo.fromName(t.name))
        assertEquals(null, AuraTipo.fromName("XYZ"))
        assertEquals(null, AuraTipo.fromName(null))
        assertEquals(9, AuraTipo.entries.size)
        assertEquals(AuraTipo.DRACONICA, AuraTipo.fromName("draconica"))
        assertEquals(13, AuraCor.entries.size)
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
            for (cap in listOf(AURA_MAX_PARTICLES, AURA_COMPACT_PARTICLES)) {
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
                if (tipo != AuraTipo.NENHUMA && tipo != AuraTipo.TROVAO) {
                    assertTrue("$tipo deveria ter partículas", maxAlive > 0)
                }
            }
        }
    }

    @Test
    fun orcamentoCompactoEMenorQueOCheio() {
        assertTrue(AURA_COMPACT_PARTICLES < AURA_MAX_PARTICLES)
        for (tipo in AuraTipo.entries.filter { it != AuraTipo.NENHUMA }) {
            fun media(cap: Int): Float {
                val sim = AuraSim(tipo, cap, seed = 11)
                var soma = 0L
                repeat(600) { sim.update(1f / 60f, AuraDynamics.forMood(MascotMood.NEUTRAL)); if (it >= 300) soma += sim.pool.aliveCount }
                return soma / 300f
            }
            assertTrue("$tipo", media(AURA_COMPACT_PARTICLES) <= media(AURA_MAX_PARTICLES) + 0.01f)
        }
    }

    @Test
    fun humorTristeGeraMenosParticulasQueFeliz() {
        fun media(mood: MascotMood): Float {
            val sim = AuraSim(AuraTipo.FOGO, AURA_MAX_PARTICLES, seed = 9)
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
    fun raiosAparecemESomem() {
        for (tipo in listOf(AuraTipo.TROVAO, AuraTipo.TREVAS)) {
            val sim = AuraSim(tipo, AURA_MAX_PARTICLES, seed = 4)
            var viuRaio = false
            var viuSemRaio = false
            repeat(60 * 12) {
                sim.update(1f / 60f)
                if (sim.activeBolts() > 0) viuRaio = true else viuSemRaio = true
            }
            assertTrue("$tipo", viuRaio)
            assertTrue("$tipo: raios devem ser esporádicos", viuSemRaio)
        }
    }

    @Test
    fun settleCongelaRaioParaModoSemAnimacao() {
        val sim = AuraSim(AuraTipo.TROVAO, AURA_COMPACT_PARTICLES, seed = 4)
        sim.settle(AuraDynamics.forMood(MascotMood.NEUTRAL), freezeBolts = true)
        assertTrue(sim.activeBolts() > 0)
    }

    @Test
    fun pulsoDecai() {
        val sim = AuraSim(AuraTipo.LUZ, AURA_COMPACT_PARTICLES)
        sim.triggerPulse(1f)
        assertTrue(sim.pulse > 0.9f)
        repeat(120) { sim.update(1f / 60f) }
        assertEquals(0f, sim.pulse, 1e-4f)
    }

    // ------------------------------------------------------------- estabilidade e cores

    private fun finito(v: Float) = !v.isNaN() && !v.isInfinite()

    @Test
    fun update60sSimuladosSemNaNParaTodosOsTipos() {
        for (tipo in AuraTipo.entries) for (compact in listOf(false, true)) {
            val sim = AuraSim(tipo, if (compact) AURA_COMPACT_PARTICLES else AURA_MAX_PARTICLES, seed = 21)
            var k = 0
            for (mood in MascotMood.entries) {
                repeat(60 * 15) { f ->
                    if (f % 130 == 0) sim.triggerPulse(0.6f)
                    sim.update(if (f % 211 == 0) 0.2f else 1f / 60f, AuraDynamics.forMood(mood))
                    k++
                }
                assertTrue("$tipo time", finito(sim.time) && finito(sim.intensity) && finito(sim.pulse) && finito(sim.flash))
                for (i in 0 until sim.pool.capacity) if (sim.pool.alive[i]) {
                    val p = sim.pool
                    assertTrue("$tipo p$i", finito(p.x[i]) && finito(p.y[i]) && finito(p.z[i]) && finito(sim.envelope(i)))
                    assertTrue(sim.envelope(i) in 0f..1f)
                }
                for (b in 0 until AURA_MAX_BOLTS) if (sim.boltLife[b] > 0f) {
                    for (q in 0 until sim.boltN[b] * 4) assertTrue(finito(sim.boltSeg[b * AURA_BOLT_SEGMENTS * 4 + q]))
                }
            }
            assertTrue(k >= 3600)
        }
    }

    @Test
    fun updateIgnoraDtInvalido() {
        val sim = AuraSim(AuraTipo.FOGO)
        sim.update(Float.NaN); sim.update(Float.POSITIVE_INFINITY); sim.update(-1f)
        assertTrue(finito(sim.time))
        val fx = AuraFx(MascotAura(AuraTipo.VENTO, AuraCor.AZUL), compact = false, reducedMotion = false)
        fx.update(Float.NaN, Float.NaN)
        assertEquals(0f, fx.liftPx, 0f)
    }

    @Test
    fun todasAsCombinacoesTipoXCorGeramCoresValidas() {
        for (tipo in AuraTipo.entries) for (cor in AuraCor.entries) {
            val fx = AuraFx(MascotAura(tipo, cor), compact = false, reducedMotion = false, seed = 2)
            repeat(120) { fx.update(1f / 60f, 0f) }
            val rim = fx.rimColor
            if (tipo == AuraTipo.NENHUMA) {
                assertEquals(0f, rim.alpha, 0f)
            } else {
                assertTrue("$tipo/$cor alfa=${rim.alpha}", rim.alpha in 0f..0.9f + 1e-4f)
                assertTrue(finito(rim.red) && finito(rim.green) && finito(rim.blue))
            }
            for (tone in 0 until AuraPalette.TONES) for (ph in listOf(0f, 0.37f)) {
                val c = AuraPalette.argb(cor, tone, fx.time, ph)
                assertEquals("$cor tom $tone", 0xFF, c ushr 24)
            }
        }
    }

    @Test
    fun paletaTemRampaDoEscuroAoClaro() {
        fun lum(x: Int) = AuraColors.red(x) * 3 + AuraColors.green(x) * 6 + AuraColors.blue(x)
        for (cor in AuraCor.entries.filter { !it.dark }) {
            val o = lum(AuraPalette.argb(cor, AuraPalette.OUTLINE))
            val m = lum(AuraPalette.argb(cor, AuraPalette.MAIN))
            val h = lum(AuraPalette.argb(cor, AuraPalette.HOT))
            assertTrue("$cor contorno mais escuro que o corpo", o < m)
            assertTrue("$cor brilho >= corpo", h >= m)
        }
        // Preto: corpo escuro, contorno claro
        val p = AuraCor.PRETO
        assertTrue(lum(AuraPalette.argb(p, AuraPalette.MAIN)) < lum(AuraPalette.argb(p, AuraPalette.OUTLINE)))
    }

    @Test
    fun arcoIrisGiraAPaletaComOTempo() {
        val a = AuraPalette.argb(AuraCor.ARCO_IRIS, AuraPalette.MAIN, 0f)
        val b = AuraPalette.argb(AuraCor.ARCO_IRIS, AuraPalette.MAIN, AuraColors.RAINBOW_PERIOD_S / 2f)
        assertTrue(AuraColors.distance(a, b) > 150)
    }

    @Test
    fun trocarTipoEmTempoRealReiniciaASimulacaoETrocarCorNao() {
        val fx = AuraFx(MascotAura(AuraTipo.FOGO, AuraCor.VERMELHO), compact = true, reducedMotion = false)
        val sim1 = fx.sim
        fx.aura = MascotAura(AuraTipo.FOGO, AuraCor.AZUL)
        assertTrue(sim1 === fx.sim)
        fx.aura = MascotAura(AuraTipo.GELO, AuraCor.AZUL)
        assertTrue(sim1 !== fx.sim)
        assertEquals(AuraTipo.GELO, fx.sim.tipo)
        fx.aura = MascotAura(AuraTipo.NENHUMA, AuraCor.AZUL)
        assertEquals(0f, fx.rimColor.alpha, 0f)
    }

    @Test
    fun reducedMotionFicaEstaticoEDiscreto() {
        val fx = AuraFx(MascotAura(AuraTipo.TROVAO, AuraCor.AZUL), compact = true, reducedMotion = true)
        val t0 = fx.time
        val rim0 = fx.rimColor
        repeat(200) { fx.update(1f / 60f, 0f); fx.pulse(1f) }
        assertEquals(t0, fx.time, 0f)
        assertEquals(rim0, fx.rimColor)
        assertTrue(fx.rimColor.alpha < 0.5f)
    }

    @Test
    fun semAlocacaoPorQuadroNaSimulacao() {
        val sim = AuraSim(AuraTipo.TREVAS, AURA_MAX_PARTICLES, seed = 8)
        repeat(60 * 60) { sim.update(1f / 60f) }
        assertEquals(AURA_MAX_PARTICLES, sim.pool.capacity)
        assertTrue(sim.pool.aliveCount <= AURA_MAX_PARTICLES)
    }
}
