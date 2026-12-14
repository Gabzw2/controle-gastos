package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

/*
 * Os 13 estados do puppet como CURVAS DE POSE (função do tempo dentro do estado), mais o [PuppetAnimator], que mistura
 * a troca de estado (~0,2 s), acrescenta o follow-through da cabeça (mola amortecida) e o piscar. Lógica PURA (sem
 * Android / Compose), testada em PuppetStatesTest. Os nomes são os de [MascotClipNames]: o [MascotClipPlayer] continua
 * escolhendo o estado; aqui só se diz COMO cada um se move.
 */

/** Entradas externas da pose: ritmo da fala. */
class PuppetInput {
    /** Abertura da boca 0..1 vinda do [MascotTalk]; negativo = sem balão (usa um ritmo sintético). */
    var talk = -1f
}

object PuppetStates {
    private const val TAU = (2.0 * PI).toFloat()

    /** Duração (s) de cada estado: do ciclo (loops) ou do toque único. */
    fun duration(name: String): Float = when (name) {
        MascotClipNames.IDLE -> 3.2f
        MascotClipNames.HAPPY -> 1.6f
        MascotClipNames.CELEBRATE -> 2.6f
        MascotClipNames.WALK -> 0.9f
        MascotClipNames.WAVE -> 2.2f
        MascotClipNames.TALK -> 1.2f
        MascotClipNames.THINK -> 3.0f
        MascotClipNames.SURPRISED -> 1.4f
        MascotClipNames.ANGRY -> 2.0f
        MascotClipNames.SHY -> 2.2f
        MascotClipNames.SAD -> 4.0f
        MascotClipNames.SLEEP -> 5.0f
        MascotClipNames.ATTENTION -> 1.8f
        else -> 3.2f
    }

    /** Clipes do puppet para o [MascotClipPlayer] (índice estável + duração). */
    fun playerClips(): Map<String, MascotClip> {
        val out = LinkedHashMap<String, MascotClip>()
        var i = 0
        for (n in MascotClipNames.ALL) out[n] = MascotClip(i++, duration(n))
        return out
    }

    /** O estado [name] existe? (os 13 nomes de [MascotClipNames]). */
    fun isKnown(name: String) = name in MascotClipNames.ALL

    /** Pose-alvo do estado [name] no instante [t] (s desde o início do estado); preenche [out] por completo. */
    fun sample(name: String, t: Float, input: PuppetInput, out: PuppetPose) {
        out.reset()
        when (name) {
            MascotClipNames.HAPPY -> happy(t, out)
            MascotClipNames.CELEBRATE -> celebrate(t, out)
            MascotClipNames.WALK -> walk(t, out)
            MascotClipNames.WAVE -> wave(t, out)
            MascotClipNames.TALK -> talk(t, input.talk, out)
            MascotClipNames.THINK -> think(t, out)
            MascotClipNames.SURPRISED -> surprised(t, out)
            MascotClipNames.ANGRY -> angry(t, out)
            MascotClipNames.SHY -> shy(t, out)
            MascotClipNames.SAD -> sad(t, out)
            MascotClipNames.SLEEP -> sleep(t, out)
            MascotClipNames.ATTENTION -> attention(t, out)
            else -> idle(t, out)
        }
    }

    // ---------------------------------------------------------------------------------------------------------------
    // primitivas de curva
    // ---------------------------------------------------------------------------------------------------------------

    /** Sino suave: 0 fora de [a, b], pico 1 no meio. */
    internal fun bump(t: Float, a: Float, b: Float): Float =
        if (t <= a || t >= b) 0f else sin(PI.toFloat() * (t - a) / (b - a))

    /** Rampa suave 0 -> 1 entre [a] e [b]. */
    internal fun ramp(t: Float, a: Float, b: Float): Float = PuppetRig.smooth01((t - a) / (b - a))

    /** Platô: sobe em [a, a2], segura, desce em [b, b2]. */
    internal fun plateau(t: Float, a: Float, a2: Float, b: Float, b2: Float): Float = ramp(t, a, a2) * (1f - ramp(t, b, b2))

    /** Altura (px) de um pulo parabólico que parte em [t0], dura [d] e chega a [h]. */
    internal fun jump(t: Float, t0: Float, d: Float, h: Float): Float {
        if (t <= t0 || t >= t0 + d) return 0f
        val u = (t - t0) / d
        return 4f * h * u * (1f - u)
    }

    /** Achatamento da aterrissagem em [tl]: começa em -amp (achatado) e assenta com oscilação amortecida. */
    internal fun landing(t: Float, tl: Float, amp: Float, decay: Float = 7f, freq: Float = 2.2f): Float {
        val tau = t - tl
        if (tau < 0f) return 0f
        return -amp * exp(-decay * tau) * cos(TAU * freq * tau)
    }

    private fun wrap(t: Float, period: Float): Float = ((t % period) + period) % period

    // ---------------------------------------------------------------------------------------------------------------
    // estados
    // ---------------------------------------------------------------------------------------------------------------

    private fun idle(t: Float, o: PuppetPose) {
        val b = sin(TAU * t / 3.2f)
        o.stretch = 0.030f * b
        o.belly = 0.024f * b
        o.lean = 0.010f * sin(TAU * t / 6.4f)
        o.sway = 1.4f * sin(TAU * t / 6.4f + 0.7f)
        o.headDy = -1.0f * b
        o.wing = 1.3f
        o.wingPhase = TAU * t / 3.2f * 1.5f
        o.eyeGlow = 0.28f + 0.14f * b
    }

    private fun happy(t: Float, o: PuppetPose) {
        o.lift = jump(t, 0.20f, 0.60f, 46f) + 2f * bump(t, 1.0f, 1.5f)
        o.stretch = -0.11f * bump(t, 0f, 0.2f) + 0.06f * bump(t, 0.2f, 0.8f) + landing(t, 0.80f, 0.14f, 8f, 2.4f) +
            0.02f * bump(t, 1.0f, 1.6f)
        o.lean = 0.035f * bump(t, 0.1f, 1.3f)
        o.sway = 1.5f * bump(t, 0.9f, 1.6f) * sin(TAU * 3f * t)
        o.headLean = 0.02f * bump(t, 0.2f, 1.4f)
        o.wing = 1.5f + 4.5f * bump(t, 0.15f, 0.85f)
        o.wingPhase = t * 24f
        o.eyeClosed = 0.62f * plateau(t, 0.12f, 0.3f, 1.2f, 1.5f)
        o.eyeGlow = 0.55f * bump(t, 0.05f, 1.4f)
        o.belly = 0.03f * bump(t, 0.2f, 1.3f)
    }

    private fun celebrate(t: Float, o: PuppetPose) {
        o.lift = jump(t, 0.25f, 0.62f, 46f) + jump(t, 1.00f, 0.62f, 52f)
        o.stretch = -0.12f * bump(t, 0.02f, 0.25f) + 0.07f * bump(t, 0.25f, 0.87f) +
            landing(t, 0.87f, 0.16f, 9f, 2.4f) +
            0.07f * bump(t, 1.00f, 1.62f) + landing(t, 1.62f, 0.18f, 7f, 2.2f) + 0.035f * plateau(t, 1.9f, 2.1f, 2.3f, 2.6f)
        // pequeno agachar antes do segundo salto
        o.stretch += -0.09f * bump(t, 0.78f, 1.0f)
        o.lean = 0.05f * sin(TAU * t / 1.4f) * plateau(t, 0.1f, 0.3f, 1.9f, 2.4f)
        o.sway = 2.2f * sin(TAU * 3f * t) * plateau(t, 1.8f, 2.0f, 2.3f, 2.6f)
        o.headLean = 0.03f * sin(TAU * t / 1.4f + 1f) * plateau(t, 0.1f, 0.3f, 1.9f, 2.4f)
        o.wing = 2f + 6f * (bump(t, 0.2f, 0.9f) + bump(t, 0.95f, 1.65f)).coerceAtMost(1f) + 3f * plateau(t, 1.8f, 2f, 2.3f, 2.6f)
        o.wingPhase = t * 26f
        o.eyeClosed = 0.5f * plateau(t, 0.1f, 0.25f, 2.0f, 2.4f)
        o.eyeGlow = 0.8f * plateau(t, 0.05f, 0.3f, 2.1f, 2.6f)
        o.belly = 0.04f * plateau(t, 0.1f, 0.3f, 2.2f, 2.6f)
    }

    private fun walk(t: Float, o: PuppetPose) {
        val ph = TAU * t / 0.9f
        o.lift = 7f * abs(sin(ph))                 // dois passos por ciclo: bob vertical
        o.stretch = -0.032f * cos(2f * ph)           // comprime ao pisar
        o.lean = 0.065f + 0.03f * sin(ph)            // inclinado para a frente, balançando de um pé para o outro
        o.sway = 4.6f * sin(ph)                      // peso de um pé para o outro (pés plantados)
        o.headLean = -0.012f * sin(ph)
        o.wing = 2.6f
        o.wingPhase = ph * 1.5f
        o.belly = 0.012f * cos(2f * ph)
        o.eyeGlow = 0.3f
    }

    private fun wave(t: Float, o: PuppetPose) {
        val env = plateau(t, 0f, 0.28f, 1.85f, 2.2f)
        val w = sin(TAU * 2.4f * (t - 0.1f))
        o.stretch = 0.028f * env
        o.lean = env * (0.03f + 0.07f * w)
        o.sway = env * 4.6f * w
        o.headLean = env * 0.06f * sin(TAU * 2.4f * (t - 0.1f) + 0.9f)
        o.headDy = -2f * env
        o.wing = 2f + 3.5f * env
        o.wingPhase = t * 15f
        o.eyeClosed = 0.18f * env
        o.eyeGlow = 0.4f * env + 0.25f
        o.belly = 0.02f * env
    }

    /** Sílaba sintética quando não há balão (prévia/teste): ritmo ~4,5 sílabas por segundo com frases. */
    internal fun syntheticTalk(t: Float): Float {
        val syll = sin(TAU * 4.5f * t)
        val phrase = 0.55f + 0.45f * sin(TAU * 0.85f * t)
        return (max(0f, syll) * phrase).coerceIn(0f, 1f)
    }

    private fun talk(t: Float, talkIn: Float, o: PuppetPose) {
        val open = if (talkIn >= 0f) talkIn else syntheticTalk(t)
        o.stretch = 0.012f * sin(TAU * t / 1.2f)
        o.headStretch = 0.06f * open
        o.headDy = -2.2f * open
        o.headLean = 0.03f * sin(TAU * t / 1.2f) + 0.02f * open
        o.lean = 0.012f * sin(TAU * t / 2.4f)
        o.sway = 1.4f * sin(TAU * t / 1.2f + 0.5f)
        o.wing = 1.8f
        o.wingPhase = t * 6f
        o.eyeGlow = 0.3f + 0.3f * open
        o.belly = 0.012f * open
    }

    private fun think(t: Float, o: PuppetPose) {
        val b = sin(TAU * t / 3f)
        o.stretch = 0.012f + 0.01f * b
        o.lean = -0.04f
        o.headLean = -0.08f + 0.014f * sin(TAU * t / 3f + 1f)
        o.headDx = -3f
        o.headDy = -3f
        o.sway = 1.2f * sin(TAU * t / 3f)
        o.wing = 1.0f
        o.wingPhase = t * 2.2f
        o.eyeClosed = 0.22f
        o.eyeGlow = 0.3f + 0.1f * b
    }

    private fun surprised(t: Float, o: PuppetPose) {
        o.lift = jump(t, 0.0f, 0.30f, 20f)
        val shake = sin(TAU * 11f * t) * plateau(t, 0.1f, 0.2f, 0.7f, 0.95f)
        o.stretch = 0.11f * bump(t, 0f, 0.3f) + 0.06f * plateau(t, 0.1f, 0.3f, 0.7f, 1.0f) + landing(t, 0.30f, 0.10f, 9f, 2.4f)
        o.lean = -0.03f * plateau(t, 0.05f, 0.25f, 0.8f, 1.2f)
        o.sway = 1.1f * shake
        o.headDy = -2f * plateau(t, 0.05f, 0.2f, 0.8f, 1.2f)
        o.wing = 2f + 5f * plateau(t, 0.0f, 0.12f, 0.6f, 1.1f)
        o.wingPhase = t * 30f
        o.eyeWide = plateau(t, 0.02f, 0.12f, 0.9f, 1.3f)
        o.eyeGlow = 0.9f * plateau(t, 0.02f, 0.15f, 0.8f, 1.3f)
        o.belly = 0.03f * plateau(t, 0.05f, 0.2f, 0.7f, 1.2f)
    }

    private fun angry(t: Float, o: PuppetPose) {
        val b = sin(TAU * 2f * t)
        o.stretch = -0.045f + 0.016f * b
        o.belly = 0.06f + 0.026f * b
        o.lean = 0.07f
        o.sway = 2.6f * sin(TAU * 17f * t) + 1.4f * sin(TAU * 29f * t + 1f)
        o.headDy = 1.5f * sin(TAU * 23f * t + 2f)
        o.headLean = 0.04f + 0.012f * sin(TAU * 19f * t)
        o.wing = 3.2f
        o.wingPhase = t * 17f
        o.eyeClosed = 0.30f
        o.eyeGlow = 0.85f + 0.15f * sin(TAU * 3f * t)
    }

    private fun shy(t: Float, o: PuppetPose) {
        val env = plateau(t, 0f, 0.35f, 1.6f, 2.2f)
        o.stretch = -0.09f * env
        o.lean = 0.05f * env
        o.sway = env * 2f * sin(TAU * 0.9f * t)
        o.headDy = 7f * env
        o.headDx = 3f * env
        o.headLean = 0.06f * env
        o.wing = 0.6f
        o.wingPhase = t * 2f
        o.eyeClosed = 0.42f * env
        o.eyeGlow = 0.2f
        o.belly = 0.02f * env
    }

    private fun sad(t: Float, o: PuppetPose) {
        val sigh = sin(TAU * t / 4f)
        o.stretch = -0.07f + 0.018f * sigh
        o.belly = 0.012f * sigh
        o.lean = 0.08f
        o.headDy = 9f + 1.5f * sigh
        o.headDx = 4f
        o.headLean = 0.05f
        o.sway = 0.6f * sin(TAU * t / 8f)
        o.wing = 0.35f
        o.wingPhase = t * 1.2f
        o.eyeClosed = 0.38f
        o.eyeGlow = 0.12f
    }

    private fun sleep(t: Float, o: PuppetPose) {
        val b = sin(TAU * t / 5f)
        o.stretch = -0.025f + 0.035f * b
        o.belly = 0.06f * b
        o.lean = 0.045f
        o.headDy = 7f + 2f * sin(TAU * t / 5f - 0.8f)
        o.headLean = 0.045f + 0.012f * b
        o.headDx = 2f
        o.wing = 0.4f
        o.wingPhase = t * 1.0f
        o.eyeClosed = 1f
        o.eyeGlow = 0f
    }

    private fun attention(t: Float, o: PuppetPose) {
        val up = ramp(t, 0.05f, 0.25f) * (1f - ramp(t, 1.4f, 1.8f))
        o.lift = 3.5f * up + 8f * bump(t, 0.12f, 0.3f)
        o.stretch = -0.07f * bump(t, 0f, 0.14f) + 0.07f * up + 0.01f * sin(TAU * 3f * t) * up
        o.lean = -0.022f * up
        o.headDy = -3.5f * up
        o.headStretch = 0.035f * up
        o.wing = 2f + 3f * up
        o.wingPhase = t * 12f
        o.eyeWide = 0.7f * up
        o.eyeGlow = (0.65f + 0.2f * sin(TAU * 2.5f * t)) * up
    }
}

/**
 * Estado animado do puppet: recebe (estado, tempo no estado) a cada quadro e devolve a [PuppetPose] final.
 *  - troca de estado: mistura (blend) da pose anterior para a nova em [BLEND_SEC];
 *  - follow-through: a cabeça/topo segue o movimento do tronco por uma mola amortecida (atraso e overshoot);
 *  - piscar automático (função do relógio, sem estado), somado ao fechamento do estado;
 *  - [reducedMotion]: pose do idle parada (sem mola, sem piscar).
 */
class PuppetAnimator(private val meta: PuppetMeta) {
    /** Pose final deste quadro (reaproveitada). */
    val pose = PuppetPose()

    var reducedMotion = false
    val input = PuppetInput()

    /** Relógio contínuo (s): piscar, brilho. */
    var clock = 0f
        private set

    /** Estado atual e tempo dentro dele (para os efeitos). */
    var state: String = MascotClipNames.IDLE
        private set
    var stateTime = 0f
        private set

    private val raw = PuppetPose()
    private val target = PuppetPose()
    private val prev = PuppetPose()
    private var blendT = BLEND_SEC
    private var started = false

    // mola da cabeça
    private var px = 0f
    private var py = 0f
    private var vx = 0f
    private var vy = 0f
    private var springInit = false

    fun update(dtRaw: Float, name: String, tState: Float) {
        val dt = dtRaw.coerceIn(0f, MAX_DT)
        val nm = if (reducedMotion) MascotClipNames.IDLE else name
        val ts = if (reducedMotion) 0f else tState
        if (!started) {
            started = true
            state = nm
        } else if (nm != state) {
            prev.set(raw)
            blendT = 0f
            state = nm
        }
        stateTime = ts
        if (!reducedMotion) clock += dt

        PuppetStates.sample(state, ts, input, target)
        if (blendT < BLEND_SEC) {
            blendT += dt
            raw.lerp(prev, target, PuppetRig.smooth01(blendT / BLEND_SEC))
        } else raw.set(target)
        pose.set(raw)

        if (reducedMotion) {
            pose.eyeGlow = raw.eyeGlow
            return
        }
        followThrough(dt)
        pose.eyeClosed = max(raw.eyeClosed, blink(clock))
    }

    /** Mola 2D: o ponto [p] persegue o movimento q do topo do tronco; a diferença vira deslocamento extra da cabeça. */
    private fun followThrough(dt: Float) {
        val hc = meta.alturaTronco.toFloat()
        val qx = raw.sway + raw.lean * hc
        val qy = -(raw.lift + raw.stretch * hc)
        if (!springInit) {
            px = qx; py = qy; vx = 0f; vy = 0f
            springInit = true
        }
        if (dt > 0f) {
            val steps = ceil(dt / SUBSTEP).toInt().coerceIn(1, 12)
            val h = dt / steps
            repeat(steps) {
                vx += (SPRING_K * (qx - px) - SPRING_C * vx) * h
                vy += (SPRING_K * (qy - py) - SPRING_C * vy) * h
                px += vx * h
                py += vy * h
            }
        }
        val lim = LAG_LIMIT * meta.altura
        pose.headDx += ((px - qx) * LAG_GAIN).coerceIn(-lim, lim)
        pose.headDy += ((py - qy) * LAG_GAIN).coerceIn(-lim, lim)
    }

    companion object {
        const val BLEND_SEC = 0.2f
        private const val MAX_DT = 0.05f
        private const val SUBSTEP = 1f / 120f

        /** Mola da cabeça: ~2,4 Hz, amortecimento 0,30 (dá 1 ou 2 oscilações visíveis). */
        private const val SPRING_K = 220f
        private val SPRING_C = 2f * 0.30f * kotlin.math.sqrt(SPRING_K)
        private const val LAG_GAIN = 0.85f
        private const val LAG_LIMIT = 0.10f

        /** Duração de um piscar (s): fecha em 0,07 e abre em 0,11. */
        private const val BLINK_CLOSE = 0.07f
        private const val BLINK_OPEN = 0.11f
        private const val BLINK_BLOCK = 4.2f

        /** Hash 0..1 determinístico (para o piscar e as partículas). */
        fun hash01(n: Int, salt: Int = 0): Float {
            var h = n * -0x61c88647 + salt * 0x27d4eb2f
            h = h xor (h ushr 15)
            h *= -0x7a143595
            h = h xor (h ushr 13)
            h *= -0x3d4d51cb
            h = h xor (h ushr 16)
            return (h ushr 8) / 16777216f
        }

        /** Quanto o piscar fecha o olho em [clock] (0..1): um piscar por bloco de 4,2 s, às vezes duplo. Sem estado. */
        fun blink(clock: Float): Float {
            if (clock < 0f) return 0f
            val k = floor(clock / BLINK_BLOCK).toInt()
            val local = clock - k * BLINK_BLOCK
            var best = 0f
            val start = 0.5f + hash01(k, 11) * 2.6f
            best = max(best, blinkAt(local - start))
            if (hash01(k, 29) < 0.25f) best = max(best, blinkAt(local - start - 0.26f))
            return best
        }

        private fun blinkAt(x: Float): Float = when {
            x < 0f -> 0f
            x < BLINK_CLOSE -> x / BLINK_CLOSE
            x < BLINK_CLOSE + BLINK_OPEN -> 1f - (x - BLINK_CLOSE) / BLINK_OPEN
            else -> 0f
        }

        /** Fase (0..1) de [t] em um ciclo de [period] s (utilitário dos efeitos). */
        fun phase(t: Float, period: Float): Float = ((t / period) % 1f + 1f) % 1f

        fun clamp01(x: Float) = min(1f, max(0f, x))
    }
}
