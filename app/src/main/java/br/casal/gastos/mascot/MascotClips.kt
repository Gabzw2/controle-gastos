package br.casal.gastos.mascot

import kotlin.random.Random

/*
 * Lógica PURA (sem Android / Filament) que escolhe qual clipe glTF do esqueleto tocar a cada quadro.
 * Os modelos animados (tools/mascotes/animar_blender.py) trazem os clipes "idle", "feliz", "acenar",
 * "triste", "atencao" e "andar". O MascotView aplica o resultado com Animator.applyAnimation /
 * applyCrossFade. Modelos sem animações continuam usando a animação procedural do MascotAnimator.
 */

/** Nomes dos clipes gerados pelo pipeline do Blender (contrato com tools/mascotes/ANIMACOES.md). */
object MascotClipNames {
    const val IDLE = "idle"
    const val HAPPY = "feliz"
    const val WAVE = "acenar"
    const val SAD = "triste"
    const val ATTENTION = "atencao"
    const val WALK = "andar"

    // clipes de expressão (esqueleto_toon.py)
    const val TALK = "falar"
    const val THINK = "pensar"
    const val SURPRISED = "surpreso"
    const val CELEBRATE = "comemorar"
    const val SLEEP = "dormir"
    const val ANGRY = "bravo"
    const val SHY = "timido"

    /** Todos, na ordem do pipeline (a tela do mascote cria um chip "Testar animação" para cada). */
    val ALL = listOf(IDLE, HAPPY, WAVE, SAD, ATTENTION, WALK, TALK, THINK, SURPRISED, CELEBRATE, SLEEP, ANGRY, SHY)

    /** Clipes que o glb exporta em loop; os outros tocam uma vez. */
    private val LOOPING = setOf(IDLE, SAD, WALK, TALK, THINK, SLEEP)

    fun isLoop(name: String) = name in LOOPING

    /** Rótulo em português para os chips de teste. */
    fun label(name: String): String = when (name) {
        IDLE -> "Parado"
        HAPPY -> "Feliz"
        WAVE -> "Acenar"
        SAD -> "Triste"
        ATTENTION -> "Atenção"
        WALK -> "Andar"
        TALK -> "Falar"
        THINK -> "Pensar"
        SURPRISED -> "Surpreso"
        CELEBRATE -> "Comemorar"
        SLEEP -> "Dormir"
        ANGRY -> "Bravo"
        SHY -> "Tímido"
        else -> name
    }
}

/** Um clipe do modelo: índice no Animator do Filament e duração em segundos. */
class MascotClip(val index: Int, val durationSec: Float)

/** O que aplicar no quadro: clipe atual em [curTime] e, durante o crossfade, o anterior (alpha 0 = anterior, 1 = atual). */
class MascotClipFrame {
    var curIndex = 0
    var curTime = 0f
    var prevIndex = -1
    var prevTime = 0f
    var alpha = 1f
    val isCrossFading: Boolean get() = prevIndex >= 0 && alpha < 1f
}

class MascotClipPlayer(
    private val clips: Map<String, MascotClip>,
    private val random: Random = Random.Default,
) {
    var mood: MascotMood = MascotMood.NEUTRAL

    /**
     * O balão de fala está digitando: toca o clipe "falar" em loop (se o modelo tiver; senão segue o idle de sempre,
     * o "fallback atual"). Falar conta como atividade (acorda o mascote).
     */
    var talking: Boolean = false
        set(v) {
            if (v && !field) markActivity()
            field = v
        }

    /** "Remover animações" do sistema: congela no primeiro quadro do idle, sem clipes nem crossfade. */
    var reducedMotion: Boolean = false

    // estado dos clipes de expressão (declarados antes de currentName, que usa baseName() ao ser inicializado)
    private var pendingEvent: MascotEvent? = null
    private var pendingPreview: String? = null
    private var previewName: String? = null
    private var previewEnd = 0f
    private var lastActivityT = 0f
    private val tapTimes = ArrayList<Float>()

    /** Nome do clipe tocando agora (para testes e depuração). */
    var currentName: String = baseName()
        private set

    val hasAnyClip: Boolean get() = clips.isNotEmpty()

    private val frame = MascotClipFrame()
    private var t = 0f
    private var curTime = 0f
    private var curOneShot = false
    private var prevName: String? = null
    private var prevTime = 0f
    private var prevOneShot = false
    private var fadeT = FADE_DURATION
    private var tapPending = false
    private var started = false
    private var nextEventAt = 0f
    private var lastMood = mood

    /**
     * Toque no mascote: comemora com o clipe "feliz" (ignorado se já estiver comemorando). Toques repetidos e rápidos
     * ([SHY_TAPS] em [SHY_WINDOW] s) deixam o mascote "timido" (se o modelo tiver o clipe).
     */
    fun tap() { tapPending = true; markActivity() }

    /** Evento do app (gasto alto, ganho, meta...): toca o clipe mapeado em [MascotEvents] (ou o substituto, se faltar). */
    fun play(event: MascotEvent) { pendingEvent = event; markActivity() }

    /** Teste de animação: toca o clipe [name] (loops ficam ~3 s ou 2 ciclos; os demais uma vez). Ignorado se não existir. */
    fun previewClip(name: String) { if (has(name)) { pendingPreview = name; markActivity() } }

    /** Dormindo por inatividade (só com o clipe "dormir" no modelo). */
    val isSleeping: Boolean get() = currentName == MascotClipNames.SLEEP && !curOneShot

    private fun markActivity() { lastActivityT = t }

    private fun wantsSleep() = has(MascotClipNames.SLEEP) && mood != MascotMood.ATTENTION && !talking &&
        t - lastActivityT >= SLEEP_AFTER_SEC

    fun has(name: String) = clips.containsKey(name)

    private fun baseName(): String = when {
        previewName != null && t < previewEnd && has(previewName!!) -> previewName!!
        talking && has(MascotClipNames.TALK) -> MascotClipNames.TALK
        wantsSleep() -> MascotClipNames.SLEEP
        mood == MascotMood.SAD && has(MascotClipNames.SAD) -> MascotClipNames.SAD
        has(MascotClipNames.IDLE) -> MascotClipNames.IDLE
        else -> clips.keys.firstOrNull() ?: MascotClipNames.IDLE
    }

    private fun switchTo(name: String, oneShot: Boolean) {
        if (name == currentName && curOneShot == oneShot && !oneShot) return
        prevName = currentName
        prevTime = curTime
        prevOneShot = curOneShot
        fadeT = 0f
        currentName = name
        curTime = 0f
        curOneShot = oneShot
    }

    private fun scheduleNext() {
        nextEventAt = t + when (mood) {
            MascotMood.ATTENTION -> random.nextFloat(5f, 9f)
            MascotMood.HAPPY -> random.nextFloat(12f, 24f)
            else -> Float.MAX_VALUE / 4f
        }
    }

    fun update(dtRaw: Float): MascotClipFrame {
        val dt = dtRaw.coerceIn(0f, MAX_DT)
        val f = frame
        if (!hasAnyClip) return f
        if (reducedMotion) {
            val idle = clips[MascotClipNames.IDLE] ?: clips.values.first()
            f.curIndex = idle.index; f.curTime = 0f; f.prevIndex = -1; f.alpha = 1f
            return f
        }
        t += dt
        if (!started) {
            started = true
            lastMood = mood
            currentName = baseName()
            // saudação ao aparecer (depois do "pop" de entrada), exceto quando o humor é triste
            nextEventAt = t + ENTER_GREETING_DELAY
            greetingPending = has(MascotClipNames.WAVE) && mood != MascotMood.SAD
            if (!greetingPending) scheduleNext()
        }
        curTime += dt
        prevName?.let { prevTime += dt }
        fadeT += dt

        // humor mudou: troca o clipe base (idle <-> triste) com crossfade
        if (mood != lastMood) {
            lastMood = mood
            if (!curOneShot) switchTo(baseName(), false)
            scheduleNext()
        }

        val cur = clips[currentName]
        if (curOneShot && cur != null && curTime >= cur.durationSec) {
            switchTo(baseName(), false) // volta ao loop base
        }

        // base mudou (falou, dormiu, acordou, fim do teste): troca com crossfade
        if (!curOneShot) {
            val want = baseName()
            if (want != currentName) switchTo(want, false)
        }

        val preview = pendingPreview
        val event = pendingEvent
        if (preview != null) {
            pendingPreview = null
            if (MascotClipNames.isLoop(preview)) {
                previewName = preview
                previewEnd = t + maxOf(PREVIEW_MIN_LOOP_SEC, 2f * (clips[preview]?.durationSec ?: 0f))
                switchTo(preview, false)
            } else {
                previewName = null
                switchTo(preview, true)
            }
        } else if (event != null) {
            pendingEvent = null
            val name = MascotEvents.resolveClip(event, ::has)
            if (name != null) {
                val c = clips[name]
                val busySame = curOneShot && currentName == name && curTime < (c?.durationSec ?: 0f) * 0.7f
                if (!busySame) switchTo(name, true)
            }
            greetingPending = false
            scheduleNext()
        } else if (tapPending) {
            tapPending = false
            tapTimes.removeAll { t - it > SHY_WINDOW }
            tapTimes.add(t)
            val happy = clips[MascotClipNames.HAPPY]
            val busyHappy = curOneShot && currentName == MascotClipNames.HAPPY && curTime < (happy?.durationSec ?: 0f) * 0.7f
            if (tapTimes.size >= SHY_TAPS && has(MascotClipNames.SHY)) {
                tapTimes.clear()
                switchTo(MascotClipNames.SHY, true)
            } else if (happy != null && !busyHappy) switchTo(MascotClipNames.HAPPY, true)
        } else if (!curOneShot && t >= nextEventAt) {
            if (greetingPending) {
                greetingPending = false
                switchTo(MascotClipNames.WAVE, true)
            } else {
                val ev = when (mood) {
                    MascotMood.ATTENTION -> MascotClipNames.ATTENTION
                    MascotMood.HAPPY -> MascotClipNames.HAPPY
                    else -> null
                }
                if (ev != null && has(ev)) switchTo(ev, true)
            }
            scheduleNext()
        }

        // quadro de saída
        val now = clips[currentName] ?: clips.values.first()
        f.curIndex = now.index
        f.curTime = if (curOneShot) curTime.coerceAtMost(now.durationSec) else curTime % now.durationSec.coerceAtLeast(0.01f)
        val pn = prevName
        val prevClip = pn?.let { clips[it] }
        if (pn != null && prevClip != null && fadeT < FADE_DURATION) {
            f.prevIndex = prevClip.index
            f.prevTime = if (prevOneShot) prevTime.coerceAtMost(prevClip.durationSec) else prevTime % prevClip.durationSec.coerceAtLeast(0.01f)
            f.alpha = Ease.smoothstep(fadeT / FADE_DURATION)
        } else {
            f.prevIndex = -1
            f.alpha = 1f
            prevName = null
        }
        return f
    }

    private var greetingPending = false

    private fun Random.nextFloat(from: Float, until: Float): Float = from + nextFloat() * (until - from)

    companion object {
        const val FADE_DURATION = 0.25f
        const val ENTER_GREETING_DELAY = 0.7f

        /** Segundos sem toque/fala/evento até o mascote dormir (clipe "dormir"). */
        const val SLEEP_AFTER_SEC = 40f

        /** Toques rápidos que o deixam tímido: [SHY_TAPS] toques com no máximo [SHY_WINDOW] s entre o primeiro e o último. */
        const val SHY_TAPS = 4
        const val SHY_WINDOW = 3f
        const val PREVIEW_MIN_LOOP_SEC = 3f
        private const val MAX_DT = 0.05f
    }
}
