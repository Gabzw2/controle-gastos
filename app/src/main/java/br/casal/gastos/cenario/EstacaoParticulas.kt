package br.casal.gastos.cenario

import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.roundToInt
import kotlin.math.sin

/*
 * Motor de partículas das estações: PURO e SEM ESTADO (função da fase do ciclo + câmera), sem alocação por quadro.
 * Cada partícula vive numa janela de tela (320 + 2 x margem px de arte) que dá a volta (wrap); o deslocamento da câmera
 * entra multiplicado pelo fator de paralaxe da camada (0.6 longe, 1.0 meio, 1.35 perto), então a neve/pétalas "ficam
 * presas ao mundo" quando a câmera anda. Todas as voltas por ciclo são inteiras: fase 0 == fase 1 (loop sem emenda).
 */

/** Uma camada de partículas aéreas (profundidade). */
internal class CamadaPart(
    val n: Int,
    val salt: Int,
    /** Fator de paralaxe: 0.6 longe, 1.0 meio, 1.35 perto. */
    val f: Float,
    /** Velocidade de queda (px de arte/s, negativo = sobe) e deriva horizontal (px/s). */
    val velY: Float,
    val velX: Float,
    /** Amplitude do balanço lateral (px). */
    val balanco: Float,
    /** Tamanho (px de arte) e opacidade base da camada (profundidade). */
    val tam: Float,
    val alfa: Float,
    /** Voltas completas de rotação por ciclo (0 = não gira). */
    val giro: Int = 0,
)

internal object EstacaoParticulas {
    /** Orçamento máximo de partículas desenhadas por quadro (todas as camadas somadas, por estação e ambiente). */
    const val ORCAMENTO_MAX = 120
    const val MARGEM = 24f
    const val JANELA = 320f + 2f * MARGEM
    private const val TAB = 512

    /** Sementes pré-alocadas (4 por partícula): nada é sorteado em tempo de desenho. */
    private val SEM = FloatArray(TAB * 4).also {
        for (i in 0 until TAB * 4) it[i] = hash01(i / 4, i % 4 + 7)
    }

    fun hash01(i: Int, salt: Int): Float {
        var x = i * 374761393 + salt * 668265263
        x = (x xor (x ushr 13)) * 1274126177
        x = x xor (x ushr 16)
        return (x and 0xFFFFFF) / 16777216f
    }

    /** Semente k (0..3) da partícula i da camada com [salt]. */
    fun sem(i: Int, salt: Int, k: Int): Float = SEM[(((i + salt * 131) and (TAB - 1)) shl 2) or (k and 3)]

    private fun wrap(v: Float): Float {
        val r = v - floor(v / JANELA) * JANELA
        return r
    }

    /**
     * Posição da partícula [i] da camada [c] (saída em [out]: 0 = x, 1 = y em px de arte da janela 320x320 (pode passar
     * de 0..320 na margem), 2 = giro em voltas (0..1), 3 = sorteio 0..1, 4 = sorteio 2 0..1, 5 = fase de cintilar 0..1).
     * [fase] 0..1 do ciclo de [ciclo] s. Pura: mesma entrada, mesma saída.
     */
    fun posicao(out: FloatArray, c: CamadaPart, i: Int, camX: Float, camY: Float, fase: Float, ciclo: Float) {
        val h0 = sem(i, c.salt, 0)
        val h1 = sem(i, c.salt, 1)
        val h2 = sem(i, c.salt, 2)
        val h3 = sem(i, c.salt, 3)
        val vy = c.velY * (0.75f + 0.5f * h2)
        val ky = if (vy == 0f) 0 else (if (vy < 0f) -1 else 1) * max(1, (abs(vy) * ciclo / JANELA).roundToInt())
        val vx = c.velX * (0.7f + 0.6f * h3)
        val kx = if (vx == 0f) 0 else (if (vx < 0f) -1 else 1) * max(1, (abs(vx) * ciclo / JANELA).roundToInt())
        val sk = 2 + (h1 * 4f).toInt() // balanços por ciclo (inteiro)
        val sway = c.balanco * (0.6f + 0.4f * h2) * sin(2f * PI.toFloat() * (sk * fase + h3))
        val x = wrap(h0 * JANELA + kx * JANELA * fase - camX * c.f + MARGEM) - MARGEM + sway
        val y = wrap(h1 * JANELA + ky * JANELA * fase - camY * c.f + MARGEM) - MARGEM
        val rk = if (c.giro == 0) 0 else (if (h2 < 0.5f) -1 else 1) * (c.giro + (h0 * 2f).toInt())
        out[0] = x
        out[1] = y
        out[2] = frac(h3 + rk * fase)
        out[3] = h2
        out[4] = h0
        out[5] = frac(h1 * 3.1f + 2f * fase)
    }

    private fun frac(x: Float): Float = x - floor(x)

    /** Camadas aéreas de cada estação (mesmas em todos os ambientes; o número efetivo é [contagem]). */
    fun camadas(e: Estacao): Array<CamadaPart> = when (e) {
        Estacao.PRIMAVERA -> PRIMAVERA_C
        Estacao.VERAO -> VERAO_C
        Estacao.OUTONO -> OUTONO_C
        Estacao.INVERNO -> INVERNO_C
        Estacao.FESTAS -> FESTAS_C
        Estacao.PADRAO -> VAZIO
    }

    private val VAZIO = emptyArray<CamadaPart>()
    private val PRIMAVERA_C = arrayOf(
        CamadaPart(14, 11, 0.6f, 14f, 10f, 10f, 6.5f, 0.6f, 2),
        CamadaPart(12, 12, 1.0f, 20f, 14f, 14f, 9.5f, 0.9f, 2),
        CamadaPart(5, 13, 1.35f, 30f, 20f, 18f, 14f, 0.95f, 2),
    )
    private val VERAO_C = arrayOf(
        // poeira dourada/pólen subindo devagar
        CamadaPart(10, 21, 0.6f, -6f, 4f, 8f, 1.6f, 0.5f),
        CamadaPart(8, 22, 1.0f, -9f, 6f, 10f, 2.2f, 0.7f),
    )
    private val OUTONO_C = arrayOf(
        CamadaPart(10, 31, 0.6f, 20f, 12f, 16f, 7f, 0.6f, 2),
        CamadaPart(10, 32, 1.0f, 28f, 16f, 22f, 10.5f, 0.92f, 2),
        CamadaPart(6, 33, 1.35f, 38f, 22f, 26f, 15f, 0.95f, 2),
    )
    private val INVERNO_C = arrayOf(
        CamadaPart(38, 41, 0.6f, 24f, 6f, 6f, 1.4f, 0.65f),
        CamadaPart(28, 42, 1.0f, 40f, 10f, 9f, 2.3f, 0.85f),
        CamadaPart(12, 43, 1.35f, 62f, 16f, 12f, 3.9f, 0.92f),
    )
    private val FESTAS_C = arrayOf(
        // brilhos dourados subindo/flutuando
        CamadaPart(8, 51, 0.6f, -8f, 3f, 8f, 4.2f, 0.6f),
        CamadaPart(8, 52, 1.0f, -12f, 5f, 10f, 5.8f, 0.9f),
    )

    /** Elementos extras (não são camadas): vagalumes/borboletas/lanterninhas/fogos... ver [contagem]. */
    internal const val BORBOLETAS = 4
    internal const val VAGALUMES = 14
    internal const val SOPROS = 5
    internal const val NEVE_BRILHOS = 8
    internal const val LUZES_GUIRLANDA_MAX = 44
    internal const val FOGOS_FAISCAS = 12
    internal const val LUZES_ENFEITE_MAX = 14

    /** Fogos de artifício simultâneos no ambiente (só no céu, sobretudo no Lazer). */
    fun fogos(amb: Ambiente): Int = if (amb == Ambiente.LAZER) 3 else 1

    /**
     * Máximo de elementos desenhados por quadro (camadas aéreas + extras da estação) no ambiente: é o orçamento que os
     * testes conferem contra [ORCAMENTO_MAX].
     */
    fun contagem(e: Estacao, amb: Ambiente): Int {
        val base = camadas(e).sumOf { it.n }
        return base + when (e) {
            Estacao.PRIMAVERA -> BORBOLETAS
            Estacao.VERAO -> VAGALUMES
            Estacao.INVERNO -> SOPROS + NEVE_BRILHOS
            Estacao.FESTAS -> LUZES_GUIRLANDA_MAX + fogos(amb) * FOGOS_FAISCAS + LUZES_ENFEITE_MAX
            else -> 0
        }
    }
}
