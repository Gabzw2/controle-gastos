package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.random.Random

/*
 * Simulação das partículas da aura. Lógica pura (sem Android/Compose), sem alocação por quadro.
 *
 * Espaço da simulação: unidades de "raio da aura" (R = 1), origem no centro do corpo do mascote, Y para CIMA.
 * Os pés ficam em y = FEET_Y e a cabeça em y = HEAD_Y. A camada Compose converte para pixels.
 */

const val AURA_MAX_PARTICLES = 60
const val AURA_FEET_Y = -0.68f
const val AURA_HEAD_Y = 0.68f

/** Máximo de raios simultâneos e pontos por raio. */
const val AURA_MAX_BOLTS = 3
const val AURA_BOLT_POINTS = 8

/**
 * Pool fixo (structure-of-arrays) de partículas. [spawn] nunca passa de [capacity]: sem vaga livre, recicla a
 * partícula mais "velha" (maior age/life).
 */
class ParticlePool(capacity: Int = AURA_MAX_PARTICLES) {
    val capacity: Int = capacity.coerceIn(1, AURA_MAX_PARTICLES)

    val alive = BooleanArray(this.capacity)
    val x = FloatArray(this.capacity)
    val y = FloatArray(this.capacity)
    val vx = FloatArray(this.capacity)
    val vy = FloatArray(this.capacity)
    val age = FloatArray(this.capacity)
    val life = FloatArray(this.capacity)
    val size = FloatArray(this.capacity)

    /** Valor aleatório fixo 0..1 por partícula (fase de piscada, matiz do arco-íris, etc.). */
    val seed = FloatArray(this.capacity)

    var aliveCount = 0
        private set

    /** Quantas vezes [spawn] teve de reciclar uma partícula viva (para testes/diagnóstico). */
    var recycledCount = 0
        private set

    /** Reserva uma partícula (zerada, viva) e devolve seu índice. Sempre devolve um índice válido. */
    fun spawn(): Int {
        var idx = -1
        for (i in 0 until capacity) {
            if (!alive[i]) {
                idx = i
                break
            }
        }
        if (idx < 0) {
            var worst = -1f
            for (i in 0 until capacity) {
                val frac = age[i] / max(life[i], 1e-4f)
                if (frac > worst) {
                    worst = frac
                    idx = i
                }
            }
            recycledCount++
        } else {
            aliveCount++
        }
        alive[idx] = true
        x[idx] = 0f; y[idx] = 0f; vx[idx] = 0f; vy[idx] = 0f
        age[idx] = 0f; life[idx] = 1f; size[idx] = 0f; seed[idx] = 0f
        return idx
    }

    fun kill(i: Int) {
        if (i in 0 until capacity && alive[i]) {
            alive[i] = false
            aliveCount--
        }
    }

    fun clear() {
        for (i in 0 until capacity) alive[i] = false
        aliveCount = 0
    }
}

/**
 * Simulação de um tipo de aura. [update] avança o tempo; o desenho lê [pool] / bolts e usa [px], [py] e [envelope].
 * [capacity] <= [AURA_MAX_PARTICLES]; versões compactas (cartão do Resumo) usam menos partículas e taxa menor.
 */
class AuraSim(val tipo: AuraTipo, capacity: Int = AURA_MAX_PARTICLES, seed: Int = 1) {
    val pool = ParticlePool(capacity)
    private val rng = Random(seed)
    private val density = pool.capacity / AURA_MAX_PARTICLES.toFloat()

    /** Tempo (s) acumulado da simulação, já escalado pela velocidade. */
    var time = 0f
        private set

    /** Intensidade/velocidade atuais (suavizadas em direção aos alvos). */
    var intensity = 0.9f
        private set
    var speed = 1f
        private set
    private var targetIntensity = 0.9f
    private var targetSpeed = 1f

    /** Pulso atual (0 = nenhum; decai sozinho). */
    var pulse = 0f
        private set

    private var spawnAcc = 0f

    // ---- raios
    val boltPts = FloatArray(AURA_MAX_BOLTS * AURA_BOLT_POINTS * 2)
    val boltLife = FloatArray(AURA_MAX_BOLTS)
    val boltMax = FloatArray(AURA_MAX_BOLTS)
    private val boltAge = FloatArray(AURA_MAX_BOLTS)
    private val boltStep = IntArray(AURA_MAX_BOLTS)
    private val boltEnd = FloatArray(AURA_MAX_BOLTS * 4) // x0,y0,x1,y1
    private var boltTimer = 0.4f

    fun setTargets(dyn: AuraDynamics) {
        targetIntensity = dyn.intensity
        targetSpeed = dyn.speed
    }

    /** Dispara um pulso (clarão + crescimento) de força [strength]. */
    fun triggerPulse(strength: Float) {
        pulse = max(pulse, strength.coerceIn(0f, 1.5f))
        if (tipo == AuraTipo.RAIOS) spawnBolt()
        if (tipo == AuraTipo.FAISCAS || tipo == AuraTipo.CHAMA) burst((6 * density).toInt().coerceAtLeast(2))
    }

    fun update(dtRaw: Float, dyn: AuraDynamics) {
        setTargets(dyn)
        update(dtRaw)
    }

    fun update(dtRaw: Float) {
        val dtReal = dtRaw.coerceIn(0f, 0.05f)
        val k = min(1f, dtReal * 2.5f)
        intensity += (targetIntensity - intensity) * k
        speed += (targetSpeed - speed) * k
        val dt = dtReal * speed
        time += dt
        pulse = max(0f, pulse - dtReal * 1.7f)
        if (dt <= 0f) return

        when (tipo) {
            AuraTipo.NENHUMA, AuraTipo.BRILHO -> return
            AuraTipo.RAIOS -> {
                updateBolts(dt)
                return
            }
            AuraTipo.ESTRELAS -> ensureStars()
            else -> {
                spawnAcc += spawnRate() * intensity * density * dt
                var guard = 0
                while (spawnAcc >= 1f && guard++ < 8) {
                    spawnAcc -= 1f
                    spawnOne()
                }
                if (spawnAcc > 4f) spawnAcc = 0f
            }
        }
        integrate(dt)
    }

    /** Para o modo "sem animações": aquece a simulação e deixa um quadro estático bonito. */
    fun settle(dyn: AuraDynamics, freezeBolts: Boolean = true) {
        setTargets(dyn)
        intensity = targetIntensity
        speed = targetSpeed
        pulse = 0f
        repeat(90) { update(1f / 30f) }
        if (tipo == AuraTipo.RAIOS && freezeBolts) {
            spawnBolt()
            for (b in 0 until AURA_MAX_BOLTS) if (boltLife[b] > 0f) boltLife[b] = 1e9f
        }
    }

    // ------------------------------------------------------------- geometria / envelope (para desenhar)

    /** Posição X (unidades de raio) da partícula [i]. */
    fun px(i: Int): Float = when (tipo) {
        AuraTipo.ESTRELAS -> cos(pool.x[i]) * (0.72f + 0.18f * pool.seed[i])
        AuraTipo.FUMACA -> cos(pool.x[i]) * smokeRadius(i)
        AuraTipo.BOLHAS -> pool.x[i] + sin(pool.age[i] * 2.4f + pool.seed[i] * TAU) * 0.05f
        else -> pool.x[i]
    }

    /** Posição Y (unidades de raio, para CIMA) da partícula [i]. */
    fun py(i: Int): Float = when (tipo) {
        AuraTipo.ESTRELAS -> sin(pool.x[i]) * 0.26f + pool.y[i]
        else -> pool.y[i]
    }

    /** Profundidade -1..1 (estrelas: >0 = à frente), para variar tamanho. */
    fun depth(i: Int): Float = if (tipo == AuraTipo.ESTRELAS) sin(pool.x[i]) else 0f

    /** Raio (unidades) da espiral de fumaça. */
    fun smokeRadius(i: Int): Float {
        val t = pool.age[i] / max(pool.life[i], 1e-4f)
        return 0.28f + 0.5f * t
    }

    /** Envelope de opacidade 0..1 (entra suave, sai suave) da partícula [i]. */
    fun envelope(i: Int): Float {
        if (tipo == AuraTipo.ESTRELAS) return 1f
        val t = (pool.age[i] / max(pool.life[i], 1e-4f)).coerceIn(0f, 1f)
        val fin = smooth(t / 0.15f)
        val fout = 1f - smooth((t - 0.55f) / 0.45f)
        return fin * fout
    }

    // ------------------------------------------------------------- interno

    private fun spawnRate(): Float = when (tipo) {
        AuraTipo.CHAMA -> 34f
        AuraTipo.FAISCAS -> 22f
        AuraTipo.BOLHAS -> 6f
        AuraTipo.FUMACA -> 9f
        else -> 0f
    }

    private fun burst(n: Int) {
        repeat(n) { spawnOne() }
    }

    private fun spawnOne() {
        val p = pool
        val i = p.spawn()
        p.seed[i] = rng.nextFloat()
        when (tipo) {
            AuraTipo.CHAMA -> {
                p.x[i] = (rng.nextFloat() + rng.nextFloat() - 1f) * 0.5f
                p.y[i] = AURA_FEET_Y + 0.04f
                p.vy[i] = 0.55f + rng.nextFloat() * 0.5f
                p.life[i] = 0.9f + rng.nextFloat() * 0.7f
                p.size[i] = 0.14f + rng.nextFloat() * 0.13f
            }
            AuraTipo.FAISCAS -> {
                p.x[i] = (rng.nextFloat() + rng.nextFloat() + rng.nextFloat() - 1.5f) * 0.9f
                p.y[i] = -0.55f + rng.nextFloat() * 0.8f
                p.vx[i] = (rng.nextFloat() - 0.5f) * 0.12f
                p.vy[i] = 0.25f + rng.nextFloat() * 0.45f
                p.life[i] = 0.8f + rng.nextFloat() * 1.0f
                p.size[i] = 0.018f + rng.nextFloat() * 0.024f
            }
            AuraTipo.BOLHAS -> {
                p.x[i] = (rng.nextFloat() + rng.nextFloat() - 1f) * 0.62f
                p.y[i] = AURA_FEET_Y + rng.nextFloat() * 0.25f
                p.vy[i] = 0.25f + rng.nextFloat() * 0.25f
                p.life[i] = 2.0f + rng.nextFloat() * 1.2f
                p.size[i] = 0.05f + rng.nextFloat() * 0.09f
            }
            AuraTipo.FUMACA -> {
                p.x[i] = rng.nextFloat() * TAU // ângulo da espiral
                p.y[i] = AURA_FEET_Y + rng.nextFloat() * 0.2f
                p.vx[i] = (0.9f + rng.nextFloat() * 0.7f) // velocidade angular (rad/s)
                p.vy[i] = 0.22f + rng.nextFloat() * 0.18f
                p.life[i] = 2.2f + rng.nextFloat() * 1.0f
                p.size[i] = 0.22f + rng.nextFloat() * 0.12f
            }
            else -> p.kill(i)
        }
    }

    private fun ensureStars() {
        val target = (10 * density + 0.5f).toInt().coerceIn(3, pool.capacity)
        while (pool.aliveCount < target) {
            val i = pool.spawn()
            pool.seed[i] = rng.nextFloat()
            pool.x[i] = rng.nextFloat() * TAU // ângulo na órbita
            pool.vx[i] = (0.8f + rng.nextFloat() * 0.8f) * (if (rng.nextBoolean()) 1f else -1f)
            pool.y[i] = (rng.nextFloat() - 0.3f) * 0.5f // deslocamento vertical da órbita
            pool.life[i] = 1e9f
            pool.size[i] = 0.05f + rng.nextFloat() * 0.04f
        }
    }

    private fun integrate(dt: Float) {
        val p = pool
        for (i in 0 until p.capacity) {
            if (!p.alive[i]) continue
            p.age[i] += dt
            if (p.age[i] >= p.life[i]) {
                p.kill(i)
                continue
            }
            when (tipo) {
                AuraTipo.CHAMA -> {
                    p.vx[i] = cos(p.age[i] * 6f + p.seed[i] * TAU) * 0.18f
                    p.x[i] += p.vx[i] * dt
                    p.x[i] *= (1f - 0.55f * dt)
                    p.y[i] += p.vy[i] * dt
                }
                AuraTipo.FAISCAS -> {
                    p.x[i] += p.vx[i] * dt
                    p.y[i] += p.vy[i] * dt
                }
                AuraTipo.BOLHAS -> p.y[i] += p.vy[i] * dt
                AuraTipo.FUMACA -> {
                    p.x[i] += p.vx[i] * dt
                    p.y[i] += p.vy[i] * dt
                }
                AuraTipo.ESTRELAS -> p.x[i] += p.vx[i] * dt
                else -> {}
            }
        }
    }

    // ---- raios

    private fun updateBolts(dt: Float) {
        boltTimer -= dt
        if (boltTimer <= 0f) {
            spawnBolt()
            boltTimer = (0.5f + rng.nextFloat() * 0.9f) / max(0.3f, intensity)
        }
        for (b in 0 until AURA_MAX_BOLTS) {
            if (boltLife[b] <= 0f) continue
            boltLife[b] -= dt
            boltAge[b] += dt
            val step = (boltAge[b] / 0.05f).toInt()
            if (step != boltStep[b] && boltLife[b] > 0f) {
                boltStep[b] = step
                buildBolt(b)
            }
        }
    }

    /** Cria um raio num slot livre (ou sobrescreve o mais antigo). */
    fun spawnBolt() {
        var slot = -1
        for (b in 0 until AURA_MAX_BOLTS) if (boltLife[b] <= 0f) { slot = b; break }
        if (slot < 0) {
            var oldest = -1f
            for (b in 0 until AURA_MAX_BOLTS) if (boltAge[b] > oldest) { oldest = boltAge[b]; slot = b }
        }
        val th = rng.nextFloat() * TAU
        val e = slot * 4
        boltEnd[e] = cos(th) * 1.0f
        boltEnd[e + 1] = sin(th) * 0.85f
        boltEnd[e + 2] = cos(th) * 0.38f
        boltEnd[e + 3] = sin(th) * 0.34f
        boltMax[slot] = 0.18f + rng.nextFloat() * 0.12f
        boltLife[slot] = boltMax[slot]
        boltAge[slot] = 0f
        boltStep[slot] = 0
        buildBolt(slot)
    }

    private fun buildBolt(b: Int) {
        val e = b * 4
        val x0 = boltEnd[e]; val y0 = boltEnd[e + 1]; val x1 = boltEnd[e + 2]; val y1 = boltEnd[e + 3]
        val dx = x1 - x0
        val dy = y1 - y0
        val len = max(1e-3f, kotlin.math.sqrt(dx * dx + dy * dy))
        val nx = -dy / len
        val ny = dx / len
        val base = b * AURA_BOLT_POINTS * 2
        for (k in 0 until AURA_BOLT_POINTS) {
            val f = k / (AURA_BOLT_POINTS - 1f)
            val edge = if (k == 0 || k == AURA_BOLT_POINTS - 1) 0f else 1f
            val j = (rng.nextFloat() - 0.5f) * 0.2f * edge
            boltPts[base + k * 2] = x0 + dx * f + nx * j
            boltPts[base + k * 2 + 1] = y0 + dy * f + ny * j
        }
    }

    /** Número de raios visíveis agora. */
    fun activeBolts(): Int {
        var n = 0
        for (b in 0 until AURA_MAX_BOLTS) if (boltLife[b] > 0f) n++
        return n
    }

    private fun smooth(x: Float): Float {
        val t = x.coerceIn(0f, 1f)
        return t * t * (3f - 2f * t)
    }

    companion object {
        const val TAU = (2.0 * PI).toFloat()
    }
}
