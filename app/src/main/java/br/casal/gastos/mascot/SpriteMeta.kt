package br.casal.gastos.mascot

import kotlin.math.floor

/*
 * Metadados dos sprites HD-2D (contrato: (legado) mascotes/sprites/<especie>/<skin>/sprite.json) e a matemática de tempo ->
 * quadro. Lógica PURA (sem Android e sem Compose), testada na JVM em SpriteMetaTest.
 */

/** Um clipe do sprite.json: [frames] quadros em [durSec] segundos; [lift] = px de arte que os pés estão acima do chão. */
class SpriteClip(
    val name: String,
    val frames: Int,
    val durSec: Float,
    val loop: Boolean,
    val lift: FloatArray,
) {
    /** Elevação (px de arte) no quadro [frame]; 0 se o clipe não registrou. */
    fun liftAt(frame: Int): Float = if (frame in lift.indices) lift[frame] else 0f

    /**
     * Quadro (0 until [frames]) no instante [t] s: loop dá a volta; one-shot trava no último quadro.
     * Cada quadro dura durSec / frames.
     */
    fun frameAt(t: Float): Int {
        if (frames <= 1 || durSec <= 0f) return 0
        val x = if (loop) {
            val m = t % durSec
            if (m < 0f) m + durSec else m
        } else t.coerceIn(0f, durSec)
        return floor(x / durSec * frames).toInt().coerceIn(0, frames - 1)
    }
}

/**
 * Região útil do personagem no quadro (px de arte, [x1]/[y1] exclusivos): a união da área opaca de todos os quadros de
 * todos os clipes. É ela (e não o quadro todo, com sua margem transparente) que o layout encaixa na área.
 */
class SpriteBox(val x0: Int, val y0: Int, val x1: Int, val y1: Int) {
    val width: Int get() = x1 - x0
    val height: Int get() = y1 - y0

    override fun equals(other: Any?): Boolean =
        other is SpriteBox && x0 == other.x0 && y0 == other.y0 && x1 == other.x1 && y1 == other.y1

    override fun hashCode(): Int = ((x0 * 31 + y0) * 31 + x1) * 31 + y1

    override fun toString(): String = "[$x0,$y0,$x1,$y1]"
}

class SpriteMeta(
    val cel: Int,
    val peY: Int,
    val fps: Float,
    /** Altura do corpo (px de arte, sem asas/acessórios altos): base para a sombra e para a aura. */
    val alturaPx: Int,
    /** Ponto de ancoragem do balão/aura no quadro idle 0 (px de arte). */
    val headX: Int,
    val headY: Int,
    val clips: Map<String, SpriteClip>,
    /** "caixa" do sprite.json (opcional): região útil do personagem; null = não gravada pelo pipeline. */
    val caixa: SpriteBox? = null,
) {
    fun clip(name: String): SpriteClip? = clips[name]

    /** Maior elevação (px de arte) de qualquer quadro de qualquer clipe (pulos). */
    val maxLift: Float get() = clips.values.maxOfOrNull { c -> c.lift.maxOrNull() ?: 0f }?.coerceAtLeast(0f) ?: 0f

    /**
     * Caixa de reserva quando o sprite.json não traz "caixa" e o idle ainda não foi medido: largura do quadro e altura
     * de [alturaPx] * 1.35 acima dos pés (corpo + asas/acessórios altos).
     */
    fun fallbackBox(): SpriteBox {
        val bottom = minOf(cel, peY + FALLBACK_BELOW_FEET)
        val top = (peY - (alturaPx * FALLBACK_HEIGHT_FACTOR).toInt()).coerceIn(0, bottom - 1)
        return SpriteBox(0, top, cel, bottom)
    }

    /** Mapa clipe -> [MascotClip] (índice estável pela ordem do sprite.json, duração) para o [MascotClipPlayer]. */
    fun toPlayerClips(): Map<String, MascotClip> {
        val out = LinkedHashMap<String, MascotClip>()
        var i = 0
        for ((n, c) in clips) out[n] = MascotClip(i++, c.durSec)
        return out
    }

    companion object {
        const val DEFAULT_CEL = 224
        const val DEFAULT_PE_Y = 204
        const val FALLBACK_HEIGHT_FACTOR = 1.35f
        const val FALLBACK_BELOW_FEET = 2

        /** Lê o texto do sprite.json; null se for inválido (sem clipes, cel absurdo). Campos ausentes recebem padrões. */
        fun parse(json: String): SpriteMeta? {
            val root = try { MiniJson.parse(json) } catch (e: IllegalArgumentException) { return null } as? Map<*, *> ?: return null
            val cel = (root["cel"] as? Number)?.toInt() ?: DEFAULT_CEL
            if (cel < 8 || cel > 2048) return null
            val fps = (root["fps"] as? Number)?.toFloat()?.takeIf { it > 0f } ?: 10f
            val peY = (root["peY"] as? Number)?.toInt() ?: (cel * DEFAULT_PE_Y / DEFAULT_CEL)
            val altura = (root["alturaPx"] as? Number)?.toInt()?.takeIf { it > 0 } ?: (peY * 0.75f).toInt()
            val head = (root["cabeca"] as? List<*>)?.mapNotNull { (it as? Number)?.toInt() }
            val box = (root["caixa"] as? List<*>)?.mapNotNull { (it as? Number)?.toInt() }
                ?.takeIf { it.size == 4 }
                ?.let { SpriteBox(it[0].coerceIn(0, cel), it[1].coerceIn(0, cel), it[2].coerceIn(0, cel), it[3].coerceIn(0, cel)) }
                ?.takeIf { it.width > 0 && it.height > 0 }
            val clipsJson = root["clipes"] as? Map<*, *> ?: return null
            val clips = LinkedHashMap<String, SpriteClip>()
            for ((k, v) in clipsJson) {
                val name = k as? String ?: continue
                val o = v as? Map<*, *> ?: continue
                val n = (o["quadros"] as? Number)?.toInt() ?: continue
                if (n < 1) continue
                val dur = (o["dur"] as? Number)?.toFloat()?.takeIf { it > 0f } ?: (n / fps)
                val loop = (o["loop"] as? Boolean) ?: MascotClipNames.isLoop(name)
                val lift = (o["lift"] as? List<*>)?.map { (it as? Number)?.toFloat() ?: 0f }?.toFloatArray()
                    ?: FloatArray(n)
                clips[name] = SpriteClip(name, n, dur, loop, lift)
            }
            if (clips.isEmpty()) return null
            return SpriteMeta(
                cel = cel,
                peY = peY.coerceIn(1, cel),
                fps = fps,
                alturaPx = altura,
                headX = head?.getOrNull(0) ?: (cel / 2),
                headY = head?.getOrNull(1) ?: (peY - altura),
                clips = clips,
                caixa = box,
            )
        }
    }
}

/** Parser JSON mínimo (objeto/array/string/número/bool/null) para não depender do org.json do Android nos testes. */
internal object MiniJson {
    fun parse(text: String): Any? {
        val p = Parser(text)
        p.skipWs()
        val v = p.value()
        p.skipWs()
        require(p.pos == text.length) { "lixo após o JSON na posição ${p.pos}" }
        return v
    }

    private class Parser(val s: String) {
        var pos = 0

        fun skipWs() { while (pos < s.length && s[pos].isWhitespace()) pos++ }

        fun value(): Any? {
            require(pos < s.length) { "fim inesperado" }
            return when (val c = s[pos]) {
                '{' -> obj()
                '[' -> arr()
                '"' -> str()
                't' -> lit("true", true)
                'f' -> lit("false", false)
                'n' -> lit("null", null)
                else -> if (c == '-' || c.isDigit()) num() else throw IllegalArgumentException("caractere '$c' em $pos")
            }
        }

        fun lit(word: String, v: Any?): Any? {
            require(s.startsWith(word, pos)) { "literal inválido em $pos" }
            pos += word.length
            return v
        }

        fun num(): Double {
            val st = pos
            while (pos < s.length && (s[pos].isDigit() || s[pos] in "+-.eE")) pos++
            return s.substring(st, pos).toDoubleOrNull() ?: throw IllegalArgumentException("número inválido em $st")
        }

        fun str(): String {
            pos++ // aspas
            val sb = StringBuilder()
            while (true) {
                require(pos < s.length) { "string sem fim" }
                val c = s[pos++]
                when (c) {
                    '"' -> return sb.toString()
                    '\\' -> {
                        require(pos < s.length) { "escape sem fim" }
                        when (val e = s[pos++]) {
                            'n' -> sb.append('\n'); 't' -> sb.append('\t'); 'r' -> sb.append('\r')
                            'b' -> sb.append('\b'); 'f' -> sb.append('\u000C')
                            'u' -> {
                                require(pos + 4 <= s.length) { "\\u incompleto" }
                                sb.append(s.substring(pos, pos + 4).toInt(16).toChar()); pos += 4
                            }
                            else -> sb.append(e)
                        }
                    }
                    else -> sb.append(c)
                }
            }
        }

        fun arr(): List<Any?> {
            pos++
            val out = ArrayList<Any?>()
            skipWs()
            if (s.getOrNull(pos) == ']') { pos++; return out }
            while (true) {
                skipWs()
                out += value()
                skipWs()
                when (s.getOrNull(pos++)) {
                    ',' -> continue
                    ']' -> return out
                    else -> throw IllegalArgumentException("esperava , ou ] em ${pos - 1}")
                }
            }
        }

        fun obj(): Map<String, Any?> {
            pos++
            val out = LinkedHashMap<String, Any?>()
            skipWs()
            if (s.getOrNull(pos) == '}') { pos++; return out }
            while (true) {
                skipWs()
                require(s.getOrNull(pos) == '"') { "esperava chave em $pos" }
                val k = str()
                skipWs()
                require(s.getOrNull(pos++) == ':') { "esperava : em ${pos - 1}" }
                skipWs()
                out[k] = value()
                skipWs()
                when (s.getOrNull(pos++)) {
                    ',' -> continue
                    '}' -> return out
                    else -> throw IllegalArgumentException("esperava , ou } em ${pos - 1}")
                }
            }
        }
    }
}
