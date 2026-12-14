package br.casal.gastos.cenario

import androidx.compose.ui.geometry.Offset
import kotlin.math.exp
import kotlin.math.max
import kotlin.math.min

/*
 * Câmera do mundo (puro, sem Compose de desenho: roda no harness JVM). Mostra uma janela de Mundo.JANELA x Mundo.JANELA px
 * de arte e segue o alvo (o dragão) com zona morta + mola criticamente amortecida, presa às bordas do mundo.
 *
 * Uso por quadro: camera.atualizar(dt, alvoX = x dos pés do dragão no mundo, alvoY = y do CENTRO do corpo no mundo, reduzido).
 * [x], [y] = canto superior esquerdo da janela em px de arte do mundo. Sempre 0 <= x <= LARGURA-JANELA e 0 <= y <= ALTURA-JANELA.
 */
class CameraCena(x0: Float = 0f, y0: Float = MAX_Y) {
    var x: Float = x0.coerceIn(0f, MAX_X)
        private set
    var y: Float = y0.coerceIn(0f, MAX_Y)
        private set
    var velX = 0f
        private set
    var velY = 0f
        private set

    private var alvoXAnt = 0f
    private var alvoYAnt = 0f
    private var temAnt = false
    private var avX = 0f
    private var avY = 0f

    /** Reposiciona de vez (troca de ambiente, primeira aparição): centra o alvo, sem mola. */
    fun centrar(alvoX: Float, alvoY: Float) {
        x = (alvoX - Mundo.JANELA / 2f).coerceIn(0f, MAX_X)
        y = (alvoY - Mundo.JANELA / 2f).coerceIn(0f, MAX_Y)
        velX = 0f; velY = 0f; temAnt = false; avX = 0f; avY = 0f
    }

    fun atualizar(dt: Float, alvoX: Float, alvoY: Float, reduzido: Boolean) {
        val d = dt.coerceIn(0f, 0.1f)
        // velocidade do alvo (suavizada) para a mola não ficar atrás dele: o dragão nunca encosta na borda da janela
        if (temAnt && d > 1e-4f) {
            val vx = ((alvoX - alvoXAnt) / d).coerceIn(-VEL_MAX, VEL_MAX)
            val vy = ((alvoY - alvoYAnt) / d).coerceIn(-VEL_MAX, VEL_MAX)
            val k = 1f - exp(-8f * d)
            avX += (vx - avX) * k
            avY += (vy - avY) * k
        }
        alvoXAnt = alvoX; alvoYAnt = alvoY; temAnt = true

        val desX = desejado(x, alvoX, avX * AVANCO_S, Mundo.JANELA / 2f, ZONA_X, MAX_X)
        val desY = desejado(y, alvoY, avY * AVANCO_S, Mundo.JANELA / 2f + BIAS_Y, ZONA_Y, MAX_Y)
        if (reduzido) {
            x = desX; y = desY; velX = 0f; velY = 0f
            return
        }
        // mola criticamente amortecida, integrada em passos curtos (estável para qualquer dt)
        var rest = d
        while (rest > 1e-5f) {
            val h = min(rest, 1f / 120f)
            rest -= h
            velX += (-OMEGA * OMEGA * (x - desX) - 2f * OMEGA * velX) * h
            velY += (-OMEGA * OMEGA * (y - desY) - 2f * OMEGA * velY) * h
            x += velX * h
            y += velY * h
        }
        // presa às bordas: nunca passa e mata a velocidade que empurra para fora
        if (x < 0f) { x = 0f; if (velX < 0f) velX = 0f } else if (x > MAX_X) { x = MAX_X; if (velX > 0f) velX = 0f }
        if (y < 0f) { y = 0f; if (velY < 0f) velY = 0f } else if (y > MAX_Y) { y = MAX_Y; if (velY > 0f) velY = 0f }
    }

    /** Posição da câmera que deixa o alvo dentro da zona morta (a atual, se já está dentro), presa às bordas. */
    private fun desejado(atual: Float, alvo: Float, avanco: Float, centroTela: Float, zona: Float, maxV: Float): Float {
        val tela = alvo - atual
        val des = when {
            tela > centroTela + zona -> alvo + max(0f, avanco) - centroTela - zona
            tela < centroTela - zona -> alvo + min(0f, avanco) - centroTela + zona
            else -> atual
        }
        return des.coerceIn(0f, maxV)
    }

    companion object {
        const val MAX_X = Mundo.LARGURA - Mundo.JANELA
        const val MAX_Y = Mundo.ALTURA - Mundo.JANELA

        /** Meia largura/altura (px) da zona morta em torno do centro da janela. */
        const val ZONA_X = 28f
        const val ZONA_Y = 30f

        /** Dragão um pouco abaixo do centro vertical da janela (mostra mais céu em voo). */
        const val BIAS_Y = 18f

        /** Frequência natural da mola (rad/s): ~0,45 s para assentar. */
        const val OMEGA = 6f

        /** Quanto à frente (s) a câmera mira, na velocidade do alvo. */
        const val AVANCO_S = 0.30f

        /** Limite da velocidade do alvo usada no avanço (px/s): um teleporte não vira disparo da câmera. */
        const val VEL_MAX = 240f
    }
}

/**
 * Ponto do mundo -> ponto da janela (px de arte 0..320) para uma camada de fator horizontal [fator] (padrão 1 = palco).
 * O fator vertical segue [CenarioGeom.fatorY].
 */
fun mundoParaTela(mx: Float, my: Float, camera: CameraCena, fator: Float = 1f): Offset =
    Offset(mx - camera.x * fator, my - camera.y * CenarioGeom.fatorY(fator))

/** Inverso de [mundoParaTela] para a camada de fator [fator]. */
fun telaParaMundo(tx: Float, ty: Float, camera: CameraCena, fator: Float = 1f): Offset =
    Offset(tx + camera.x * fator, ty + camera.y * CenarioGeom.fatorY(fator))

/** O ponto (x do mundo, na camada de [fator]) está dentro da janela com folga [margem]? */
fun CameraCena.visivelX(mx: Float, fator: Float = 1f, margem: Float = 0f): Boolean {
    val tx = mx - x * fator
    return tx >= -margem && tx <= Mundo.JANELA + margem
}

