package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin

/*
 * Runas/glifos geométricos ORIGINAIS das auras, gerados proceduralmente (sem fonte nem imagem): cada runa é uma
 * lista de polilinhas num quadrado -1..1 (Y para baixo), montada a partir de uma "gramática" por elemento:
 * hastes e diagonais angulosas (fogo), zigue-zagues (trovão), barbas hexagonais (gelo), sóis (luz), crescentes
 * (trevas), espirais (vento), constelações (cósmico) e garras/presas/escamas (dracônica).
 * Lógica pura (sem Compose), sem alocação por runa: [AuraRuneBuilder] reaproveita o mesmo vetor.
 */
internal class AuraRuneBuilder {
    /** Pares x,y; uma quebra de traço é (NaN, NaN). */
    val out = FloatArray(MAX)
    var n = 0
        private set
    private var salt = 0

    private fun h(k: Int): Float {
        var x = (salt * 7919 + k * 104729 + 13) * 374761393 + 668265263
        x = (x xor (x ushr 13)) * 1274126177
        x = x xor (x ushr 16)
        return (x and 0xFFFFFF) / 16777215f
    }

    private fun mv(x: Float, y: Float) {
        if (n + 4 > MAX) return
        if (n > 0) { out[n++] = Float.NaN; out[n++] = Float.NaN }
        out[n++] = x; out[n++] = y
    }

    private fun ln(x: Float, y: Float) {
        if (n + 2 > MAX) return
        out[n++] = x; out[n++] = y
    }

    private fun quad(x0: Float, y0: Float, cx: Float, cy: Float, x1: Float, y1: Float, steps: Int = 6) {
        for (i in 1..steps) {
            val u = i.toFloat() / steps
            val v = 1f - u
            ln(v * v * x0 + 2f * v * u * cx + u * u * x1, v * v * y0 + 2f * v * u * cy + u * u * y1)
        }
    }

    private fun circle(cx: Float, cy: Float, r: Float, seg: Int = 10) {
        mv(cx + r, cy)
        for (i in 1..seg) {
            val a = 2f * PI.toFloat() * i / seg
            ln(cx + r * cos(a), cy + r * sin(a))
        }
    }

    /** Monta a runa [id] do elemento [tipo]; devolve o número de floats usados em [out]. */
    fun build(tipo: AuraTipo, id: Int): Int {
        n = 0
        salt = id * 31 + tipo.ordinal * 977
        when (tipo) {
            AuraTipo.FOGO -> angular()
            AuraTipo.TROVAO -> zig()
            AuraTipo.GELO -> hex()
            AuraTipo.LUZ -> sun()
            AuraTipo.TREVAS -> crescent()
            AuraTipo.VENTO -> spiral()
            AuraTipo.COSMICO -> constellation()
            AuraTipo.DRACONICA -> dragon()
            AuraTipo.NENHUMA -> {}
        }
        return n
    }

    private fun angular() {
        if (h(0) < 0.75f) { mv(0f, -1f); ln(0f, 1f) } else { mv(-0.3f, -1f); ln(-0.3f, 1f); mv(0.3f, -1f); ln(0.3f, 1f) }
        val s = if (h(1) < 0.5f) 1f else -1f
        val y1 = -0.7f + 0.8f * h(2)
        mv(0f, y1); ln(0.55f * s, y1 - 0.5f)
        val y2 = 0.1f + 0.7f * h(3)
        mv(0f, y2); ln(-0.55f * s, y2 + 0.4f)
        if (h(4) < 0.6f) { mv(0f, -1f); ln(0.4f * s, -0.6f) }
    }

    private fun zig() {
        val a = 0.3f + 0.3f * h(0)
        mv(-a, -1f); ln(a, -0.33f); ln(-a * 0.8f, 0.25f); ln(a * 0.9f, 1f)
        if (h(1) < 0.55f) { mv(-0.55f, 0.05f); ln(0.55f, 0.05f) }
        if (h(2) < 0.5f) circle(0.0f, -1.05f, 0.1f, 6)
    }

    private fun hex() {
        mv(0f, -1f); ln(0f, 1f)
        for (k in 0..2) {
            if (k != 1 && h(k) < 0.25f) continue
            val y = -0.62f + 0.62f * k
            mv(0f, y); ln(0.5f, y - 0.32f)
            mv(0f, y); ln(-0.5f, y - 0.32f)
        }
        mv(0f, -1f); ln(0.18f, -0.8f); ln(0f, -0.6f); ln(-0.18f, -0.8f); ln(0f, -1f)
    }

    private fun sun() {
        val v = (h(0) * 3f).toInt()
        circle(0f, -0.15f, 0.36f, 12)
        if (v == 0) { for (k in 0 until 6) { val a = k * 1.0472f; mv(0.5f * cos(a), -0.15f + 0.5f * sin(a)); ln(0.85f * cos(a), -0.15f + 0.85f * sin(a)) } }
        else if (v == 1) { mv(0f, 0.25f); ln(0f, 1f); mv(-0.5f, 0.6f); ln(0.5f, 0.6f); circle(0f, -0.15f, 0.12f, 6) }
        else { mv(-0.8f, -0.15f); ln(0.8f, -0.15f); mv(0f, -1f); ln(0f, 0.7f) }
    }

    private fun crescent() {
        val v = (h(0) * 3f).toInt()
        if (v == 0) { mv(0.45f, -1f); quad(0.45f, -1f, -0.75f, -0.25f, 0.45f, 0.45f); mv(0.1f, -0.7f); quad(0.1f, -0.7f, -0.3f, -0.25f, 0.1f, 0.15f); circle(0f, 0.85f, 0.12f, 6) }
        else if (v == 1) { mv(-0.5f, -1f); quad(-0.5f, -1f, 0.7f, -0.5f, 0f, 0.1f); quad(0f, 0.1f, -0.6f, 0.5f, 0.3f, 1f) }
        else { mv(-0.45f, -0.9f); quad(-0.45f, -0.9f, 0.6f, -0.9f, 0.3f, 0f); quad(0.3f, 0f, 0.1f, 0.6f, -0.45f, 0.95f); mv(0.35f, 0.7f); ln(0.55f, 1f) }
    }

    private fun spiral() {
        val a0 = h(0) * 6.28f
        mv(0f, -0.2f)
        for (k in 1..14) {
            val th = a0 + k * 0.5f
            val r = 0.06f * k
            ln(0.95f * r * cos(th), -0.2f + r * sin(th))
        }
        mv(-0.2f, 0.75f); quad(-0.2f, 0.75f, 0.1f, 0.45f, 0.4f, 0.75f)
        if (h(1) < 0.5f) { mv(-0.4f, 1f); quad(-0.4f, 1f, 0f, 0.7f, 0.5f, 1f) }
    }

    private fun constellation() {
        var px = -0.5f + 0.2f * h(0)
        var py = -0.9f + 0.3f * h(1)
        circle(px, py, 0.1f, 6)
        for (k in 1..3) {
            val x = -0.5f + h(k * 3) * 1.0f
            val y = -0.9f + (k + 0.4f * h(k * 3 + 1)) * 0.5f
            mv(px, py); ln(x, y)
            circle(x, y, 0.1f, 6)
            px = x; py = y
        }
        val sx = if (h(20) < 0.5f) -0.55f else 0.55f
        mv(sx, -0.1f); ln(sx, 0.3f); mv(sx - 0.2f, 0.1f); ln(sx + 0.2f, 0.1f)
    }

    private fun dragon() {
        val v = (h(0) * 5f).toInt()
        when (v) {
            0 -> { // garra
                mv(-0.4f, 1f); quad(-0.4f, 1f, -0.7f, -0.4f, 0.5f, -1f)
                quad(0.5f, -1f, 0.0f, -0.3f, 0.3f, 1f)
                mv(-0.05f, 0.45f); ln(0.2f, 0.45f)
            }
            1 -> { // presas
                mv(-0.55f, -1f); ln(-0.25f, 0.45f); ln(0.05f, -1f)
                mv(0.1f, -1f); ln(0.38f, 0.8f); ln(0.62f, -1f)
                mv(-0.6f, -1f); ln(0.65f, -1f)
            }
            2 -> { // escamas em chevron
                for (k in 0..2) { val y = -0.8f + 0.7f * k; mv(-0.55f, y); ln(0f, y + 0.45f); ln(0.55f, y) }
            }
            3 -> { // olho de dragão
                mv(-0.8f, 0f); quad(-0.8f, 0f, 0f, -0.9f, 0.8f, 0f); quad(0.8f, 0f, 0f, 0.9f, -0.8f, 0f)
                mv(0f, -0.55f); ln(0f, 0.55f)
            }
            else -> { // chifre + espinho
                mv(-0.5f, 1f); quad(-0.5f, 1f, -0.5f, -0.2f, 0.2f, -1f)
                mv(0.5f, 1f); quad(0.5f, 1f, 0.5f, 0f, 0f, -0.35f)
                mv(-0.2f, 0.9f); ln(0.2f, 0.9f)
            }
        }
    }

    companion object {
        const val MAX = 160
    }
}
