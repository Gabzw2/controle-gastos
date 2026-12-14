package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.random.Random

/*
 * Simulação das auras. Lógica pura (sem Android/Compose), sem alocação por quadro.
 *
 * Espaço da simulação: "alturas de corpo" (B = 1 é a altura visual do mascote), origem nos PÉS (x = 0 centro,
 * y = 0 chão) e Y para CIMA. [z] vai de -1 (atrás do sprite) a +1 (na frente). A camada de desenho converte para
 * células da grade de "pixel de arte".
 *
 * Só o que precisa de estado (partículas e raios) mora aqui; o resto (chamas, cristais, asas, feixes, círculos
 * mágicos...) é função do tempo em [AuraSim.time] e é calculado no desenho.
 */

/** Teto de partículas (versão cheia). A versão compacta usa ~metade (ver [AuraSim.density]). */
const val AURA_MAX_PARTICLES = 64

/** Capacidade usada no card compacto (120 dp). */
const val AURA_COMPACT_PARTICLES = 28

/** Máximo de raios simultâneos, segmentos por raio e quadros de "crepitar" por segundo. */
const val AURA_MAX_BOLTS = 3
const val AURA_BOLT_SEGMENTS = 30

/**
 * Pool fixo (structure-of-arrays) de partículas. [spawn] nunca passa de [capacity]: sem vaga livre, recicla a
 * partícula mais "velha" (maior age/life).
 */
class ParticlePool(capacity: Int = AURA_MAX_PARTICLES) {
    val capacity: Int = capacity.coerceIn(1, AURA_MAX_PARTICLES)

    val alive = BooleanArray(this.capacity)

    /** Posição em alturas de corpo (x lateral, y para cima a partir do chão, z profundidade -1..1). */
    val x = FloatArray(this.capacity)
    val y = FloatArray(this.capacity)
    val z = FloatArray(this.capacity)
    val vx = FloatArray(this.capacity)
    val vy = FloatArray(this.capacity)
    val age = FloatArray(this.capacity)
    val life = FloatArray(this.capacity)

    /** Tamanho "lógico" (depende do tipo; ex.: 0 = pequeno, 1 = grande). */
    val size = FloatArray(this.capacity)

    /** Valor aleatório fixo 0..1 por partícula (fase de piscada, matiz do arco-íris, forma...). */
    val seed = FloatArray(this.capacity)

    /** Ângulo, raio e velocidade angular para trajetórias em espiral/órbita. */
    val a = FloatArray(this.capacity)
    val r = FloatArray(this.capacity)
    val w = FloatArray(this.capacity)

    /** Subtipo da partícula dentro do elemento (0, 1...). */
    val kind = IntArray(this.capacity)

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
        x[idx] = 0f; y[idx] = 0f; z[idx] = 0f; vx[idx] = 0f; vy[idx] = 0f
        age[idx] = 0f; life[idx] = 1f; size[idx] = 0f; seed[idx] = 0f
        a[idx] = 0f; r[idx] = 0f; w[idx] = 0f; kind[idx] = 0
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
 * Simulação de uma aura. [update] avança o tempo; o desenho lê [pool], os raios e as variáveis de tempo.
 * [capacity] <= [AURA_MAX_PARTICLES]; versões compactas usam menos partículas e taxa menor.
 */
class AuraSim(val tipo: AuraTipo, capacity: Int = AURA_MAX_PARTICLES, seed: Int = 1) {
    val pool = ParticlePool(capacity)
    private val rng = Random(seed)

    /** Fração do orçamento cheio (0..1): escala as taxas de nascimento e os extras do desenho. */
    val density = pool.capacity / AURA_MAX_PARTICLES.toFloat()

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

    /** Clarão curto (raio / trovão / evento), 0..1, decai rápido. */
    var flash = 0f
        private set

    private val acc = FloatArray(3)

    // ---- raios (TROVAO e TREVAS)
    /** Segmentos: x0, y0, x1, y1 (alturas de corpo). */
    val boltSeg = FloatArray(AURA_MAX_BOLTS * AURA_BOLT_SEGMENTS * 4)

    /** Nível de cada segmento: 0 = tronco, 1 = ramo. */
    val boltLvl = IntArray(AURA_MAX_BOLTS * AURA_BOLT_SEGMENTS)
    val boltN = IntArray(AURA_MAX_BOLTS)
    val boltLife = FloatArray(AURA_MAX_BOLTS)
    val boltMax = FloatArray(AURA_MAX_BOLTS)

    /** z do raio: > 0 desenha na frente do sprite, <= 0 atrás. */
    val boltZ = FloatArray(AURA_MAX_BOLTS)
    private val boltAge = FloatArray(AURA_MAX_BOLTS)
    private val boltStep = IntArray(AURA_MAX_BOLTS)
    private val boltEnd = FloatArray(AURA_MAX_BOLTS * 4) // x0,y0,x1,y1
    private val boltArc = BooleanArray(AURA_MAX_BOLTS)
    private var boltTimer = 0.5f
    private val tmp = FloatArray(2 * 9)

    fun setTargets(dyn: AuraDynamics) {
        targetIntensity = dyn.intensity
        targetSpeed = dyn.speed
    }

    /** Dispara um pulso (clarão + crescimento + rajada) de força [strength]. */
    fun triggerPulse(strength: Float) {
        val s = strength.coerceIn(0f, 1.5f)
        pulse = max(pulse, s)
        when (tipo) {
            AuraTipo.TROVAO, AuraTipo.TREVAS, AuraTipo.DRACONICA -> spawnBolt()
            AuraTipo.NENHUMA -> {}
            AuraTipo.COSMICO -> { spawnShooting(); spawnShooting() }
            else -> burst(max(3, (9 * density * s).toInt()))
        }
        flash = max(flash, min(1f, s * 0.7f))
    }

    fun update(dtRaw: Float, dyn: AuraDynamics) {
        setTargets(dyn)
        update(dtRaw)
    }

    fun update(dtRaw: Float) {
        val dtReal = if (dtRaw.isFinite()) dtRaw.coerceIn(0f, 0.05f) else 0f
        val k = min(1f, dtReal * 2.5f)
        intensity += (targetIntensity - intensity) * k
        speed += (targetSpeed - speed) * k
        val dt = dtReal * speed
        time += dt
        pulse = max(0f, pulse - dtReal * 1.5f)
        flash = max(0f, flash - dtReal * 5f)
        if (dt <= 0f || tipo == AuraTipo.NENHUMA) return

        // nascimentos por tipo (taxas por segundo à intensidade 1 e densidade cheia)
        spawnKind(0, rate0(), dt)
        spawnKind(1, rate1(), dt)
        if (tipo == AuraTipo.COSMICO) ensureStars()
        if (tipo == AuraTipo.TROVAO || tipo == AuraTipo.TREVAS || tipo == AuraTipo.DRACONICA) updateBolts(dt)
        integrate(dt)
    }

    /** Leva intensidade/velocidade direto aos alvos (sem suavização). */
    fun snapToTargets() {
        intensity = targetIntensity
        speed = targetSpeed
    }

    /** Para o modo "sem animações": aquece a simulação e deixa um quadro estático bonito. */
    fun settle(dyn: AuraDynamics, freezeBolts: Boolean = true) {
        setTargets(dyn)
        intensity = targetIntensity
        speed = targetSpeed
        pulse = 0f
        flash = 0f
        repeat(120) { update(1f / 30f) }
        pulse = 0f
        flash = 0f
        if ((tipo == AuraTipo.TROVAO || tipo == AuraTipo.TREVAS || tipo == AuraTipo.DRACONICA) && freezeBolts) {
            for (b in 0 until AURA_MAX_BOLTS) boltLife[b] = 0f
            spawnBolt()
            for (b in 0 until AURA_MAX_BOLTS) if (boltLife[b] > 0f) boltLife[b] = 1e9f
            flash = 0f
        }
    }

    // ------------------------------------------------------------- envelopes (para desenhar)

    /** Envelope de opacidade 0..1 (entra suave, sai suave) da partícula [i]. */
    fun envelope(i: Int): Float {
        if (pool.life[i] > 1e8f) return 1f
        val t = (pool.age[i] / max(pool.life[i], 1e-4f)).coerceIn(0f, 1f)
        val fin = smooth(t / 0.12f)
        val fout = 1f - smooth((t - 0.6f) / 0.4f)
        return fin * fout
    }

    /** Fração de vida 0..1 da partícula [i] (0 = nasceu, 1 = vai morrer). */
    fun lifeFrac(i: Int): Float =
        if (pool.life[i] > 1e8f) 0f else (pool.age[i] / max(pool.life[i], 1e-4f)).coerceIn(0f, 1f)

    // ------------------------------------------------------------- interno

    private fun rate0(): Float = when (tipo) {
        AuraTipo.FOGO -> 17f // brasas
        AuraTipo.TROVAO -> 13f // faíscas curtas
        AuraTipo.GELO -> 7.5f // flocos
        AuraTipo.LUZ -> 2.6f // penas
        AuraTipo.TREVAS -> 4.5f // fumaça
        AuraTipo.VENTO -> 8.5f // folhas
        AuraTipo.COSMICO -> 0f // estrelas fixas (ensureStars)
        AuraTipo.DRACONICA -> 15f // brasas sombrias
        AuraTipo.NENHUMA -> 0f
    }

    private fun rate1(): Float = when (tipo) {
        AuraTipo.GELO -> 6f // poeira de gelo
        AuraTipo.LUZ -> 9f // brilhos
        AuraTipo.TREVAS -> 9f // motes sugados pelo vórtice
        AuraTipo.COSMICO -> 0.5f // estrelas cadentes
        AuraTipo.DRACONICA -> 7f // fragmentos e faíscas ciano
        else -> 0f
    }

    private fun spawnKind(kind: Int, rate: Float, dt: Float) {
        if (rate <= 0f) return
        acc[kind] += rate * intensity * density * dt
        var guard = 0
        while (acc[kind] >= 1f && guard++ < 6) {
            acc[kind] -= 1f
            spawnOne(kind)
        }
        if (acc[kind] > 3f) acc[kind] = 0f
    }

    private fun burst(n: Int) {
        repeat(n) { spawnOne(0) }
    }

    private fun spawnShooting() = spawnOne(1)

    private fun rnd() = rng.nextFloat()
    private fun rnd(a: Float, b: Float) = a + rng.nextFloat() * (b - a)
    private fun sign() = if (rng.nextBoolean()) 1f else -1f
    private fun gauss() = (rng.nextFloat() + rng.nextFloat() + rng.nextFloat() - 1.5f) * 0.667f // ~ -1..1

    private fun spawnOne(kind: Int) {
        val p = pool
        val i = p.spawn()
        p.seed[i] = rnd()
        p.kind[i] = kind
        p.z[i] = if (rnd() < 0.42f) rnd(0.15f, 1f) else -rnd(0.15f, 1f) // profundidade contínua
        when (tipo) {
            AuraTipo.FOGO -> {
                p.x[i] = gauss() * 0.42f
                p.y[i] = rnd(0.02f, 0.35f)
                p.vy[i] = rnd(0.28f, 0.62f)
                p.vx[i] = gauss() * 0.05f
                p.life[i] = rnd(1.2f, 2.3f)
                p.size[i] = if (rnd() < 0.28f) 1f else 0f
            }
            AuraTipo.TROVAO -> {
                val th = rnd() * TAU
                p.x[i] = cos(th) * rnd(0.35f, 0.62f)
                p.y[i] = 0.38f + sin(th) * rnd(0.3f, 0.55f)
                p.vx[i] = gauss() * 0.5f
                p.vy[i] = gauss() * 0.5f
                p.life[i] = rnd(0.16f, 0.42f)
                p.size[i] = if (rnd() < 0.3f) 1f else 0f
            }
            AuraTipo.GELO -> if (kind == 0) {
                p.x[i] = gauss() * 0.85f
                p.y[i] = rnd(1.05f, 1.3f)
                p.vy[i] = -rnd(0.13f, 0.25f)
                p.vx[i] = gauss() * 0.03f
                p.life[i] = rnd(5.0f, 7.0f)
                p.size[i] = if (rnd() < 0.45f) 1f else 0f
            } else {
                p.x[i] = gauss() * 0.6f
                p.y[i] = rnd(0.0f, 0.12f)
                p.vy[i] = rnd(0.08f, 0.2f)
                p.life[i] = rnd(1.5f, 2.6f)
            }
            AuraTipo.LUZ -> if (kind == 0) {
                p.x[i] = gauss() * 0.55f
                p.y[i] = rnd(1.0f, 1.2f)
                p.vy[i] = -rnd(0.07f, 0.14f)
                p.life[i] = rnd(6.0f, 8.0f)
                p.size[i] = rnd()
            } else {
                val th = rnd() * TAU
                p.x[i] = cos(th) * rnd(0.3f, 0.75f)
                p.y[i] = 0.4f + sin(th) * rnd(0.3f, 0.6f)
                p.vy[i] = rnd(0.04f, 0.14f)
                p.life[i] = rnd(0.9f, 1.7f)
                p.size[i] = if (rnd() < 0.3f) 1f else 0f
            }
            AuraTipo.TREVAS -> if (kind == 0) {
                p.a[i] = rnd() * TAU
                p.r[i] = 0.18f
                p.w[i] = rnd(1.0f, 1.7f)
                p.y[i] = rnd(0.0f, 0.15f)
                p.vy[i] = rnd(0.2f, 0.34f)
                p.life[i] = rnd(2.6f, 3.6f)
                p.size[i] = rnd()
            } else {
                p.a[i] = rnd() * TAU
                p.r[i] = rnd(0.8f, 1.0f)
                p.w[i] = rnd(2.0f, 3.2f)
                p.y[i] = rnd(0.05f, 1.0f)
                p.vy[i] = rnd(0.02f, 0.14f)
                p.life[i] = rnd(1.1f, 1.8f)
                p.size[i] = if (rnd() < 0.35f) 1f else 0f
            }
            AuraTipo.VENTO -> {
                p.a[i] = rnd() * TAU
                p.r[i] = rnd(0.5f, 0.78f)
                p.w[i] = rnd(1.8f, 3.0f)
                p.y[i] = rnd(0.0f, 0.25f)
                p.vy[i] = rnd(0.3f, 0.5f)
                p.life[i] = rnd(2.6f, 3.8f)
                p.size[i] = if (rnd() < 0.4f) 1f else 0f
            }
            AuraTipo.COSMICO -> if (kind == 1) {
                val left = rnd() < 0.5f
                p.x[i] = if (left) -1.05f else 1.05f
                p.y[i] = rnd(0.9f, 1.35f)
                p.vx[i] = if (left) rnd(1.1f, 1.6f) else -rnd(1.1f, 1.6f)
                p.vy[i] = -rnd(0.5f, 0.85f)
                p.life[i] = rnd(0.7f, 1.1f)
            } else {
                p.kill(i)
            }
            AuraTipo.DRACONICA -> if (kind == 0) {
                p.x[i] = gauss() * 0.46f
                p.y[i] = rnd(0.0f, 0.45f)
                p.vy[i] = rnd(0.22f, 0.55f)
                p.vx[i] = gauss() * 0.06f
                p.life[i] = rnd(1.5f, 2.8f)
                p.size[i] = if (rnd() < 0.3f) 1f else 0f
            } else {
                val th = rnd() * TAU
                p.x[i] = cos(th) * rnd(0.3f, 0.62f)
                p.y[i] = 0.42f + sin(th) * rnd(0.25f, 0.55f)
                p.vx[i] = gauss() * 0.55f
                p.vy[i] = rnd(-0.1f, 0.45f)
                p.life[i] = rnd(0.4f, 0.95f)
                p.size[i] = if (rnd() < 0.4f) 1f else 0f
            }
            AuraTipo.NENHUMA -> p.kill(i)
        }
    }

    private fun ensureStars() {
        val target = (14 * density + 0.5f).toInt().coerceIn(5, pool.capacity - 3)
        var stars = 0
        for (i in 0 until pool.capacity) if (pool.alive[i] && pool.kind[i] == 0) stars++
        while (stars < target && pool.aliveCount < pool.capacity) {
            val i = pool.spawn()
            pool.kind[i] = 0
            pool.seed[i] = rnd()
            pool.a[i] = rnd() * TAU
            pool.r[i] = rnd(0.62f, 1.05f)
            pool.w[i] = rnd(0.07f, 0.16f) * sign()
            pool.vy[i] = rnd(-0.15f, 0.15f) // deslocamento vertical da órbita
            pool.y[i] = 0.42f
            pool.life[i] = 1e9f
            pool.size[i] = rnd()
            stars++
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
            val ag = p.age[i]
            val dtz = dt * (0.78f + 0.22f * (p.z[i] + 1f)) // profundidade: a da frente anda mais rápido
            when (tipo) {
                AuraTipo.FOGO -> {
                    p.x[i] += (p.vx[i] + sin(ag * 5f + p.seed[i] * TAU) * 0.10f) * dtz
                    p.y[i] += p.vy[i] * dtz
                    p.vy[i] *= (1f - 0.12f * dtz)
                }
                AuraTipo.TROVAO -> {
                    p.x[i] += p.vx[i] * dtz
                    p.y[i] += p.vy[i] * dtz
                    if (rnd() < 8f * dtz) { p.vx[i] = gauss() * 0.6f; p.vy[i] = gauss() * 0.6f }
                }
                AuraTipo.DRACONICA -> {
                    p.x[i] += (p.vx[i] + sin(ag * 4f + p.seed[i] * TAU) * 0.09f) * dtz
                    p.y[i] += p.vy[i] * dtz
                    if (p.kind[i] == 0) p.vy[i] *= (1f - 0.1f * dtz) else p.vx[i] *= (1f - 1.6f * dtz)
                }
                AuraTipo.GELO -> {
                    p.x[i] += (p.vx[i] + sin(ag * 1.3f + p.seed[i] * TAU) * 0.07f) * dtz
                    p.y[i] += p.vy[i] * dtz
                    if (p.y[i] < -0.05f) p.kill(i)
                }
                AuraTipo.LUZ -> {
                    p.x[i] += cos(ag * 1.1f + p.seed[i] * TAU) * 0.11f * dtz
                    p.y[i] += p.vy[i] * dtz
                }
                AuraTipo.TREVAS -> {
                    p.a[i] += p.w[i] * dt
                    if (p.kind[i] == 0) {
                        p.r[i] = 0.18f + 0.5f * (ag / p.life[i])
                        p.y[i] += p.vy[i] * dt
                    } else {
                        p.r[i] = max(0.12f, p.r[i] - 0.38f * dt)
                        p.y[i] += p.vy[i] * dt
                    }
                    p.x[i] = cos(p.a[i]) * p.r[i]
                    p.z[i] = sin(p.a[i])
                }
                AuraTipo.VENTO -> {
                    p.a[i] += p.w[i] * dt
                    p.y[i] += p.vy[i] * dt
                    val rr = p.r[i] * (0.85f + 0.2f * sin(ag * 2f + p.seed[i] * TAU))
                    p.x[i] = cos(p.a[i]) * rr
                    p.z[i] = sin(p.a[i])
                }
                AuraTipo.COSMICO -> if (p.kind[i] == 0) {
                    p.a[i] += p.w[i] * dt
                    p.x[i] = cos(p.a[i]) * p.r[i]
                    p.y[i] = 0.42f + sin(p.a[i]) * p.r[i] * 0.5f + p.vy[i]
                    p.z[i] = sin(p.a[i])
                } else {
                    p.x[i] += p.vx[i] * dt
                    p.y[i] += p.vy[i] * dt
                }
                AuraTipo.NENHUMA -> {}
            }
            if (!(abs(p.x[i]) < 2.5f && p.y[i] > -0.5f && p.y[i] < 2.5f)) p.kill(i) // inclui NaN
        }
    }

    // ------------------------------------------------------------- raios

    private fun updateBolts(dt: Float) {
        boltTimer -= dt
        if (boltTimer <= 0f) {
            spawnBolt()
            boltTimer = if (tipo == AuraTipo.TROVAO) {
                (0.35f + rnd() * 0.75f) / max(0.3f, intensity)
            } else if (tipo == AuraTipo.DRACONICA) {
                (0.6f + rnd() * 1.1f) / max(0.3f, intensity)
            } else {
                (0.9f + rnd() * 1.4f) / max(0.3f, intensity)
            }
        }
        for (b in 0 until AURA_MAX_BOLTS) {
            if (boltLife[b] <= 0f) continue
            boltLife[b] -= dt
            boltAge[b] += dt
            val step = (boltAge[b] / 0.055f).toInt()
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
        val e = slot * 4
        if (tipo == AuraTipo.TREVAS) {
            // rachadura: do vórtice (centro do corpo) para fora
            val th = rnd() * TAU
            boltEnd[e] = cos(th) * 0.12f
            boltEnd[e + 1] = 0.4f + sin(th) * 0.1f
            boltEnd[e + 2] = cos(th) * rnd(0.8f, 1.0f)
            boltEnd[e + 3] = 0.4f + sin(th) * rnd(0.5f, 0.75f)
            boltArc[slot] = false
            boltMax[slot] = rnd(0.30f, 0.45f)
        } else if (rnd() < 0.4f) {
            // arco: dá a volta pelo corpo
            val th = rnd() * TAU
            val sp = rnd(0.9f, 1.5f)
            boltEnd[e] = cos(th) * 0.75f
            boltEnd[e + 1] = 0.4f + sin(th) * 0.55f
            boltEnd[e + 2] = cos(th + sp) * 0.75f
            boltEnd[e + 3] = 0.4f + sin(th + sp) * 0.55f
            boltArc[slot] = true
            boltMax[slot] = rnd(0.16f, 0.26f)
        } else {
            // descarga vinda do alto até o chão
            val x0 = gauss() * 0.7f
            boltEnd[e] = x0
            boltEnd[e + 1] = rnd(1.3f, 1.55f)
            boltEnd[e + 2] = (x0 + gauss() * 0.25f).coerceIn(-1.0f, 1.0f)
            boltEnd[e + 3] = rnd(0.0f, 0.1f)
            boltArc[slot] = false
            boltMax[slot] = rnd(0.16f, 0.28f)
        }
        boltZ[slot] = if (rnd() < 0.35f) 1f else -1f
        boltLife[slot] = boltMax[slot]
        boltAge[slot] = 0f
        boltStep[slot] = 0
        flash = max(flash, if (tipo == AuraTipo.TROVAO) 1f else if (tipo == AuraTipo.DRACONICA) 0.8f else 0.6f)
        buildBolt(slot)
    }

    /** Gera o desenho irregular (deslocamento de ponto médio) + ramos. */
    private fun buildBolt(b: Int) {
        val e = b * 4
        val x0 = boltEnd[e]; val y0 = boltEnd[e + 1]; val x1 = boltEnd[e + 2]; val y1 = boltEnd[e + 3]
        // tronco: 9 pontos por subdivisão de ponto médio (3 níveis)
        val pts = tmp
        pts[0] = x0; pts[1] = y0
        pts[16] = x1; pts[17] = y1
        val dx = x1 - x0
        val dy = y1 - y0
        val len = max(1e-3f, sqrt(dx * dx + dy * dy))
        val nx = -dy / len
        val ny = dx / len
        var step = 8
        var amp = len * (if (tipo == AuraTipo.TREVAS) 0.20f else 0.17f)
        while (step > 1) {
            val half = step / 2
            var i = 0
            while (i + step <= 8) {
                val ax = pts[i * 2]; val ay = pts[i * 2 + 1]
                val bx = pts[(i + step) * 2]; val by = pts[(i + step) * 2 + 1]
                val j = (rnd() - 0.5f) * 2f * amp
                pts[(i + half) * 2] = (ax + bx) * 0.5f + nx * j
                pts[(i + half) * 2 + 1] = (ay + by) * 0.5f + ny * j
                i += step
            }
            step = half
            amp *= 0.55f
        }
        val base = b * AURA_BOLT_SEGMENTS
        var n = 0
        for (k in 0 until 8) {
            val s = (base + n) * 4
            boltSeg[s] = pts[k * 2]; boltSeg[s + 1] = pts[k * 2 + 1]
            boltSeg[s + 2] = pts[k * 2 + 2]; boltSeg[s + 3] = pts[k * 2 + 3]
            boltLvl[base + n] = 0
            n++
        }
        // ramos: saem de pontos do tronco, 3 segmentos cada
        val branches = if (tipo == AuraTipo.TREVAS) 2 else 3
        for (br in 0 until branches) {
            val k = 1 + (rnd() * 6f).toInt().coerceIn(0, 5)
            var px = pts[k * 2]
            var py = pts[k * 2 + 1]
            var ang = kotlin.math.atan2(dy, dx) + sign() * rnd(0.5f, 1.1f)
            val seglen = len * rnd(0.07f, 0.12f)
            for (q in 0 until 3) {
                if (n >= AURA_BOLT_SEGMENTS) break
                ang += (rnd() - 0.5f) * 0.9f
                val qx = px + cos(ang) * seglen
                val qy = py + sin(ang) * seglen
                val s = (base + n) * 4
                boltSeg[s] = px; boltSeg[s + 1] = py; boltSeg[s + 2] = qx; boltSeg[s + 3] = qy
                boltLvl[base + n] = 1
                n++
                px = qx; py = qy
            }
        }
        boltN[b] = n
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
