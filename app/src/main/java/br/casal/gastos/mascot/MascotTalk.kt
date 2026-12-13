package br.casal.gastos.mascot

import kotlin.math.exp

/*
 * Fala do mascote: enquanto o balão de fala digita, [MascotTalk.isTalking] liga o clipe "falar" (a boca abrindo e fechando
 * já vem desenhada no sprite). [LipSync] / [MouthSmoother] / [MascotTalk.opening] guardam a abertura de boca por letra
 * (0..1), útil para sincronizar efeitos; o player 2D não gira nenhum osso de mandíbula.
 * Lógica PURA (sem Android / Compose), testada em MascotTalkTest.
 */

/** Letra -> abertura da boca (0 = fechada, 1 = escancarada). */
object LipSync {
    private const val OPEN_A = 1.0f
    private const val OPEN_O = 0.80f
    private const val OPEN_E = 0.65f
    private const val OPEN_U = 0.50f
    private const val OPEN_I = 0.40f
    private const val OPEN_CONSONANT = 0.25f
    private const val OPEN_SOFT_CONSONANT = 0.12f // f, v: lábio por baixo dos dentes
    private const val OPEN_DIGIT = 0.35f

    /** Alvo de abertura para o caractere [c]: vogais abrem mais, consoantes menos, espaço e pontuação fecham. */
    fun openingFor(c: Char): Float {
        val ch = c.lowercaseChar()
        return when (ch) {
            'a', 'á', 'à', 'â', 'ã', 'ä' -> OPEN_A
            'o', 'ó', 'ò', 'ô', 'õ', 'ö' -> OPEN_O
            'e', 'é', 'è', 'ê', 'ë' -> OPEN_E
            'u', 'ú', 'ù', 'û', 'ü' -> OPEN_U
            'i', 'í', 'ì', 'î', 'ï' -> OPEN_I
            'b', 'm', 'p' -> 0f // lábios fechados
            'f', 'v' -> OPEN_SOFT_CONSONANT
            else -> when {
                ch in '0'..'9' -> OPEN_DIGIT
                ch.isLetter() -> OPEN_CONSONANT // inclui "ç", "ñ" etc.
                else -> 0f // espaço, vírgula, ponto, R$, emoji...
            }
        }
    }

    /** Abertura média do texto (para testes e para dimensionar). */
    fun average(text: String): Float = if (text.isEmpty()) 0f else text.sumOf { openingFor(it).toDouble() }.toFloat() / text.length
}

/**
 * Suavização exponencial independente da taxa de quadros, com ataque mais rápido que a soltura (a boca abre depressa
 * e fecha um pouco mais devagar, como na fala de verdade).
 */
class MouthSmoother(private val attack: Float = ATTACK, private val release: Float = RELEASE) {
    var value = 0f
        private set

    fun step(target: Float, dt: Float): Float {
        if (dt <= 0f) return value
        val rate = if (target > value) attack else release
        value += (target - value) * (1f - exp(-rate * dt))
        return value
    }

    fun reset() { value = 0f }

    companion object {
        const val ATTACK = 32f
        const val RELEASE = 18f
    }
}

/**
 * Estado da fala de UM balão: o balão chama [begin], [onChar] a cada letra digitada e [finish] no fim; o quadro chama
 * [update]. Depois do fim, a boca fecha e [isTalking] continua verdadeiro por [TAIL_SEC] (o clipe "falar" não corta seco).
 */
class MascotTalk {
    private val smoother = MouthSmoother()
    private var target = 0f
    private var typing = false
    private var tail = 0f

    /** Fonte da verdade para o clipe "falar": digitando (ou logo depois). */
    val isTalking: Boolean get() = typing || tail > 0f

    /** Abertura atual (já suavizada), 0..1. */
    val opening: Float get() = smoother.value

    fun begin() {
        typing = true
        tail = 0f
        target = 0f
    }

    /** Letra recém-digitada: define o alvo da boca (espaço/pontuação fecham). */
    fun onChar(c: Char) {
        if (typing) target = LipSync.openingFor(c)
    }

    fun finish() {
        if (!typing) return
        typing = false
        target = 0f
        tail = TAIL_SEC
    }

    /** Cancela na hora (troca de dica, saída da tela). */
    fun cancel() {
        typing = false
        tail = 0f
        target = 0f
    }

    /** Avança [dt] s e devolve a abertura suavizada (0..1). */
    fun update(dt: Float): Float {
        if (!typing && tail > 0f) tail = (tail - dt).coerceAtLeast(0f)
        return smoother.step(if (typing) target else 0f, dt)
    }

    companion object {
        const val TAIL_SEC = 0.35f
    }
}
