package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.max

/*
 * Lógica PURA de animação do mascote 2D (sem Android / Compose): tudo é função do tempo acumulado, então dá para
 * testar com JUnit simples. O movimento do corpo vem dos clipes do sprite ([MascotClipPlayer]); aqui ficam só o que o
 * app faz POR CIMA do sprite: pop de entrada/saída, squash & stretch do toque e o espelho (flipX) do arrasto. Não existe
 * rotação (nem 3D nem 2D): o personagem só vira de lado espelhando o sprite.
 */

/** Humor do mês, que muda o "temperamento" do idle. */
enum class MascotMood {
    NEUTRAL,

    /** Saldo positivo: mais animado, pulinhos frequentes. */
    HAPPY,

    /** Lento e cabisbaixo. Só no "Testar animação": nenhum caminho de finanças produz SAD (o treinador nunca dá bronca). */
    SAD,

    /** Há lançamentos pendentes: de vez em quando olha/inclina para o lado, chamando atenção. */
    ATTENTION,

    /** Mês apertado (faixa "recomeçando" ou saldo negativo): tranquilo, acolhedor; de vez em quando "pensa" junto. */
    CALMO,
    ;

    companion object {
        fun of(month: MascotMonth): MascotMood = of(month.incomeCents, month.expenseCents, month.pendingCount)

        fun of(incomeCents: Long, expenseCents: Long, pendingCount: Int): MascotMood = when {
            pendingCount > 0 -> ATTENTION
            incomeCents - expenseCents > 0 -> HAPPY
            incomeCents - expenseCents < 0 -> CALMO
            else -> NEUTRAL
        }

        /**
         * Humor a partir do índice de saúde do treinador ([faixa] = nome da FaixaSaude) e da fila "A revisar". Usado no
         * mês corrente quando há painel; [of] fica para os meses passados.
         */
        fun doTreinador(faixa: String, pendentes: Int): MascotMood = when {
            pendentes > 0 -> ATTENTION
            faixa == "FLORESCENDO" || faixa == "EQUILIBRADO" -> HAPPY
            faixa == "CUIDANDO" -> NEUTRAL
            faixa == "RECOMECANDO" -> CALMO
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

    /** Passa de 1 (até ~1.1) e volta: usado no pop de entrada. */
    fun outBack(x: Float): Float { val k = clamp01(x) - 1f; return 1f + C3 * k * k * k + C1 * k * k }

    /** Recua um pouco antes de ir (antecipação): usado na saída. */
    fun inBack(x: Float): Float { val k = clamp01(x); return C3 * k * k * k - C1 * k * k }

    /** Oscilação amortecida que parte de 1 e assenta em 0 (assentamento elástico). */
    fun damped(tau: Float, decay: Float, freqHz: Float): Float =
        exp(-decay * tau) * cos((2.0 * PI * freqHz * tau).toFloat())
}

/**
 * Resultado de um quadro, aplicado sobre o sprite 2D. Objeto mutável reaproveitado para não alocar a cada frame.
 * Não há pitch/yaw/roll/scaleZ: o player é 2D.
 */
class MascotPose {
    /** Subida do corpo em frações do lado do quadro (0 = no chão, positivo = sobe). */
    var offsetY = 0f

    /** Squash & stretch em torno dos pés (1 = tamanho do sprite; fora de 1 só durante pop/toque). */
    var scaleX = 1f
    var scaleY = 1f

    /** Espelho horizontal: o sprite olha para a direita; true = olha para a esquerda (scaleX = -1 no desenho). */
    var flipX = false

    /** 0 = invisível, 1 = opaco. */
    var alpha = 1f

    /** Brilho branco somado ao sprite (0 = nenhum): clarão da entrada e da saída. */
    var glow = 0f
}

/**
 * Pose por cima do sprite. Uso: a cada frame `update(dt)` e aplique a pose devolvida.
 * - Entrada: pop de escala elástico (0 -> 1.1 -> 1) com fade e clarão; saída: antecipa, encolhe e some (veja [startExit]).
 * - Toque: um squash & stretch amortecido (sem pulo e sem giro; o pulo vem do clipe "feliz").
 * - Arrasto horizontal: passando de [flipThreshold] para um lado o mascote espelha para olhar para esse lado; solto, volta
 *   a olhar para a direita depois de [FACE_RETURN_SEC].
 */
class MascotAnimator {

    /** "Remover animações" do sistema: sem pop/squash (aparece e some só com fade curto); o espelho continua (é instantâneo). */
    var reducedMotion: Boolean = false

    /** Deslocamento horizontal acumulado (no mesmo unidade que [dragMove]) que vira o mascote de lado. */
    var flipThreshold: Float = DEFAULT_FLIP_THRESHOLD

    /** Quantos toques viraram squash. */
    var tapCount = 0
        private set

    val isExiting: Boolean get() = exitStart != null || exitPending
    val isDragging: Boolean get() = dragging

    /** A saída terminou (invisível): hora de trocar o sprite. */
    val isExitFinished: Boolean get() = exitStart?.let { t - it >= exitDuration() } ?: false

    /** Entrada concluída e sem saída em curso: nada mais se move sozinho (útil para parar o laço com "remover animações"). */
    val isSettled: Boolean get() = started && t - enterStart >= enterDuration() && exitStart == null && !exitPending && !tapActive()

    /** Olhando para a esquerda (sprite espelhado). */
    val isFlipped: Boolean get() = flipped

    private val pose = MascotPose()
    private var t = 0f
    private var started = false
    private var enterStart = 0f
    private var exitStart: Float? = null
    private var exitPending = false

    private var tapStart = -10f
    private var tapPending = false

    private var dragging = false
    private var dragAcc = 0f
    private var flipped = false
    private var faceReturnAt = Float.MAX_VALUE

    /** Toque no mascote: squash & stretch. Ignorado durante a saída. */
    fun tap() { tapPending = true }

    /** Começa a animação de saída. Quando [isExitFinished], troque o sprite. */
    fun startExit() { exitPending = true }

    fun dragBegin() {
        dragging = true
        dragAcc = 0f
        faceReturnAt = Float.MAX_VALUE
    }

    /** Acumula o deslocamento horizontal do dedo (positivo = direita). */
    fun dragMove(dx: Float) {
        if (!dragging) return
        dragAcc += dx
        if (dragAcc >= flipThreshold) {
            flipped = false
            dragAcc = 0f
        } else if (dragAcc <= -flipThreshold) {
            flipped = true
            dragAcc = 0f
        }
    }

    /** Solta: o lado escolhido fica por [FACE_RETURN_SEC] e volta a olhar para a direita. */
    fun dragEnd() {
        if (!dragging) return
        dragging = false
        dragAcc = 0f
        if (flipped) faceReturnAt = t + FACE_RETURN_SEC
    }

    fun update(dtRaw: Float): MascotPose {
        val dt = dtRaw.coerceIn(0f, MAX_DT)
        t += dt
        if (!started) {
            started = true
            enterStart = t
        }
        if (exitPending && exitStart == null) {
            exitStart = t
            exitPending = false
        }
        if (tapPending) {
            tapPending = false
            if (exitStart == null && !reducedMotion) {
                tapStart = t
                tapCount++
            }
        }
        if (!dragging && flipped && t >= faceReturnAt) {
            flipped = false
            faceReturnAt = Float.MAX_VALUE
        }

        var uniform = 1f
        var alpha = 1f
        var glow = 0f
        var offset = 0f
        val enterU = (t - enterStart) / enterDuration()
        if (enterU < 1f) {
            if (reducedMotion) {
                alpha = Ease.smoothstep(enterU)
            } else {
                uniform = max(MIN_SCALE, Ease.outBack(enterU))
                alpha = Ease.smoothstep(enterU / 0.45f)
                glow = ENTER_GLOW * (1f - Ease.outCubic(enterU))
            }
        }
        exitStart?.let { es ->
            val u = ((t - es) / exitDuration()).coerceIn(0f, 1f)
            if (reducedMotion) {
                alpha *= 1f - Ease.smoothstep(u)
            } else {
                uniform *= max(MIN_SCALE, 1f - Ease.inBack(u))
                alpha *= 1f - Ease.smoothstep((u - 0.25f) / 0.75f)
                glow = max(glow, EXIT_GLOW * Ease.smoothstep(u))
                offset = EXIT_RISE * Ease.inCubic(u)
            }
        }

        // squash & stretch do toque (volume preservado): comprime e estica, assentando em ~0,6 s
        var sy = 1f
        val tau = t - tapStart
        if (tau in 0f..TAP_DURATION) {
            sy = 1f - TAP_SQUASH * Ease.damped(tau, TAP_DECAY, TAP_FREQ)
        }
        val sx = 1f / sy // área 2D preservada (squash & stretch)

        val p = pose
        p.offsetY = offset
        p.scaleX = sx * uniform
        p.scaleY = sy * uniform
        p.flipX = flipped
        p.alpha = alpha
        p.glow = glow
        return p
    }

    private fun tapActive() = t - tapStart in 0f..TAP_DURATION

    private fun enterDuration() = ENTER_DURATION
    private fun exitDuration() = if (reducedMotion) EXIT_DURATION_REDUCED else EXIT_DURATION

    companion object {
        const val ENTER_DURATION = 0.45f
        const val EXIT_DURATION = 0.28f
        const val EXIT_DURATION_REDUCED = 0.12f
        const val MIN_SCALE = 0.001f
        const val FACE_RETURN_SEC = 2.5f
        const val DEFAULT_FLIP_THRESHOLD = 36f
        const val TAP_DURATION = 0.6f
        private const val TAP_SQUASH = 0.14f
        private const val TAP_DECAY = 8f
        private const val TAP_FREQ = 2.4f
        private const val ENTER_GLOW = 0.55f
        private const val EXIT_GLOW = 0.5f
        private const val EXIT_RISE = 0.04f
        private const val MAX_DT = 0.05f
    }
}
