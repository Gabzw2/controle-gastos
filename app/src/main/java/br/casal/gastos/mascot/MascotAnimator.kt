package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.max
import kotlin.math.min
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.random.Random

/*
 * Lógica PURA de animação do mascote (sem Android / SceneView): tudo é função do tempo
 * acumulado, então dá para testar com JUnit simples. O MascotView só aplica a [MascotPose].
 */

/** Humor do mês, que muda o "temperamento" do idle. */
enum class MascotMood {
    NEUTRAL,

    /** Saldo positivo: mais animado, pulinhos frequentes. */
    HAPPY,

    /** Saldo negativo: lento e cabisbaixo (inclinado para frente). */
    SAD,

    /** Há lançamentos pendentes: de vez em quando olha/inclina para o lado, chamando atenção. */
    ATTENTION,
    ;

    companion object {
        fun of(month: MascotMonth): MascotMood = of(month.incomeCents, month.expenseCents, month.pendingCount)

        fun of(incomeCents: Long, expenseCents: Long, pendingCount: Int): MascotMood = when {
            pendingCount > 0 -> ATTENTION
            incomeCents - expenseCents > 0 -> HAPPY
            incomeCents - expenseCents < 0 -> SAD
            else -> NEUTRAL
        }
    }
}

/** Curvas de easing (entrada e saída em [0,1]; [outBack]/[inBack] passam um pouco de [0,1]). */
object Ease {
    private const val C1 = 1.70158f
    private const val C3 = C1 + 1f

    fun clamp01(x: Float): Float = if (x < 0f) 0f else if (x > 1f) 1f else x
    fun mix(a: Float, b: Float, t: Float): Float = a + (b - a) * t

    fun inOutSine(x: Float): Float = (-(cos(PI * clamp01(x)) - 1.0) / 2.0).toFloat()
    fun outCubic(x: Float): Float { val k = 1f - clamp01(x); return 1f - k * k * k }
    fun inCubic(x: Float): Float { val k = clamp01(x); return k * k * k }
    fun inOutCubic(x: Float): Float {
        val k = clamp01(x)
        return if (k < 0.5f) 4f * k * k * k else { val m = -2f * k + 2f; 1f - m * m * m / 2f }
    }

    fun smoothstep(x: Float): Float { val k = clamp01(x); return k * k * (3f - 2f * k) }

    /** Passa de 1 (até ~1.1) e volta: usado no giro do toque e no pop de entrada. */
    fun outBack(x: Float): Float { val k = clamp01(x) - 1f; return 1f + C3 * k * k * k + C1 * k * k }

    /** Recua um pouco antes de ir (antecipação): usado na saída. */
    fun inBack(x: Float): Float { val k = clamp01(x); return C3 * k * k * k - C1 * k * k }

    /** Oscilação amortecida que parte de 1 e assenta em 0 (assentamento elástico). */
    fun damped(tau: Float, decay: Float, freqHz: Float): Float =
        exp(-decay * tau) * cos((2.0 * PI * freqHz * tau).toFloat())
}

/** Resultado de um quadro. Objeto mutável reaproveitado para não alocar a cada frame. */
class MascotPose {
    /** Deslocamento vertical (unidades do mundo), 0 = no chão. */
    var offsetY = 0f
    var scaleX = 1f
    var scaleY = 1f
    var scaleZ = 1f

    /** Graus. Yaw positivo vira a frente para a direita da tela. */
    var yawDeg = 0f

    /** Graus. Positivo = inclina para a frente (cabisbaixo). */
    var pitchDeg = 0f
    var rollDeg = 0f

    /** 1 = olhos abertos; 0.1 = piscando. Aplicado aos nós "olho_e"/"olho_d", se existirem. */
    var eyeScaleY = 1f
}

enum class MascotPhase { IDLE, ANTICIPATE, AIR, LAND }

/**
 * Máquina de estados + curvas. Uso: a cada frame `update(dt)` e aplique a pose devolvida.
 * Toda aleatoriedade vem do [random] (injete um seed nos testes).
 */
class MascotAnimator(private val random: Random = Random.Default) {

    var mood: MascotMood = MascotMood.NEUTRAL
        set(value) {
            if (field != value) {
                field = value
                moodChanged = true
            }
        }

    /** "Remover animações" do sistema: só uma respiração mínima, sem pulos/piscadas/pop. */
    var reducedMotion: Boolean = false

    /**
     * Modelo com esqueleto e clipes glTF ("idle", "feliz"...): o movimento do corpo vem dos clipes
     * (veja [MascotClipPlayer]); aqui ficam só entrada/saída, arrasto com inércia e o piscar.
     */
    var skeletal: Boolean = false

    /** Fase do pulo atual (útil para testes e para a sombra). */
    val phase: MascotPhase
        get() {
            val j = jump ?: return MascotPhase.IDLE
            val tau = t - j.start
            return when {
                tau < ANTICIPATE -> MascotPhase.ANTICIPATE
                tau < ANTICIPATE + j.airTime -> MascotPhase.AIR
                else -> MascotPhase.LAND
            }
        }

    /** Quantos pulinhos de idle já aconteceram / quantos toques viraram pulo. */
    var hopCount = 0
        private set
    var tapJumpCount = 0
        private set

    val isExiting: Boolean get() = exitStart != null || exitPending
    val isDragging: Boolean get() = dragging

    private val pose = MascotPose()
    private var t = 0f
    private var started = false
    private var moodChanged = false

    // parâmetros de humor suavizados
    private var speed = 1f
    private var hopFreq = 1f
    private var hopHeight = 1f
    private var breathAmp = 0.018f
    private var swayAmp = 1f
    private var leanDeg = 0f

    // fases acumuladas (evita saltos quando a velocidade muda)
    private var breathPhase = 0f
    private var swayPhaseA = 1.3f
    private var swayPhaseB = 0.4f
    private var swayPhaseC = 2.1f

    // agenda
    private var nextHopAt = 0f
    private var nextBlinkAt = 0f
    private var nextLookAt = 0f

    private var jump: Jump? = null
    private var look: Look? = null
    private var blinkStart = -10f
    private var blinkDouble = false

    // entrada / saída
    private var enterStart = 0f
    private var exitStart: Float? = null
    private var exitPending = false

    // toque / arrasto
    private var tapPending = false
    private var dragging = false
    private var dragDeltaPending = 0f
    private var dragVelEstimate = 0f
    private var dragYaw = 0f
    private var dragVel = 0f

    private class Jump(
        val start: Float,
        val height: Float,
        val airTime: Float,
        val spinDeg: Float,
        val squat: Float,
        val landSquash: Float,
        val boing: Float,
        val isTap: Boolean,
    ) {
        val total: Float get() = ANTICIPATE + airTime + LAND
    }

    private class Look(val start: Float, val side: Float)

    /** Pede um pulo feliz com giro (tocar no mascote). Ignorado no meio de outro pulo. */
    fun tap() { tapPending = true }

    /** Começa a animação de saída (encolhe com giro). Depois disso, troque o modelo. */
    fun startExit() { exitPending = true }

    fun dragBegin() {
        dragging = true
        dragDeltaPending = 0f
        dragVelEstimate = 0f
        dragVel = 0f
    }

    /** Acumula o deslocamento em graus; é aplicado no próximo [update]. */
    fun dragMove(deltaDeg: Float) { dragDeltaPending += deltaDeg }

    /** Solta: segue com inércia e volta suavemente para a frente. */
    fun dragEnd() {
        if (!dragging) return
        dragging = false
        dragYaw += dragDeltaPending
        dragDeltaPending = 0f
        if (reducedMotion) {
            dragYaw = 0f
            dragVel = 0f
        } else {
            dragVel = dragVelEstimate.coerceIn(-MAX_FLING, MAX_FLING)
        }
    }

    fun update(dtRaw: Float): MascotPose {
        val dt = dtRaw.coerceIn(0f, MAX_DT)
        t += dt
        if (!started) {
            started = true
            enterStart = t
            nextHopAt = t + ENTER_DURATION + random.nextFloat(1.5f, 3.5f)
            nextBlinkAt = t + random.nextFloat(1f, 3f)
            nextLookAt = t + random.nextFloat(2f, 4f)
        }
        if (exitPending && exitStart == null) {
            exitStart = t
            exitPending = false
        }
        updateDrag(dt)
        return when {
            reducedMotion -> updateReduced(dt)
            skeletal -> updateSkeletal(dt)
            else -> updateFull(dt)
        }
    }

    // ---------------------------------------------------------------- esqueleto (clipes glTF)

    private fun updateSkeletal(dt: Float): MascotPose {
        val entering = t - enterStart < ENTER_DURATION
        val exiting = exitStart != null
        jump = null
        look = null
        tapPending = false
        if (t >= nextBlinkAt && !exiting) {
            blinkStart = t
            blinkDouble = random.nextFloat() < 0.25f
            nextBlinkAt = t + (if (blinkDouble) 0.5f else 0.2f) + random.nextFloat(2f, 6f)
        }
        var uniform = 1f
        var yaw = 0f
        if (entering) {
            val u = (t - enterStart) / ENTER_DURATION
            uniform *= max(MIN_SCALE, Ease.outBack(u))
            yaw += -140f * (1f - Ease.outCubic(u))
        }
        exitStart?.let { es ->
            val u = (t - es) / EXIT_DURATION
            uniform *= max(MIN_SCALE, 1f - Ease.inBack(u))
            yaw += 220f * Ease.inCubic(u)
        }
        val p = pose
        p.offsetY = 0f
        p.scaleX = uniform
        p.scaleY = uniform
        p.scaleZ = uniform
        p.yawDeg = yaw + dragYaw
        p.pitchDeg = 0f
        p.rollDeg = 0f
        p.eyeScaleY = eyeScale()
        return p
    }

    // ---------------------------------------------------------------- reduzido

    private fun updateReduced(dt: Float): MascotPose {
        breathPhase += dt * TWO_PI / 6f
        val sy = 1f + 0.006f * sin(breathPhase)
        val p = pose
        p.offsetY = 0f
        p.scaleY = sy
        p.scaleX = 1f / sqrt(sy)
        p.scaleZ = p.scaleX
        p.yawDeg = dragYaw
        p.pitchDeg = 0f
        p.rollDeg = 0f
        p.eyeScaleY = 1f
        jump = null
        look = null
        tapPending = false
        if (exitStart != null) {
            p.scaleX = MIN_SCALE; p.scaleY = MIN_SCALE; p.scaleZ = MIN_SCALE
        }
        return p
    }

    // ------------------------------------------------------------------- cheio

    private fun updateFull(dt: Float): MascotPose {
        updateMood(dt)

        breathPhase += dt * speed * TWO_PI / 3.4f
        swayPhaseA += dt * speed * TWO_PI / 7.1f
        swayPhaseB += dt * speed * TWO_PI / 5.3f
        swayPhaseC += dt * speed * TWO_PI / 4.3f

        val entering = t - enterStart < ENTER_DURATION
        val exiting = exitStart != null

        // ---- agenda de eventos
        var j = jump
        if (j != null && t - j.start >= j.total) {
            jump = null
            j = null
            nextHopAt = t + random.nextFloat(4f, 8f) / max(hopFreq, 0.05f)
        }
        if (tapPending) {
            tapPending = false
            if (!exiting && !dragging && (j == null || (t - j.start) > j.total - 0.45f)) {
                j = Jump(t, 0.30f, 0.62f, 360f, 0.22f, 0.20f, 0.08f, true)
                jump = j
                tapJumpCount++
            }
        }
        if (moodChanged) {
            moodChanged = false
            nextHopAt = min(nextHopAt, t + random.nextFloat(4f, 8f) / max(hopFreq, 0.05f))
            nextLookAt = min(nextLookAt, t + random.nextFloat(1.5f, 3f))
        }
        if (j == null && !dragging && !exiting && !entering && t >= nextHopAt) {
            val h = random.nextFloat(0.10f, 0.16f) * hopHeight
            j = Jump(t, h, 0.32f + 1.1f * h, 0f, 0.14f, 0.14f, 0f, false)
            jump = j
            hopCount++
        }
        if (mood == MascotMood.ATTENTION && look == null && !exiting && !entering && t >= nextLookAt) {
            look = Look(t, if (random.nextBoolean()) 1f else -1f)
            nextLookAt = t + LOOK_DURATION + random.nextFloat(4f, 8f)
        }
        look?.let { if (t - it.start >= LOOK_DURATION) look = null }
        if (t >= nextBlinkAt && !exiting) {
            blinkStart = t
            blinkDouble = random.nextFloat() < 0.25f
            nextBlinkAt = t + (if (blinkDouble) 0.5f else 0.2f) + random.nextFloat(2f, 6f)
        }

        // ---- respiração com squash & stretch (volume preservado)
        var sy = 1f + breathAmp * sin(breathPhase)
        var offsetY = 0f
        var spin = 0f
        var pop = 0f
        var pitch = leanDeg + 1.4f * swayAmp * sin(swayPhaseC)
        var yaw = 6f * swayAmp * sin(swayPhaseA)
        var roll = 2.2f * swayAmp * sin(swayPhaseB)

        // ---- pulo
        if (j != null) {
            val tau = t - j.start
            val air = j.airTime
            when {
                tau < ANTICIPATE -> {
                    val p = Ease.inOutSine(tau / ANTICIPATE)
                    sy *= 1f - j.squat * p
                    pitch += 5f * p
                }
                tau < ANTICIPATE + air -> {
                    val u = (tau - ANTICIPATE) / air
                    offsetY = j.height * 4f * u * (1f - u)
                    val c = cos(PI * u).toFloat()
                    val stretch = 1f + 0.10f * c * c
                    val blend = Ease.outCubic(u / 0.12f)
                    sy *= Ease.mix(1f - j.squat, stretch, blend)
                    spin = j.spinDeg * Ease.outBack(u)
                    pop = j.boing * sin(PI * u).toFloat()
                    pitch += 5f * (1f - Ease.outCubic(u / 0.3f))
                }
                else -> {
                    val l = tau - ANTICIPATE - air
                    val spring = 1f - j.landSquash * Ease.damped(l, LAND_DECAY, LAND_FREQ)
                    sy *= Ease.mix(1.10f, spring, Ease.outCubic(l / 0.05f))
                    spin = j.spinDeg
                    pop = j.boing * exp(-7f * l) * sin((2.0 * PI * 2.0 * l).toFloat()) * 0.6f
                    pitch += 3f * exp(-6f * l) * sin((2.0 * PI * 2.0 * l).toFloat())
                }
            }
        }

        // ---- olhar para o lado (pendentes)
        look?.let {
            val tau = t - it.start
            val rise = Ease.inOutCubic(tau / 0.45f)
            val fall = Ease.inOutCubic((LOOK_DURATION - tau) / 0.55f)
            val e = min(rise, fall)
            yaw += it.side * 24f * e
            roll += -it.side * 7f * e
            pitch += 3f * e
        }

        // ---- entrada (pop elástico 0 -> 1.1 -> 1) e saída (encolhe com giro)
        var uniform = 1f
        if (entering) {
            val u = (t - enterStart) / ENTER_DURATION
            uniform *= max(MIN_SCALE, Ease.outBack(u))
            yaw += -140f * (1f - Ease.outCubic(u))
        }
        exitStart?.let { es ->
            val u = (t - es) / EXIT_DURATION
            uniform *= max(MIN_SCALE, 1f - Ease.inBack(u))
            yaw += 220f * Ease.inCubic(u)
        }
        uniform *= 1f + pop

        val p = pose
        p.offsetY = offsetY
        p.scaleY = sy * uniform
        val sxz = 1f / sqrt(sy)
        p.scaleX = sxz * uniform
        p.scaleZ = sxz * uniform
        p.yawDeg = yaw + spin + dragYaw
        p.pitchDeg = pitch
        p.rollDeg = roll
        p.eyeScaleY = eyeScale()
        return p
    }

    private fun eyeScale(): Float {
        val tau = t - blinkStart
        var v = blink(tau)
        if (blinkDouble) v = max(v, blink(tau - (BLINK_DURATION + 0.10f)))
        return 1f - 0.9f * v
    }

    /** 0 = aberto, 1 = fechado; desce e sobe em ~120 ms com easing. */
    private fun blink(tau: Float): Float {
        if (tau < 0f || tau >= BLINK_DURATION) return 0f
        val x = tau / BLINK_DURATION
        val tri = 1f - abs(2f * x - 1f)
        return Ease.inOutSine(tri)
    }

    private fun updateMood(dt: Float) {
        val tp = targetFor(mood)
        val k = 1f - exp(-MOOD_RATE * dt)
        speed = Ease.mix(speed, tp.speed, k)
        hopFreq = Ease.mix(hopFreq, tp.hopFreq, k)
        hopHeight = Ease.mix(hopHeight, tp.hopHeight, k)
        breathAmp = Ease.mix(breathAmp, tp.breathAmp, k)
        swayAmp = Ease.mix(swayAmp, tp.swayAmp, k)
        leanDeg = Ease.mix(leanDeg, tp.leanDeg, k)
    }

    private class MoodTarget(
        val speed: Float,
        val hopFreq: Float,
        val hopHeight: Float,
        val breathAmp: Float,
        val swayAmp: Float,
        val leanDeg: Float,
    )

    private fun targetFor(m: MascotMood) = when (m) {
        MascotMood.NEUTRAL -> MoodTarget(1f, 1f, 1f, 0.018f, 1f, 0f)
        MascotMood.HAPPY -> MoodTarget(1.25f, 1.7f, 1.3f, 0.024f, 1.2f, -2f)
        MascotMood.SAD -> MoodTarget(0.65f, 0.25f, 0.5f, 0.012f, 0.5f, 8f)
        MascotMood.ATTENTION -> MoodTarget(1.1f, 1f, 1f, 0.020f, 1f, 0f)
    }

    // ---------------------------------------------------------------- arrasto

    private fun updateDrag(dt: Float) {
        if (dragging) {
            val d = dragDeltaPending
            dragDeltaPending = 0f
            dragYaw += d
            if (dt > 0f) dragVelEstimate = Ease.mix(dragVelEstimate, d / max(dt, 0.004f), 0.35f)
            return
        }
        if (dragYaw == 0f && dragVel == 0f) return
        // mola amortecida em direção à frente (múltiplo de 360 mais próximo) com a velocidade de soltura
        val target = (dragYaw / 360f).roundToInt() * 360f
        val n = max(1, ceil(dt / SUBSTEP).toInt())
        val h = dt / n
        repeat(n) {
            val acc = -SPRING_K * (dragYaw - target) - SPRING_C * dragVel
            dragVel += acc * h
            dragYaw += dragVel * h
        }
        if (abs(dragVel) < 0.3f && abs(dragYaw - target) < 0.05f) {
            dragYaw = 0f
            dragVel = 0f
        }
    }

    companion object {
        const val ANTICIPATE = 0.18f
        const val LAND = 0.8f
        const val ENTER_DURATION = 0.55f
        const val EXIT_DURATION = 0.28f
        const val LOOK_DURATION = 1.9f
        const val BLINK_DURATION = 0.12f
        const val MIN_SCALE = 0.001f
        private const val MAX_DT = 0.05f
        private const val MAX_FLING = 720f
        private const val SUBSTEP = 1f / 120f
        private const val SPRING_K = 60f
        private const val SPRING_C = 12.4f
        private const val LAND_DECAY = 7f
        private const val LAND_FREQ = 2.2f
        private const val MOOD_RATE = 2.5f
        private const val TWO_PI = (2.0 * PI).toFloat()
    }

    private fun Random.nextFloat(from: Float, until: Float): Float = from + nextFloat() * (until - from)
}

/**
 * Câmera/estágio compartilhados entre o MascotView (3D) e a sombra/halo em Compose.
 * O modelo é normalizado para ~1 unidade e apoiado no chão em [GROUND_Y].
 */
object MascotStage {
    const val FOCAL_MM = 28.0
    const val CAMERA_DISTANCE = 2.0f
    const val ELEVATION_DEG = 10f
    const val TARGET_Y = 0.08f
    const val GROUND_Y = -0.45f
    const val MODEL_SIZE = 1f
    private const val SENSOR_HEIGHT_MM = 24.0

    val cameraY: Float get() = (CAMERA_DISTANCE * sin(Math.toRadians(ELEVATION_DEG.toDouble()))).toFloat()
    val cameraZ: Float get() = (CAMERA_DISTANCE * cos(Math.toRadians(ELEVATION_DEG.toDouble()))).toFloat()

    /** Altura visível (unidades do mundo) na distância da câmera. */
    val visibleHeight: Float get() = (CAMERA_DISTANCE * SENSOR_HEIGHT_MM / FOCAL_MM).toFloat()

    /** Posição vertical (0 = topo, 1 = base) do ponto do chão sob o mascote, no enquadramento. */
    fun groundScreenFraction(): Float {
        val cy = cameraY.toDouble()
        val cz = cameraZ.toDouble()
        var fy = TARGET_Y - cy
        var fz = -cz
        val len = sqrt(fy * fy + fz * fz)
        fy /= len; fz /= len
        val uy = -fz
        val uz = fy
        val vy = GROUND_Y - cy
        val vz = -cz
        val zc = vy * fy + vz * fz
        val yc = vy * uy + vz * uz
        val ndc = yc / (zc * (SENSOR_HEIGHT_MM / 2.0) / FOCAL_MM)
        return (0.5 - ndc / 2.0).toFloat()
    }
}
