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
 * Os 14 estados do puppet (13 + Voar) como CURVAS DE POSE (função do tempo dentro do estado), mais o [PuppetAnimator], que mistura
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
        MascotClipNames.WALK -> PuppetGait.WALK_T
        MascotClipNames.FLY -> PuppetGait.FLY_T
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

    /** Duração do estado [name] para o perfil [p]: o ciclo de andar/voar é do perfil (quem não voa tem o Voar com a duração do andar). */
    fun duration(name: String, p: PuppetPerfil): Float = when (name) {
        MascotClipNames.WALK -> p.walkT
        MascotClipNames.FLY -> if (p.voa) p.flyT else p.walkT
        else -> duration(name)
    }

    /** Clipes do puppet para o [MascotClipPlayer] (índice estável + duração). */
    fun playerClips(): Map<String, MascotClip> = playerClips(PuppetPerfil.QUADRUPEDE)

    /** Idem para o perfil [p] (durações do andar e do voar do perfil). */
    fun playerClips(p: PuppetPerfil): Map<String, MascotClip> {
        val out = LinkedHashMap<String, MascotClip>()
        var i = 0
        for (n in MascotClipNames.ALL_PUPPET) out[n] = MascotClip(i++, duration(n, p))
        return out
    }

    /** O estado que realmente toca: sem "voa", o Voar cai em Andar. */
    fun efetivo(name: String, p: PuppetPerfil): String =
        if (name == MascotClipNames.FLY && !p.voa) MascotClipNames.WALK else name

    /**
     * Estados que o seletor deve mostrar para a skin: os 13 de humor + Voar só se a skin voa. Sem rig (null) = o piloto (todos).
     * Os nomes são os de [MascotClipNames].
     */
    fun estadosDisponiveis(skin: PuppetSkin?): List<String> = estadosDisponiveis(skin?.perfil ?: PuppetPerfil.QUADRUPEDE)

    fun estadosDisponiveis(p: PuppetPerfil): List<String> = if (p.voa) MascotClipNames.ALL_PUPPET else MascotClipNames.ALL

    /** O estado [name] existe? (os 13 nomes de [MascotClipNames] + Voar). */
    fun isKnown(name: String) = name in MascotClipNames.ALL_PUPPET

    /** Estados de ciclo fechado (andar e voar): todos os osciladores seguem a fase do ciclo, sem mola nem relógio livre. */
    fun isGait(name: String) = name == MascotClipNames.WALK || name == MascotClipNames.FLY

    /** Pose-alvo do estado [name] no instante [t] (s desde o início do estado); preenche [out] por completo. */
    fun sample(name: String, t: Float, input: PuppetInput, out: PuppetPose) = sample(name, t, input, out, PuppetPerfil.QUADRUPEDE)

    /** Idem para o perfil [p]: andar/voar do perfil e os gestos de humor adaptados ao esqueleto (braços do bípede, curvas da serpente, squash do slime). */
    fun sample(name: String, t: Float, input: PuppetInput, out: PuppetPose, p: PuppetPerfil) {
        out.reset()
        when (efetivo(name, p)) {
            MascotClipNames.HAPPY -> happy(t, out)
            MascotClipNames.CELEBRATE -> celebrate(t, out)
            MascotClipNames.WALK -> PuppetGait.walk(t, out, p)
            MascotClipNames.FLY -> PuppetGait.fly(t, out, p)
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
        if (!p.isQuadrupede && !isGait(name)) adapt(name, t, out, p)
    }

    // ---------------------------------------------------------------------------------------------------------------
    // adaptação dos 13 humores aos outros perfis (usam só os ossos que existirem)
    // ---------------------------------------------------------------------------------------------------------------
    private fun adapt(name: String, t: Float, o: PuppetPose, p: PuppetPerfil) {
        when (p.id) {
            PuppetPerfil.SLIME_ID -> {
                o.stretch *= p.stretchGain                          // o slime exagera o squash & stretch
                o.baseSpread = (-0.8f * o.stretch).coerceIn(-0.10f, 0.45f)
                o.belly += 0.25f * max(0f, -o.stretch)
            }
            PuppetPerfil.BIPEDE_ID -> arms(name, t, o)
            PuppetPerfil.SERPENTE_ID -> serpent(name, t, o)
        }
    }

    /** Asas/braços do bípede (asaP e asaL, + = sobem) em cada humor; a respiração/flutter vêm do [PuppetAnimator]. */
    private fun arms(name: String, t: Float, o: PuppetPose) {
        var a = 0f
        var b = 0f
        when (name) {
            MascotClipNames.HAPPY -> { a = 0.85f * bump(t, 0.2f, 1.2f); b = 0.75f * bump(t, 0.22f, 1.22f) }
            MascotClipNames.CELEBRATE -> {
                val e = plateau(t, 0.2f, 0.45f, 2.2f, 2.6f)
                a = e * (1.15f + 0.22f * sin(TAU * 5f * t)); b = e * (1.05f + 0.22f * sin(TAU * 5f * t - 0.7f))
            }
            MascotClipNames.WAVE -> {
                val e = plateau(t, 0f, 0.28f, 1.85f, 2.2f)
                a = e * (1.30f + 0.30f * sin(TAU * 2.4f * (t - 0.1f))); b = 0.05f * e
            }
            MascotClipNames.SURPRISED -> { val e = plateau(t, 0.02f, 0.12f, 0.9f, 1.3f); a = 0.75f * e; b = 0.65f * e }
            MascotClipNames.ANGRY -> { a = 0.45f + 0.10f * sin(TAU * 7f * t); b = 0.40f + 0.10f * sin(TAU * 7f * t + 1f) }
            MascotClipNames.SHY -> { val e = plateau(t, 0f, 0.35f, 1.6f, 2.2f); a = 0.35f * e; b = 0.30f * e }
            MascotClipNames.SAD -> { a = -0.06f; b = -0.06f }
            MascotClipNames.THINK -> a = 0.8f * plateau(t, 0.3f, 0.8f, 2.2f, 2.8f)
            MascotClipNames.ATTENTION -> { val e = ramp(t, 0.16f, 0.34f) * (1f - ramp(t, 1.4f, 1.8f)); a = 0.5f * e; b = 0.45f * e }
            MascotClipNames.TALK -> { val open = syntheticTalkOrPose(t); a = 0.16f * open }
        }
        o.wingA += a
        o.wingF += b
    }

    private fun syntheticTalkOrPose(t: Float): Float = syntheticTalk(t)

    /** Curvas da cadeia da serpente (rad por segmento) em cada humor; a onda viva vem do [PuppetAnimator]. */
    private fun serpent(name: String, t: Float, o: PuppetPose) {
        for (i in 0 until PuppetPose.SEGS) {
            o.seg[i] = when (name) {
                MascotClipNames.SLEEP -> 0.34f                      // enrolada
                MascotClipNames.SAD -> 0.12f
                MascotClipNames.SHY -> 0.22f * plateau(t, 0f, 0.35f, 1.6f, 2.2f)
                MascotClipNames.THINK -> 0.16f * sin(i * 1.1f)
                MascotClipNames.ANGRY -> 0.07f
                MascotClipNames.SURPRISED -> -0.06f * plateau(t, 0.05f, 0.2f, 0.8f, 1.2f)
                MascotClipNames.HAPPY, MascotClipNames.CELEBRATE ->
                    0.16f * sin(TAU * 3f * t - 0.9f * i) * (if (name == MascotClipNames.HAPPY) bump(t, 0.3f, 1.3f) else bump(t, 0.2f, 2.4f))
                MascotClipNames.WAVE -> 0.14f * sin(TAU * 2.4f * (t - 0.1f) - 0.9f * i) * plateau(t, 0f, 0.28f, 1.85f, 2.2f)
                else -> 0f
            }
        }
    }

    /**
     * Ritmo e postura contínuos de um estado (os osciladores do [PuppetAnimator] misturam entre eles em ~0,5 s):
     * respiração (Hz, amplitude), cauda (amplitude rad, Hz), asas (amplitude rad, Hz), recolhimento das asas 0..1,
     * cabeça baixa (rad), cauda caída (rad), nervosismo 0..1 (mais balanço da crina, tremor).
     */
    class Mood(
        val breathHz: Float, val breath: Float,
        val tailAmp: Float, val tailHz: Float,
        val wingAmp: Float, val wingHz: Float,
        val fold: Float, val headDown: Float, val tailDroop: Float, val nerv: Float,
    )

    private val CALM = Mood(0.30f, 0.028f, 0.13f, 0.45f, 0.055f, 0.34f, 0f, 0f, 0f, 0f)
    private val HAPPYM = Mood(0.58f, 0.030f, 0.20f, 1.55f, 0.115f, 1.70f, 0f, -0.04f, 0f, 0.1f)
    private val ANXIOUS = Mood(1.00f, 0.022f, 0.24f, 2.50f, 0.080f, 2.50f, 0f, -0.02f, 0f, 1f)
    private val SLEEPM = Mood(0.15f, 0.042f, 0.025f, 0.20f, 0.010f, 0.15f, 0.90f, 0.11f, -0.10f, 0f)
    private val SADM = Mood(0.21f, 0.022f, 0.035f, 0.30f, 0.018f, 0.22f, 0.55f, 0.09f, -0.12f, 0f)
    private val SHYM = Mood(0.40f, 0.024f, 0.08f, 0.60f, 0.030f, 0.40f, 0.35f, 0.06f, -0.04f, 0.2f)
    private val ANGRYM = Mood(1.15f, 0.034f, 0.26f, 3.20f, 0.060f, 3.00f, 0f, 0.04f, 0f, 1f)
    private val WALKM = Mood(0.55f, 0.020f, 0.16f, 1.10f, 0.070f, 1.10f, 0f, 0f, 0f, 0.1f)
    private val FLYM = Mood(0.55f, 0.030f, 0.12f, 1.00f, 0.060f, 1.00f, 0f, 0f, 0f, 0.1f)

    fun mood(name: String): Mood = when (name) {
        MascotClipNames.HAPPY, MascotClipNames.CELEBRATE, MascotClipNames.WAVE -> HAPPYM
        MascotClipNames.ATTENTION, MascotClipNames.SURPRISED -> ANXIOUS
        MascotClipNames.ANGRY -> ANGRYM
        MascotClipNames.SLEEP -> SLEEPM
        MascotClipNames.SAD -> SADM
        MascotClipNames.SHY -> SHYM
        MascotClipNames.WALK -> WALKM
        MascotClipNames.FLY -> FLYM
        else -> CALM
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
        // a respiração, a cauda e as asas vêm do PuppetAnimator (osciladores contínuos por humor); aqui só o balanço lento
        o.lean = 0.010f * sin(TAU * t / 6.4f)
        o.sway = 1.4f * sin(TAU * t / 6.4f + 0.7f)
        o.wing = 1.3f
        o.wingPhase = TAU * t / 3.2f * 1.5f
        o.eyeGlow = 0.28f + 0.10f * sin(TAU * t / 3.2f)
    }

    private fun happy(t: Float, o: PuppetPose) {
        // antecipação (0..0.26): agacha e a cabeça desce; depois o pulo
        o.lift = jump(t, 0.26f, 0.58f, 46f) + 2f * bump(t, 1.0f, 1.5f)
        o.stretch = -0.13f * bump(t, 0f, 0.26f) + 0.06f * bump(t, 0.26f, 0.84f) + landing(t, 0.84f, 0.14f, 8f, 2.4f) +
            0.02f * bump(t, 1.0f, 1.6f)
        o.headDy = 3.5f * bump(t, 0f, 0.26f)
        o.lean = 0.035f * bump(t, 0.1f, 1.3f)
        o.sway = 1.5f * bump(t, 0.9f, 1.6f) * sin(TAU * 3f * t)
        o.headLean = 0.02f * bump(t, 0.2f, 1.4f)
        o.wing = 1.5f + 4.5f * bump(t, 0.2f, 0.85f)
        o.wingPhase = t * 24f
        o.eyeClosed = 0.62f * plateau(t, 0.16f, 0.32f, 1.2f, 1.5f)
        o.eyeGlow = 0.55f * bump(t, 0.05f, 1.4f)
        o.belly = 0.03f * bump(t, 0.26f, 1.3f)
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
        o.lift = jump(t, 0.10f, 0.30f, 20f)
        val shake = sin(TAU * 11f * t) * plateau(t, 0.1f, 0.2f, 0.7f, 0.95f)
        o.stretch = -0.08f * bump(t, 0f, 0.10f) + 0.11f * bump(t, 0.10f, 0.40f) + 0.06f * plateau(t, 0.2f, 0.4f, 0.8f, 1.1f) + landing(t, 0.40f, 0.10f, 9f, 2.4f)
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
        o.stretch = -0.03f
        o.lean = 0.045f
        o.headDy = 7f
        o.headLean = 0.045f
        o.headDx = 2f
        o.wing = 0.4f
        o.wingPhase = t * 1.0f
        o.eyeClosed = 1f
        o.eyeGlow = 0f
    }

    private fun attention(t: Float, o: PuppetPose) {
        val up = ramp(t, 0.16f, 0.34f) * (1f - ramp(t, 1.4f, 1.8f))
        o.lift = 3.5f * up + 8f * bump(t, 0.2f, 0.4f)
        // antecipação (0..0.16): agacha; depois estica e fica alerta
        o.stretch = -0.09f * bump(t, 0f, 0.18f) + 0.07f * up + 0.01f * sin(TAU * 3f * t) * up
        o.headDy = 2.5f * bump(t, 0f, 0.16f) - 3.5f * up
        o.lean = -0.022f * up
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
 *  - follow-through da cabeça: mola amortecida (translação) e mola angular (cabeça e crina);
 *  - osciladores contínuos por humor ([PuppetStates.Mood], mistura suave): respiração do peito, onda da cauda (cada
 *    segmento atrasado do anterior + mola de inércia do corpo) e bater/ondular das asas (defasados);
 *  - piscar com intervalos irregulares de 2 a 6 s (determinístico por seed), às vezes duplo;
 *  - virada limpa (flip): achata a largura, espelha no meio e volta, com um pequeno pulo;
 *  - [reducedMotion]: pose do idle parada (sem mola, sem piscar, sem osciladores).
 */
class PuppetAnimator(private val meta: PuppetMeta, private val seed: Int = 7, val perfil: PuppetPerfil = PuppetPerfil.QUADRUPEDE) {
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
    private var blendDur = BLEND_SEC

    /** 0..1: quanto da pose do estado atual já substituiu a anterior (a mistura de troca de estado). Locomoção usa para o corpo não patinar. */
    val mezcla: Float get() = if (blendT < blendDur) PuppetRig.smooth01(blendT / blendDur) else 1f
    private var started = false

    /** 0 = movimento livre (osciladores por humor + molas); 1 = estado de ciclo fechado (andar/voar), sem osciladores livres. */
    private var gaitW = 0f

    // mola da cabeça
    private var px = 0f
    private var py = 0f
    private var vx = 0f
    private var vy = 0f
    private var springInit = false

    // humor suavizado (parâmetros do estado atual, misturados) e fases dos osciladores
    private val m = FloatArray(10)
    private var moodInit = false
    private var phBreath = 0f
    private var phTail = 0f
    private var phWing = 0f
    private var phHead = 0f

    // molas angulares: cabeça, crina, asas, cauda (inércia do corpo)
    private val sp = FloatArray(SP_N)
    private val sv = FloatArray(SP_N)
    private var lastQx = 0f
    private var lastQy = 0f
    private var motionInit = false
    private val blinker = Blinker(seed)

    // virada (flip)
    private var flipTarget = false
    private var flipShown = false
    private var flipInit = false
    private var turnT = TURN_SEC

    /** Sentido que o app quer (true = olhando para a esquerda). A virada passa a ser comandada por este animator. */
    fun setFlip(left: Boolean) {
        if (!flipInit) {
            flipInit = true; flipTarget = left; flipShown = left
            return
        }
        if (left != flipTarget) {
            flipTarget = left
            if (reducedMotion) flipShown = left else turnT = 0f
        }
    }

    fun update(dtRaw: Float, name: String, tState: Float) {
        val dt = dtRaw.coerceIn(0f, MAX_DT)
        val nm = if (reducedMotion) MascotClipNames.IDLE else PuppetStates.efetivo(name, perfil)
        val ts = if (reducedMotion) 0f else tState
        if (!started) {
            started = true
            state = nm
        } else if (nm != state) {
            prev.set(raw)
            blendT = 0f
            // decolar/pousar é mais lento que as trocas comuns
            blendDur = if (nm == MascotClipNames.FLY || state == MascotClipNames.FLY) BLEND_FLY_SEC else BLEND_SEC
            state = nm
        }
        stateTime = ts
        if (!reducedMotion) clock += dt

        PuppetStates.sample(state, ts, input, target, perfil)
        if (blendT < blendDur) {
            blendT += dt
            raw.lerp(prev, target, PuppetRig.smooth01(blendT / blendDur))
        } else raw.set(target)
        // peso do ciclo fechado: rampa linear (chega a exatamente 1 e a exatamente 0)
        val gStep = dt / GAIT_RAMP_SEC
        gaitW = if (PuppetStates.isGait(state)) min(1f, gaitW + gStep) else max(0f, gaitW - gStep)
        pose.set(raw)

        if (flipInit) {
            pose.flipDriven = true
            pose.flipDisp = if (flipShown) -1f else 1f
        }
        if (reducedMotion) {
            pose.eyeGlow = raw.eyeGlow
            return
        }
        followThrough(dt)
        secondary(dt)
        perfil.amp.apply(pose, state)
        turning(dt)
        pose.eyeClosed = max(raw.eyeClosed, blinker.at(clock))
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
        val free = 1f - PuppetRig.smooth01(gaitW)
        pose.headDx += ((px - qx) * LAG_GAIN).coerceIn(-lim, lim) * free
        pose.headDy += ((py - qy) * LAG_GAIN).coerceIn(-lim, lim) * free
    }

    private fun spring(i: Int, target: Float, hz: Float, zeta: Float, h: Float) {
        val k = (TAU * hz) * (TAU * hz)
        val c = 2f * zeta * TAU * hz
        sv[i] += (k * (target - sp[i]) - c * sv[i]) * h
        sp[i] += sv[i] * h
    }

    /** Respiração, cauda, asas e inclinação da cabeça: osciladores por humor + inércia do corpo. */
    private fun secondary(dt: Float) {
        val md = PuppetStates.mood(state)
        val tgt = floatArrayOf(md.breathHz, md.breath, md.tailAmp, md.tailHz, md.wingAmp, md.wingHz, md.fold, md.headDown, md.tailDroop, md.nerv)
        if (!moodInit) { for (i in m.indices) m[i] = tgt[i]; moodInit = true }
        val k = 1f - exp(-dt / MOOD_TAU)
        for (i in m.indices) m[i] += (tgt[i] - m[i]) * k
        phBreath += TAU * m[0] * dt
        phTail += TAU * m[3] * dt
        phWing += TAU * m[5] * dt
        phHead += TAU * 0.21f * dt

        // velocidade do corpo (para a inércia): topo do tronco em px/s
        val hc = meta.alturaTronco.toFloat()
        val qx = raw.sway + raw.lean * hc
        val qy = -(raw.lift + raw.stretch * hc)
        if (!motionInit) { lastQx = qx; lastQy = qy; motionInit = true }
        val inv = if (dt > 1e-4f) 1f / dt else 0f
        val bvx = ((qx - lastQx) * inv).coerceIn(-300f, 300f)
        val bvy = ((qy - lastQy) * inv).coerceIn(-400f, 400f) // negativo = subindo
        lastQx = qx; lastQy = qy

        // peso dos osciladores livres: 0 em andar/voar (tudo vem da fase do ciclo, que fecha em loop)
        val free = 1f - PuppetRig.smooth01(gaitW)

        // --- respiração: inspira um pouco mais rápido que expira; o peito escala, o tronco sobe de leve ---
        val b = sin(phBreath) + 0.18f * sin(2f * phBreath + 0.6f)
        pose.breath = raw.breath + free * m[1] * b
        pose.stretch += free * perfil.breathStretch * m[1] * b

        // --- molas (substeps) ---
        val steps = ceil(dt / SUBSTEP).toInt().coerceIn(1, 12)
        val h = dt / steps
        val headTarget = free * (raw.headLean * 1.0f + m[7] + 0.018f * sin(phHead) + 0.020f * sin(phBreath - 0.7f) * (m[1] / 0.03f) - bvx * 0.0006f)
        val upv = -bvy // positivo = subindo
        repeat(steps) {
            spring(SP_HEAD, headTarget, 2.3f, 0.30f, h)
            spring(SP_MANE, free * (-sp[SP_HEAD] * 1.1f - bvx * 0.0006f + 0.04f * m[9] * sin(phTail * 2.3f)), 1.8f, 0.22f, h)
            spring(SP_WING, free * (-upv * 0.0006f).coerceIn(-0.22f, 0.22f), 2.2f, 0.28f, h)
            spring(SP_T1, free * (-bvx * 0.0004f - upv * 0.0005f).coerceIn(-0.22f, 0.22f), 2.0f, 0.30f, h)
            spring(SP_T2, sp[SP_T1] * 0.7f, 2.0f, 0.30f, h)
            spring(SP_T3, sp[SP_T2] * 0.7f, 2.0f, 0.30f, h)
            spring(SP_T4, sp[SP_T3] * 0.7f, 2.0f, 0.30f, h)
        }
        pose.headAng = raw.headAng + sp[SP_HEAD]
        pose.neck = raw.neck + 0.35f * sp[SP_HEAD] - free * 0.02f * sin(phBreath - 0.3f)
        pose.headAng -= raw.headStretch * 0.5f
        pose.mane = raw.mane + sp[SP_MANE]

        // --- asas: bater/ondular com a ponta e a asa da frente atrasadas; recolhimento pelo humor ---
        val boost = max(0f, raw.wing - 1.5f) * 0.012f
        val amp = m[4] + boost
        val ww = phWing
        pose.wingA = raw.wingA + free * (amp * (sin(ww) + 0.35f * sin(2f * ww + 1f)) + 0.012f) + sp[SP_WING]
        pose.wingTip = raw.wingTip + free * amp * 1.15f * sin(ww - 1.05f) + sp[SP_WING] * 0.7f
        pose.wingF = raw.wingF + free * amp * 1.25f * sin(ww - 0.55f) - sp[SP_WING] * 0.9f
        pose.wingFold = m[6] * free

        // --- cauda: onda com defasagem por segmento (mais amplitude na ponta) + inércia + postura do humor ---
        val ta = m[2]
        val lag = 0.85f
        val dr = free * m[8]
        pose.tail1 = raw.tail1 + free * 0.30f * ta * sin(phTail) + sp[SP_T1] + dr * 0.2f
        pose.tail2 = raw.tail2 + free * 0.60f * ta * sin(phTail - lag) + sp[SP_T2] * 0.6f + dr * 0.3f
        pose.tail3 = raw.tail3 + free * 0.95f * ta * sin(phTail - 2f * lag) + sp[SP_T3] * 0.6f + dr * 0.5f
        pose.tail4 = raw.tail4 + free * 1.25f * ta * sin(phTail - 3f * lag) + sp[SP_T4] * 0.6f + dr * 0.6f
        // serpente: a cadeia do corpo ondula (a onda viaja da cabeça à cauda); amplitude e ritmo pelo humor
        for (i in 0 until PuppetPose.SEGS) pose.seg[i] = raw.seg[i] + free * ta * (0.8f + 0.12f * i) * sin(phTail - lag * 1.1f * i) + dr * 0.15f
    }

    /** Virada limpa: achata a largura, espelha no meio e volta, com um pequeno pulo e bank. */
    private fun turning(dt: Float) {
        if (!flipInit) return
        if (turnT < TURN_SEC) {
            turnT += dt
            val u = (turnT / TURN_SEC).coerceIn(0f, 1f)
            if (u >= 0.5f) flipShown = flipTarget
            val s = sin(PI.toFloat() * u)
            pose.turn = 1f - 0.62f * s
            pose.lift += 5f * s
            pose.stretch += 0.03f * s
        } else flipShown = flipTarget
        pose.flipDriven = true
        pose.flipDisp = if (flipShown) -1f else 1f
    }

    /** Piscar com intervalos irregulares: o próximo piscar vem 2 a 6 s depois (aleatório determinístico), 25% duplos. */
    internal class Blinker(private val seed: Int) {
        private var idx = 0
        private var start = 0f
        private var double = false

        init { schedule(0f) }

        private fun schedule(from: Float) {
            start = from + MIN_GAP + hash01(idx, seed * 31 + 5) * (MAX_GAP - MIN_GAP)
            double = hash01(idx, seed * 31 + 17) < 0.25f
        }

        /** Quanto o olho fecha (0..1) em [clock]; avança a agenda quando o piscar termina. */
        fun at(clock: Float): Float {
            while (clock > start + blinkEnd(double)) {
                val s = start
                idx++
                schedule(s + blinkEnd(double))
            }
            val x = clock - start
            var v = blinkAt(x)
            if (double) v = max(v, blinkAt(x - 0.26f))
            return v
        }

        private fun blinkEnd(d: Boolean) = if (d) 0.26f + BLINK_CLOSE + BLINK_OPEN else BLINK_CLOSE + BLINK_OPEN
    }

    companion object {
        const val BLEND_SEC = 0.2f
        const val BLEND_FLY_SEC = 0.55f
        private const val GAIT_RAMP_SEC = 0.45f
        private const val MAX_DT = 0.05f
        private const val SUBSTEP = 1f / 120f
        private const val TAU = (2.0 * PI).toFloat()
        private const val MOOD_TAU = 0.45f
        private const val TURN_SEC = 0.26f
        private const val SP_HEAD = 0
        private const val SP_MANE = 1
        private const val SP_WING = 2
        private const val SP_T1 = 3
        private const val SP_T2 = 4
        private const val SP_T3 = 5
        private const val SP_T4 = 6
        private const val SP_N = 7

        /** Mola da cabeça: ~2,4 Hz, amortecimento 0,30 (dá 1 ou 2 oscilações visíveis). */
        private const val SPRING_K = 220f
        private val SPRING_C = 2f * 0.30f * kotlin.math.sqrt(SPRING_K)
        private const val LAG_GAIN = 0.85f
        private const val LAG_LIMIT = 0.10f

        /** Duração de um piscar (s): fecha em 0,07 e abre em 0,11. */
        private const val BLINK_CLOSE = 0.07f
        private const val BLINK_OPEN = 0.11f
        private const val MIN_GAP = 2f
        private const val MAX_GAP = 6f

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

        /** Quanto o piscar fecha o olho em [clock] (0..1), da agenda com [seed]. Para testes (o animator usa a agenda incremental). */
        fun blink(clock: Float, seed: Int = 7): Float {
            if (clock < 0f) return 0f
            return Blinker(seed).at(clock)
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
