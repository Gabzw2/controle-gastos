package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.sin
import kotlin.math.sqrt

/*
 * Arcos elétricos procedurais, SEM estado: cada arco é função do tempo (seed = slot + passo), então refaz o desenho a
 * cada ~0.1-0.2 s, aparece e some sozinho e o rim do sprite pode cintilar junto ([energy]) sem guardar nada.
 */
internal object AuraArcs {
    /** Segmentos do tronco (16) -> 17 pontos. */
    const val TRUNK_PTS = 17
    const val BRANCHES = 2
    const val BRANCH_PTS = 5

    /** Número de arcos simultâneos (slots) por elemento. Pares atrás do sprite, ímpares na frente. */
    fun slots(tipo: AuraTipo, compact: Boolean): Int {
        val full = when (tipo) {
            AuraTipo.TROVAO -> 6
            AuraTipo.DRACONICA -> 5
            AuraTipo.TREVAS -> 3
            AuraTipo.NENHUMA -> 0
            AuraTipo.VENTO -> 1
            else -> 2
        }
        return if (compact) maxOf(if (full > 0) 1 else 0, (full * 2 + 2) / 3) else full
    }

    /** Período (s) de refazer o desenho do slot. */
    fun period(slot: Int): Float = 0.11f + 0.022f * (slot % 5)

    /** Fração dos passos em que o slot está aceso. */
    private fun duty(tipo: AuraTipo): Float = when (tipo) {
        AuraTipo.TROVAO -> 0.72f
        AuraTipo.DRACONICA -> 0.62f
        AuraTipo.TREVAS -> 0.42f
        else -> 0.34f
    }

    fun hash(n: Int): Float {
        var x = n * 374761393 + 668265263
        x = (x xor (x ushr 13)) * 1274126177
        x = x xor (x ushr 16)
        return (x and 0xFFFFFF) / 16777215f
    }

    /** Passo (inteiro) do slot no instante [t]. */
    fun step(slot: Int, t: Float): Int = ((t / period(slot)) + slot * 0.37f).toInt()

    /** Brilho 0..1 do slot no instante [t] (0 = apagado); decai dentro de cada passo (clarão + cintilar). */
    fun alpha(tipo: AuraTipo, slot: Int, t: Float): Float {
        val p = period(slot)
        val x = (t / p) + slot * 0.37f
        val st = x.toInt()
        if (hash(st * 31 + slot * 977 + tipo.ordinal) > duty(tipo)) return 0f
        val u = x - st
        val flick = 0.78f + 0.22f * sin(t * 61f + slot * 2.3f)
        return (1f - 0.7f * u) * flick
    }

    /** Soma dos brilhos (para cintilar o rim junto com os arcos); 0..~1. */
    fun energy(tipo: AuraTipo, t: Float, compact: Boolean): Float {
        val n = slots(tipo, compact)
        if (n == 0) return 0f
        var s = 0f
        for (k in 0 until n) s += alpha(tipo, k, t)
        return (s / max(1f, n * 0.55f)).coerceAtMost(1.2f)
    }

    /**
     * Gera o arco do [slot] no [step]: tronco em [trunk] (x,y em ALTURAS DE CORPO, Y para cima) e ramos em [branch]
     * (BRANCHES * BRANCH_PTS pontos). Devolve o comprimento do tronco.
     */
    fun build(tipo: AuraTipo, slot: Int, step: Int, trunk: FloatArray, branch: FloatArray): Float {
        val sd = step * 31 + slot * 977 + tipo.ordinal * 13
        fun r(k: Int) = hash(sd * 17 + k * 101)
        val kind = slot % 3
        val x0: Float; val y0: Float; val x1: Float; val y1: Float
        when (kind) {
            0 -> { // sobe do chão até o alto
                x0 = (r(1) - 0.5f) * 1.1f; y0 = 0.02f
                x1 = x0 * 0.5f + (r(2) - 0.5f) * 0.7f; y1 = 0.55f + r(3) * 0.6f
            }
            1 -> { // dá a volta no corpo
                val a = r(1) * 6.2832f
                val sp = (0.9f + r(2) * 1.3f) * (if (r(3) < 0.5f) 1f else -1f)
                x0 = cos(a) * 0.62f; y0 = 0.5f + sin(a) * 0.5f
                x1 = cos(a + sp) * 0.62f; y1 = 0.5f + sin(a + sp) * 0.5f
            }
            else -> { // salta do corpo para fora
                val a = (0.15f + r(1) * 0.7f) * PI.toFloat() * (if (r(2) < 0.5f) 1f else -1f) + (if (r(2) < 0.5f) 0f else PI.toFloat())
                x0 = cos(a) * 0.22f; y0 = 0.5f + sin(a) * 0.3f
                x1 = cos(a) * (0.75f + r(3) * 0.35f); y1 = 0.5f + sin(a) * (0.55f + r(4) * 0.4f)
            }
        }
        val dx = x1 - x0
        val dy = y1 - y0
        val len = max(1e-3f, sqrt(dx * dx + dy * dy))
        val nx = -dy / len
        val ny = dx / len
        // deslocamento de ponto médio, 4 níveis -> 17 pontos
        trunk[0] = x0; trunk[1] = y0
        trunk[32] = x1; trunk[33] = y1
        var stepSize = 16
        var amp = len * 0.2f
        var lvl = 0
        while (stepSize > 1) {
            val half = stepSize / 2
            var i = 0
            while (i + stepSize <= 16) {
                val ax = trunk[i * 2]; val ay = trunk[i * 2 + 1]
                val bx = trunk[(i + stepSize) * 2]; val by = trunk[(i + stepSize) * 2 + 1]
                val j = (hash(sd * 7 + lvl * 53 + i) - 0.5f) * 2f * amp
                trunk[(i + half) * 2] = (ax + bx) * 0.5f + nx * j
                trunk[(i + half) * 2 + 1] = (ay + by) * 0.5f + ny * j
                i += stepSize
            }
            stepSize = half
            amp *= 0.58f
            lvl++
        }
        // ramos
        val base = atan2(dy, dx)
        for (b in 0 until BRANCHES) {
            val k = 3 + (hash(sd * 3 + b * 19) * 9f).toInt().coerceIn(0, 9)
            var px = trunk[k * 2]
            var py = trunk[k * 2 + 1]
            var ang = base + (if (hash(sd * 5 + b) < 0.5f) 1f else -1f) * (0.45f + 0.7f * hash(sd * 5 + b + 7))
            val seg = len * (0.07f + 0.07f * hash(sd * 11 + b))
            val o = b * BRANCH_PTS * 2
            branch[o] = px; branch[o + 1] = py
            for (q in 1 until BRANCH_PTS) {
                ang += (hash(sd * 13 + b * 29 + q) - 0.5f) * 1.1f
                px += cos(ang) * seg * (1f - 0.12f * q)
                py += sin(ang) * seg * (1f - 0.12f * q)
                branch[o + q * 2] = px; branch[o + q * 2 + 1] = py
            }
        }
        return len
    }

    @Suppress("unused")
    private fun absf(x: Float) = abs(x)
}
