package br.casal.gastos.mascot

/** Região útil do personagem na ilustração (px de arte, [x1]/[y1] exclusivos). */
class SpriteBox(val x0: Int, val y0: Int, val x1: Int, val y1: Int) {
    val width: Int get() = x1 - x0
    val height: Int get() = y1 - y0

    override fun equals(other: Any?): Boolean =
        other is SpriteBox && x0 == other.x0 && y0 == other.y0 && x1 == other.x1 && y1 == other.y1

    override fun hashCode(): Int = ((x0 * 31 + y0) * 31 + x1) * 31 + y1

    override fun toString(): String = "[$x0,$y0,$x1,$y1]"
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
