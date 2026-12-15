package br.casal.gastos.mascot

import kotlin.random.Random

/*
 * Lógica PURA (sem Android / Compose) que escolhe qual clipe do sprite HD-2D tocar a cada quadro. Cada skin traz as 13
 * tiras de quadros ((legado) mascotes/sprites/<especie>/<skin>/<clipe>.png, contrato em MASCOTES.md); o SpriteDraw desenha o
 * quadro do clipe escolhido aqui. A troca de clipe é imediata (nada de crossfade: pixel art não se mistura).
 */

/** Nomes dos 13 clipes do sprite HD-2D (contrato com MASCOTES.md e tools/mascotes/hd2d). */
object MascotClipNames {
    const val IDLE = "idle"
    const val HAPPY = "feliz"
    const val WAVE = "acenar"
    const val SAD = "triste"
    const val ATTENTION = "atencao"
    const val WALK = "andar"

    // clipes de expressão
    const val TALK = "falar"
    const val THINK = "pensar"
    const val SURPRISED = "surpreso"
    const val CELEBRATE = "comemorar"
    const val SLEEP = "dormir"
    const val ANGRY = "bravo"
    const val SHY = "timido"

    /** Voar: só existe no puppet (2.5D); o player antigo de quadros não tem esta tira, por isso não está em [ALL]. */
    const val FLY = "voar"

    /** Todos, na ordem do pipeline (a tela do mascote cria um chip "Testar animação" para cada). */
    val ALL = listOf(IDLE, HAPPY, WAVE, SAD, ATTENTION, WALK, TALK, THINK, SURPRISED, CELEBRATE, SLEEP, ANGRY, SHY)

    /** Os 13 + Voar: os estados do puppet 2.5D. */
    val ALL_PUPPET = ALL + FLY

    /** Clipes em loop (sprite.json "loop"); os outros tocam uma vez. */
    private val LOOPING = setOf(IDLE, SAD, WALK, TALK, THINK, SLEEP, FLY)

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
        FLY -> "Voar"
        else -> name
    }
}

/** Um clipe do sprite: índice estável (ordem do sprite.json) e duração em segundos. */
class MascotClip(val index: Int, val durationSec: Float)

/** O que desenhar agora: o clipe [curName] (índice [curIndex]) no instante [curTime] s (loop já dobrado; one-shot travado no fim). */
class MascotClipFrame {
    var curIndex = 0
    var curName = MascotClipNames.IDLE
    var curTime = 0f
}

class MascotClipPlayer(
    private val clips: Map<String, MascotClip>,
    private val random: Random = Random.Default,
) {
    var mood: MascotMood = MascotMood.NEUTRAL

    /**
     * O balão de fala está digitando: toca o clipe "falar" em loop (se o sprite tiver; senão segue o idle de sempre).
     * Falar conta como atividade (acorda o mascote).
     */
    var talking: Boolean = false
        set(v) {
            if (v && !field) markActivity()
            field = v
        }

    /** "Remover animações" do sistema: congela no primeiro quadro do idle. */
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

    /**
     * Passeio: clipe de fundo (andar/voar) enquanto o mascote não está falando nem num teste de animação; null = idle.
     * O balão de fala tem prioridade (ele para e fala), e passear conta como atividade (não dorme).
     */
    var wander: String? = null
        set(v) {
            if (v != null && v != field) markActivity()
            field = v
        }

    /** Dormindo por inatividade (só com o clipe "dormir" no modelo). */
    val isSleeping: Boolean get() = currentName == MascotClipNames.SLEEP && !curOneShot

    private fun markActivity() { lastActivityT = t }

    private fun wantsSleep() = has(MascotClipNames.SLEEP) && mood != MascotMood.ATTENTION && !talking &&
        t - lastActivityT >= SLEEP_AFTER_SEC

    fun has(name: String) = clips.containsKey(name)

    private fun baseName(): String = when {
        previewName != null && t < previewEnd && has(previewName!!) -> previewName!!
        talking && has(MascotClipNames.TALK) -> MascotClipNames.TALK
        wander != null && has(wander!!) -> wander!!
        wantsSleep() -> MascotClipNames.SLEEP
        mood == MascotMood.SAD && has(MascotClipNames.SAD) -> MascotClipNames.SAD
        has(MascotClipNames.IDLE) -> MascotClipNames.IDLE
        else -> clips.keys.firstOrNull() ?: MascotClipNames.IDLE
    }

    private fun switchTo(name: String, oneShot: Boolean) {
        if (name == currentName && curOneShot == oneShot && !oneShot) return
        currentName = name
        curTime = 0f
        curOneShot = oneShot
    }

    private fun scheduleNext() {
        nextEventAt = t + when (mood) {
            MascotMood.ATTENTION -> random.nextFloat(5f, 9f)
            MascotMood.HAPPY -> random.nextFloat(12f, 24f)
            MascotMood.CALMO -> random.nextFloat(14f, 22f)
            else -> Float.MAX_VALUE / 4f
        }
    }

    fun update(dtRaw: Float): MascotClipFrame {
        val dt = dtRaw.coerceIn(0f, MAX_DT)
        val f = frame
        if (!hasAnyClip) return f
        if (reducedMotion) {
            val idle = clips[MascotClipNames.IDLE] ?: clips.values.first()
            f.curIndex = idle.index; f.curName = clips.entries.first { it.value === idle }.key; f.curTime = 0f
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

        // humor mudou: troca o clipe base (idle <-> triste)
        if (mood != lastMood) {
            lastMood = mood
            if (!curOneShot) switchTo(baseName(), false)
            scheduleNext()
        }

        val cur = clips[currentName]
        if (curOneShot && cur != null && curTime >= cur.durationSec) {
            switchTo(baseName(), false) // volta ao loop base
        }

        // base mudou (falou, dormiu, acordou, fim do teste): troca na hora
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
                    // calmo: base idle, gesto ocasional "pensar" (uma vez, como one-shot)
                    MascotMood.CALMO -> MascotClipNames.THINK
                    else -> null
                }
                if (ev != null && has(ev)) switchTo(ev, true)
            }
            scheduleNext()
        }

        // quadro de saída
        val nowEntry = clips[currentName] ?: clips.values.first()
        f.curIndex = nowEntry.index
        f.curName = if (clips.containsKey(currentName)) currentName else clips.entries.first().key
        f.curTime = if (curOneShot) curTime.coerceAtMost(nowEntry.durationSec) else curTime % nowEntry.durationSec.coerceAtLeast(0.01f)
        return f
    }

    private var greetingPending = false

    private fun Random.nextFloat(from: Float, until: Float): Float = from + nextFloat() * (until - from)

    companion object {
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
