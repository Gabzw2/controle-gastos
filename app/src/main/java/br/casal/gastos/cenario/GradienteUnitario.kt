package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.withTransform

/*
 * Brilho radial sem criar Brush a cada quadro.
 *
 * O desenho antigo montava um Brush.radialGradient novo (centro, raio e alfa embutidos) para CADA bolha/brilho, a cada
 * quadro: dezenas de objetos + shaders nativos por quadro. Aqui o gradiente é UNITÁRIO (raio 1 na origem, cor opaca
 * -> alfa relativo -> transparente) e fica guardado por cor; a posição e o tamanho vão no transform e o alfa no próprio
 * drawCircle (alfa do Paint x alfa do shader = o mesmo que embutir o alfa nas cores). Mesmo visual (no máximo 1 nível de
 * diferença por arredondamento do 8 bits), zero alocação por quadro depois que a cor foi vista uma vez.
 */
class GradienteUnitario(
    /** Posições das paradas (de 0f a 1f, crescentes) e o alfa relativo em cada uma (a primeira 1, a última 0). */
    private val posicoes: FloatArray,
    private val alfas: FloatArray,
    /** Fim transparente preto (Color.Transparent) em vez de manter o RGB da cor (como o antigo `c.a(0f)`). */
    private val fimPreto: Boolean = false,
) {
    /** Três paradas: 0 -> alfa 1, [parada] -> [alfaParada], 1 -> alfa 0. */
    constructor(parada: Float, alfaParada: Float, fimPreto: Boolean = false) :
        this(floatArrayOf(0f, parada, 1f), floatArrayOf(1f, alfaParada, 0f), fimPreto)

    private val chaves = LongArray(CAP)
    private val brushes = arrayOfNulls<Brush>(CAP)
    private var n = 0

    /** Brush unitário da [cor] (o alfa da própria cor é ignorado; passe o alfa em [discoRadial]). */
    @Synchronized
    fun brush(cor: Color): Brush {
        val k = cor.copy(alpha = 1f).value.toLong()
        var i = ((k xor (k ushr 29)).toInt() * 0x9E3779B1.toInt() ushr 26) and (CAP - 1)
        var passos = 0
        while (passos < CAP) {
            val b = brushes[i]
            if (b == null) {
                val novo = criar(cor)
                if (n < CAP - 8) { chaves[i] = k; brushes[i] = novo; n++ }
                return novo
            }
            if (chaves[i] == k) return b
            i = (i + 1) and (CAP - 1)
            passos++
        }
        return criar(cor)
    }

    private fun criar(cor: Color): Brush {
        val c = cor.copy(alpha = 1f)
        val ult = posicoes.size - 1
        val paradas = Array(posicoes.size) { i ->
            posicoes[i] to (if (i == ult && fimPreto) Color.Transparent else c.copy(alpha = alfas[i]))
        }
        return Brush.radialGradient(*paradas, center = Offset.Zero, radius = 1f)
    }

    private companion object { const val CAP = 64 }
}

/**
 * Para gradientes que não cabem na forma unitária: guarda o Brush pelas cores (já em 8 bits, como o desenho as usa) e pela
 * geometria, então o resultado é idêntico ao de criar um novo. Um cache por forma de gradiente (a chave não diz o tipo).
 */
internal class CacheBrush {
    private val k1 = LongArray(CAP)
    private val k2 = LongArray(CAP)
    private val k3 = LongArray(CAP)
    private val k4 = LongArray(CAP)
    private val brushes = arrayOfNulls<Brush>(CAP)

    inline fun obter(a: Long, b: Long, c: Long = 0L, d: Long = 0L, criar: () -> Brush): Brush =
        achar(a, b, c, d) ?: guardar(a, b, c, d, criar())

    @Synchronized
    fun achar(a: Long, b: Long, c: Long, d: Long): Brush? {
        val i = posicao(a, b, c, d)
        return if (k1[i] == a && k2[i] == b && k3[i] == c && k4[i] == d) brushes[i] else null
    }

    /** Posição ocupada por outra chave é trocada: no pior caso volta a criar o Brush, como antes. */
    @Synchronized
    fun guardar(a: Long, b: Long, c: Long, d: Long, brush: Brush): Brush {
        val i = posicao(a, b, c, d)
        k1[i] = a; k2[i] = b; k3[i] = c; k4[i] = d
        brushes[i] = brush
        return brush
    }

    private fun posicao(a: Long, b: Long, c: Long, d: Long): Int {
        var h = a
        h = h * 31 + b
        h = h * 31 + c
        h = h * 31 + d
        h = h xor (h ushr 32)
        return ((h.toInt() * 0x9E3779B1.toInt()) ushr 21) and (CAP - 1)
    }

    private companion object { const val CAP = 2048 }
}

/**
 * Disco com o gradiente unitário [g] da cor [cor] no centro ([x],[y]), raio [r], alfa [alfa]; [sy] achata em Y em torno do centro.
 * Só chame com alfa > 0 e r > 0.
 */
fun DrawScope.discoRadial(g: GradienteUnitario, x: Float, y: Float, r: Float, cor: Color, alfa: Float, blendMode: BlendMode = BlendMode.SrcOver, sy: Float = 1f) {
    withTransform({ translate(x, y); scale(r, r * sy, Offset.Zero) }) {
        drawCircle(g.brush(cor), radius = 1f, center = Offset.Zero, alpha = alfa.coerceIn(0f, 1f), blendMode = blendMode)
    }
}
