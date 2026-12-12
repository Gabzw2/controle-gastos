package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.sin

/*
 * Lip-sync procedural do mascote: enquanto o balão de fala digita, a boca abre e fecha conforme as letras.
 * Lógica PURA (sem Android / Filament), testada em MascotTalkTest. O MascotView aplica o resultado:
 *  - nó "mandibula" (bico/focinho): gira em X até [MouthMath.MAX_JAW_DEG] (fechado por padrão, pivô na dobradiça);
 *  - nó "boca" (slime): escala Y de [MouthMath.BOCA_CLOSED_SCALE_Y] (fechada) a 1,0 (aberta).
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

/** Matemática das transformações dos nós da boca (matrizes 4x4 colunas-primeiro, como o TransformManager do Filament). */
object MouthMath {
    /** Abertura máxima da mandíbula (graus em torno do eixo X local; positivo = a ponta desce). */
    const val MAX_JAW_DEG = 25f

    /** Escala Y do nó "boca" do slime com a boca fechada (aberta = 1,0). */
    const val BOCA_CLOSED_SCALE_Y = 0.05f

    fun jawAngle(open: Float): Float = MAX_JAW_DEG * open.coerceIn(0f, 1f)

    fun bocaScaleY(open: Float): Float = BOCA_CLOSED_SCALE_Y + (1f - BOCA_CLOSED_SCALE_Y) * open.coerceIn(0f, 1f)

    /** out = rest * RotX(deg): gira em torno do eixo X local do nó (a dobradiça é a origem do nó). */
    fun rotateX(rest: FloatArray, deg: Float, out: FloatArray) {
        System.arraycopy(rest, 0, out, 0, 16)
        val a = deg * (PI.toFloat() / 180f)
        val c = cos(a)
        val s = sin(a)
        for (i in 0..3) {
            val y = rest[4 + i]
            val z = rest[8 + i]
            out[4 + i] = c * y + s * z
            out[8 + i] = -s * y + c * z
        }
    }

    /** Comprimento da coluna Y (escala Y atual do nó em repouso). */
    fun columnYLength(m: FloatArray): Float =
        kotlin.math.sqrt(m[4] * m[4] + m[5] * m[5] + m[6] * m[6])

    /**
     * out = rest com a escala Y ABSOLUTA do nó trocada por [targetScaleY] (a parte de rotação/posição fica). Funciona
     * tanto se o modelo repousa com a boca fechada (0,05) quanto aberta (1,0).
     */
    fun setScaleY(rest: FloatArray, targetScaleY: Float, out: FloatArray) {
        System.arraycopy(rest, 0, out, 0, 16)
        val cur = columnYLength(rest)
        if (cur < 1e-6f) return
        val k = targetScaleY / cur
        for (i in 4..6) out[i] = rest[i] * k
    }
}
