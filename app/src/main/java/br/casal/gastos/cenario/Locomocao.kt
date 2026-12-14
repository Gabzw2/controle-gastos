package br.casal.gastos.cenario

import br.casal.gastos.mascot.MascotClipNames
import br.casal.gastos.mascot.PuppetGait
import br.casal.gastos.mascot.PuppetPerfil
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.floor

/*
 * Locomoção do dragão pelo mundo (lógica PURA, testada em LocomocaoTest).
 *
 * ANDAR: o corpo se desloca no chão de X_MIN a X_MAX e volta, virando nas pontas. A velocidade do corpo é EXATAMENTE a do pé
 * de apoio do ciclo ([PuppetGait.walkSpeed] em px de sprite, convertida para px de mundo): o pé de apoio fica parado no
 * mundo (sem patinar). Para isso o avanço é calculado com o tempo de ANIMAÇÃO decorrido no passo (dAnim), não com o tempo
 * real: se o clipe roda mais rápido/lento, o corpo acompanha. Na virada o avanço continua no sentido novo (o flip espelha o
 * sprite; o pé de apoio continua indo para trás em relação ao corpo, então não há patinação).
 * VOAR: avança em x a [VOO_VEL] e sobe/desce em arco (planeio) entre [ALT_VOO_MIN] e [altVooMax]; decola e pousa suave.
 * Outros estados: fica onde está (a altitude desce a 0).
 */
class Locomocao(x0: Float = Mundo.X_CENTRO, esquerda0: Boolean = false, perfil0: PuppetPerfil = PuppetPerfil.QUADRUPEDE) {
    /**
     * Perfil de movimento da skin: a velocidade do andar é a do perfil ([PuppetPerfil.walkSpeed], em px de arte), o voo usa a
     * elevação do perfil e a serpente fica sempre flutuando a [PuppetPerfil.hoverAlt] (altitude de mundo).
     */
    var perfil: PuppetPerfil = perfil0

    /** x dos pés no mundo. */
    var x: Float = x0.coerceIn(Mundo.X_MIN, Mundo.X_MAX)
        private set

    /** Elevação do dragão sobre o chão (px de MUNDO), SEM contar a elevação do ciclo de voo da pose. */
    var altitude = perfil0.hoverAlt
        private set

    /** Olhando para a esquerda (e andando para a esquerda, se estiver em movimento). */
    var esquerda: Boolean = esquerda0

    /** Velocidade horizontal instantânea (px/s, com sinal). */
    var velX = 0f
        private set

    /** Estava andando/voando no último passo (para o chamador decidir o que fazer). */
    var emMovimento = false
        private set

    private var tVoo = 0f
    private var estadoAnt = ""

    /**
     * Avança [dt] s de relógio e [dAnim] s de animação do estado [estado] (use [dtCiclo] para obtê-lo do tempo do clipe).
     * [fator] 0..1 escala a velocidade na mistura de troca de estado (use `PuppetAnimator.mezcla`: os pés ainda estão se soltando).
     * Devolve true se o dragão virou neste passo (para o chamador comandar o flip: `puppet.setFlip(esquerda)`).
     */
    fun atualizar(dt: Float, dAnim: Float, estado: String, reduzido: Boolean = false, fator: Float = 1f): Boolean {
        val d = dt.coerceIn(0f, 0.1f)
        var virou = false
        if (estado != estadoAnt) {
            if (estado == MascotClipNames.FLY) tVoo = 0f
            estadoAnt = estado
        }
        val dirSinal = if (esquerda) -1f else 1f
        velX = 0f
        emMovimento = false
        if (!reduzido && (estado == MascotClipNames.WALK || estado == MascotClipNames.FLY)) {
            val vel = (if (estado == MascotClipNames.WALK) velAndar(perfil) else VOO_VEL) * fator.coerceIn(0f, 1f)
            val da = dAnim.coerceIn(0f, 0.2f)
            // pontas: encosta, vira e segue no sentido oposto (o resto do passo vai para o lado novo)
            var passo = vel * da
            var dir = dirSinal
            var nx = x + dir * passo
            if (nx > Mundo.X_MAX && dir > 0f || nx < Mundo.X_MIN && dir < 0f) {
                val limite = if (dir > 0f) Mundo.X_MAX else Mundo.X_MIN
                val sobra = abs2(nx - limite)
                esquerda = !esquerda; virou = true; dir = -dir
                nx = limite + dir * sobra
            }
            x = nx.coerceIn(Mundo.X_MIN, Mundo.X_MAX)
            velX = if (da > 1e-6f) dir * vel else 0f
            emMovimento = true
            if (estado == MascotClipNames.FLY) tVoo += da
        }
        // altitude: perfil de planeio em voo; volta ao chão com suavização nos outros estados
        val alvoAlt = if (!reduzido && estado == MascotClipNames.FLY) altitudeVoo(tVoo, perfil) else perfil.hoverAlt
        val k = 1f - exp(-(if (alvoAlt > altitude) 2.2f else 3.2f) * d)
        altitude += (alvoAlt - altitude) * k
        if (altitude < 0.01f && alvoAlt == 0f) altitude = 0f
        else if (alvoAlt > 0f && estado != MascotClipNames.FLY && kotlin.math.abs(altitude - alvoAlt) < 0.01f) altitude = alvoAlt
        return virou
    }

    /** Põe o dragão em [novoX] (limitado à faixa andável), sem mexer no resto. */
    fun teleportar(novoX: Float) { x = novoX.coerceIn(Mundo.X_MIN, Mundo.X_MAX) }

    /** Soma a altitude de mundo à elevação da pose (px de SPRITE) para o desenho/aura/sombra. */
    fun elevacaoSprite(): Float = altitude / CenarioGeom.ESCALA_SPRITE

    companion object {
        /** Velocidade do corpo no andar (px de mundo/s) = velocidade do pé de apoio. */
        fun velAndar(): Float = PuppetGait.walkSpeed() * CenarioGeom.ESCALA_SPRITE
        fun velAndar(p: PuppetPerfil): Float = p.walkSpeed * CenarioGeom.ESCALA_SPRITE

        /** Velocidade horizontal do voo (px de mundo/s): ida e volta na faixa andável = 16 s = 2 arcos de [VOO_ARCO_S] (percurso periódico). */
        const val VOO_VEL = 104f

        /** Período do arco de altitude no planeio (s). */
        const val VOO_ARCO_S = 8f

        /** Altitude mínima do arco (px de mundo): logo acima do chão. */
        const val ALT_VOO_MIN = 30f

        /** Altitude máxima: pés (com a elevação máxima do ciclo de voo) chegam a Y_VOO_MIN. */
        val altVooMax: Float
            get() = Mundo.Y_CHAO - Mundo.Y_VOO_MIN - PuppetGait.FLY_LIFT_MAX * CenarioGeom.ESCALA_SPRITE

        /** Altitude máxima do arco para o perfil [p] (pés com a elevação máxima do ciclo de voo do perfil chegam a Y_VOO_MIN). */
        fun altVooMax(p: PuppetPerfil): Float = Mundo.Y_CHAO - Mundo.Y_VOO_MIN - p.flyLiftMax * CenarioGeom.ESCALA_SPRITE

        /** Altitude alvo do arco de voo em [t] s desde a decolagem (começa e termina no meio; sobe de início). */
        fun altitudeVoo(t: Float): Float = altitudeVoo(t, PuppetPerfil.QUADRUPEDE)

        fun altitudeVoo(t: Float, p: PuppetPerfil): Float {
            val u = t / VOO_ARCO_S
            val s = 0.5f - 0.5f * cos(2f * PI.toFloat() * u)
            val minimo = maxOf(ALT_VOO_MIN, p.hoverAlt)
            return minimo + (maxOf(altVooMax(p), minimo) - minimo) * s
        }

        /**
         * Variação do tempo de um clipe em loop de duração [periodo] entre dois quadros ([ant] -> [atual]), tratando a
         * volta do relógio (o tempo do estado dá a volta em [periodo]). Nunca negativo.
         */
        fun dtCiclo(ant: Float, atual: Float, periodo: Float): Float {
            var d = atual - ant
            if (d < 0f) d += periodo * (floor(-d / periodo) + 1f)
            return if (d > periodo / 2f) 0f else d
        }

        private fun abs2(v: Float) = if (v < 0f) -v else v
    }
}
