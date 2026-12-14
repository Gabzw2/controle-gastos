package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.sin

/*
 * Andar e voar do puppet (Dragão Negro): CURVAS PERIÓDICAS do ciclo, sem estado e sem mola. Lógica PURA (sem Android e
 * sem Compose), testada em PuppetGaitTest. Tudo é função fechada da fase do ciclo, com número INTEIRO de voltas por ciclo
 * em cada oscilador, então o clipe fecha em loop sem emenda (os quadros da prévia dependem disso).
 *
 * ANDAR (ciclo [WALK_T]): quadrúpede em diagonal (traseira perto + dianteira longe juntas; traseira longe + dianteira
 * perto na outra metade). O personagem anda NO LUGAR: quem se mexe é o cenário/piso, na velocidade [walkSpeed]. Por isso o
 * pé de apoio anda para trás, em relação ao corpo, exatamente a essa velocidade (movimento reto durante o apoio): em
 * coordenadas de mundo ele fica PARADO (sem patinar). O pé em balanço sobe em arco e pousa já na velocidade do chão.
 * O corpo balança 2x por ciclo (mais alto no meio do apoio de cada diagonal) e as asas dão uma batida contida por passo.
 *
 * VOAR (ciclo [FLY_T]): voo baixo planado em 3/4 (nunca de costas): 2 batidas (descida rápida com o corpo subindo, subida
 * mais lenta com a asa encurtada) e um planeio de ~1,5 s com as asas abertas e leve descida. Patas recolhidas para trás
 * (IK com tuck), cauda como leme (segue a velocidade vertical do corpo com atraso por segmento).
 */
object PuppetGait {
    private const val TAU = (2.0 * PI).toFloat()

    // ------------------------------------------------------------------------------------------------ andar
    /** Duração do ciclo de passo (s): 2 passos de cada diagonal. */
    const val WALK_T = 1.2f

    /** Curso do pé durante o apoio (px de arte), fração do ciclo em apoio e altura do arco do pé em balanço. */
    const val STRIDE = 30f
    const val DUTY = 0.62f
    const val SWING_H = 10f

    /** Velocidade do chão (px de arte/s) que o pé de apoio acompanha. */
    fun walkSpeed(): Float = STRIDE / (DUTY * WALK_T)

    /** Distância que o cenário rola em um ciclo (px de arte): o piso se repete a cada submúltiplo dela. */
    fun walkTravel(): Float = walkSpeed() * WALK_T

    /** Fase (0..1) do pé de cada pata: a diagonal A (TP e DL) em 0, a B (TL e DP) em 0,5. Ordem TP, TL, DP, DL. */
    val LEG_PHASE = floatArrayOf(0f, 0.5f, 0.5f, 0f)

    /**
     * Posição do pé em relação ao pé de repouso na fase [u] do passo (0..1): [out]0 = x (+ para a frente), [out]1 = altura
     * (+ para cima). No apoio (u < [DUTY]) x decresce linearmente na velocidade do chão e a altura é 0.
     */
    fun foot(u: Float, out: FloatArray) {
        val v = walkSpeed()
        if (u < DUTY) {
            out[0] = STRIDE * 0.5f - STRIDE * (u / DUTY)
            out[1] = 0f
        } else {
            val ds = (1f - DUTY) * WALK_T
            val s = (u - DUTY) / (1f - DUTY)
            val s2 = s * s
            val s3 = s2 * s
            val m = -v * ds // tangente (por unidade de s): sai e chega na velocidade do chão
            out[0] = (2f * s3 - 3f * s2 + 1f) * (-STRIDE * 0.5f) + (s3 - 2f * s2 + s) * m +
                (-2f * s3 + 3f * s2) * (STRIDE * 0.5f) + (s3 - s2) * m
            out[1] = SWING_H * sin(PI.toFloat() * s)
        }
    }

    /** O pé da pata [leg] está no apoio (no chão) no tempo [t]? */
    fun inStance(leg: Int, t: Float): Boolean = frac(t / WALK_T - LEG_PHASE[leg]) < DUTY

    private val ft = FloatArray(2)

    fun walk(t: Float, o: PuppetPose) {
        val ph = t / WALK_T
        for (k in 0 until 4) {
            foot(frac(ph - LEG_PHASE[k]), ft)
            o.footX[k] = ft[0]; o.footY[k] = ft[1]
        }
        val bob = cos(2f * TAU * (ph - 0.31f))                   // 1 no meio do apoio de cada diagonal (2x por ciclo)
        o.crouch = 7f - 2.2f * bob                               // tronco mais alto no meio do apoio, mais baixo na troca
        o.sway = 1.8f * sin(TAU * ph + 0.5f)
        o.lean = 0.035f + 0.008f * sin(2f * TAU * ph + 0.9f)
        o.pitch = 0.014f * sin(2f * TAU * ph + 0.6f)
        o.stretch = 0.010f * bob
        o.breath = 0.030f * (sin(TAU * ph - 0.4f) + 0.18f * sin(2f * TAU * ph + 0.2f))
        // cabeça com mola compensada: contra-balança o corpo e chega atrasada (follow-through); crina e chifres atrasam mais
        o.neck = 0.030f * sin(2f * TAU * ph - 1.1f)
        o.headAng = 0.026f * sin(2f * TAU * ph - 1.9f) + 0.020f * sin(TAU * ph - 0.5f)
        o.mane = 0.075f * sin(2f * TAU * ph - 2.8f) + 0.030f * sin(TAU * ph - 1.6f)
        o.headDy = 1.1f * sin(2f * TAU * ph - 0.9f)
        o.headDx = 0.8f * sin(TAU * ph - 1.2f)
        // asas: uma batida contida por ciclo, a ponta e a asa da frente atrasadas; encurtam levemente na subida
        val w = TAU * ph + 0.8f
        o.wingA = 0.10f + 0.17f * sin(w) + 0.05f * sin(2f * w + 0.4f)
        o.wingTip = 0.17f * sin(w - 1.0f) + 0.03f
        o.wingF = 0.10f + 0.20f * sin(w - 0.55f)
        o.wingLen = 1f - 0.045f * cos(w)
        o.wingFLen = 1f - 0.04f * cos(w - 0.55f)
        // cauda em onda contínua que viaja do quadril à ponta
        val lag = 0.95f
        o.tail1 = 0.07f * sin(TAU * ph) + 0.015f * sin(2f * TAU * ph - 0.5f) + 0.02f
        o.tail2 = 0.13f * sin(TAU * ph - lag) + 0.025f * sin(2f * TAU * ph - 0.5f - lag * 1.3f) + 0.03f
        o.tail3 = 0.20f * sin(TAU * ph - 2f * lag) + 0.035f * sin(2f * TAU * ph - 0.5f - lag * 2.6f) + 0.03f
        o.tail4 = 0.28f * sin(TAU * ph - 3f * lag) + 0.045f * sin(2f * TAU * ph - 0.5f - lag * 3.9f) + 0.02f
        o.eyeGlow = 0.30f
    }

    // ------------------------------------------------------------------------------------------------ voar
    /** Duração do ciclo de voo (s): 2 batidas + planeio. */
    const val FLY_T = 3.6f

    /** Velocidade (px de arte/s) com que o cenário passa no voo. */
    const val FLY_SPEED = 110f

    fun flyTravel(): Float = FLY_SPEED * FLY_T

    /** Elevação mínima/máxima do corpo no voo (px de arte): 25% e 38% da altura do dragão (266). */
    const val FLY_LIFT_MIN = 67f
    const val FLY_LIFT_MAX = 100f

    // asa de trás (rad, + sobe): batida 1 (descida rápida 0..0,26; subida lenta até 0,74), batida 2, planeio (0,10 rad) e preparo
    private val WT = floatArrayOf(0.00f, 0.09f, 0.18f, 0.26f, 0.40f, 0.56f, 0.74f, 0.83f, 0.92f, 1.00f, 1.14f, 1.30f, 1.48f, 1.80f, 2.20f, 2.90f, 3.30f)
    private val WV = floatArrayOf(0.62f, 0.38f, -0.22f, -0.50f, -0.18f, 0.30f, 0.62f, 0.38f, -0.22f, -0.50f, -0.18f, 0.30f, 0.62f, 0.28f, 0.10f, 0.07f, 0.20f)

    // elevação normalizada 0..1: sobe nas descidas, cede um pouco nas subidas, desce suave no planeio
    private val HT = floatArrayOf(0.00f, 0.30f, 0.74f, 1.04f, 1.48f, 2.60f, 3.30f)
    private val HV = floatArrayOf(0.30f, 0.62f, 0.56f, 1.00f, 0.92f, 0.58f, 0.34f)

    /** Ângulo da asa de trás (rad, + sobe) em [t]. */
    fun wingAngle(t: Float): Float = periodic(t, FLY_T, WT, WV)

    /** Elevação do corpo (px de arte) em [t]. */
    fun flyLift(t: Float): Float = FLY_LIFT_MIN + (FLY_LIFT_MAX - FLY_LIFT_MIN) * ((periodic(t, FLY_T, HT, HV) - 0.30f) / 0.70f).coerceIn(0f, 1.2f)

    private fun d(f: (Float) -> Float, t: Float): Float = (f(t + 0.01f) - f(t - 0.01f)) / 0.02f

    fun fly(t: Float, o: PuppetPose) {
        val ph = t / FLY_T
        val w = wingAngle(t)
        val wv = d(::wingAngle, t)                              // rad/s: negativo na descida
        val h = flyLift(t)
        val hv = d(::flyLift, t)                                // px/s: positivo subindo
        o.lift = h
        o.tuck = 1f
        o.wingA = w
        o.wingTip = (-0.045f * wv).coerceIn(-0.45f, 0.45f)      // a ponta fica para trás da batida
        o.wingF = 0.78f * wingAngle(t - 0.04f) + 0.05f
        val up = smooth01(wv / 3.5f)                            // 0..1 na subida: encurta a asa (ilusão de batida sem rasgar a malha)
        o.wingLen = 1f - 0.17f * up
        o.wingFLen = 1f - 0.14f * up
        o.pitch = (-0.0009f * hv).coerceIn(-0.07f, 0.06f)      // sobe com o focinho levantado, desce com ele baixo
        o.lean = 0.03f + 0.012f * sin(TAU * ph + 0.6f)
        o.sway = 6f * sin(TAU * ph + 0.6f)                     // deslocamento em arco
        o.stretch = (0.0004f * hv).coerceIn(-0.03f, 0.035f)
        o.breath = 0.034f * ((w - 0.2f) / 0.6f).coerceIn(-1f, 1f)   // enche o peito na subida da asa
        val hvL = d(::flyLift, t - 0.10f)
        o.headAng = (0.0011f * hvL).coerceIn(-0.09f, 0.09f) - 0.5f * o.pitch
        o.neck = 0.5f * o.headAng
        o.mane = (0.0018f * d(::flyLift, t - 0.2f)).coerceIn(-0.14f, 0.14f)
        o.headDy = (0.012f * (-hvL)).coerceIn(-3f, 3f)
        // cauda como leme: segue a velocidade vertical do corpo com atraso crescente + oscilação lenta de direção
        val rud = 0.10f * sin(TAU * ph + 2.0f)
        o.tail1 = (-0.0009f * d(::flyLift, t - 0.05f)).coerceIn(-0.12f, 0.12f) + rud * 0.4f
        o.tail2 = (-0.0013f * d(::flyLift, t - 0.12f)).coerceIn(-0.2f, 0.2f) + rud * 0.7f
        o.tail3 = (-0.0017f * d(::flyLift, t - 0.19f)).coerceIn(-0.28f, 0.28f) + rud
        o.tail4 = (-0.0021f * d(::flyLift, t - 0.26f)).coerceIn(-0.36f, 0.36f) + rud * 1.2f
        o.eyeGlow = 0.45f
    }

    // ------------------------------------------------------------------------------------------------ utilidades
    private fun frac(x: Float): Float = x - floor(x)

    private fun smooth01(x: Float): Float {
        val k = x.coerceIn(0f, 1f)
        return k * k * (3f - 2f * k)
    }

    /**
     * Interpolação cúbica de Hermite PERIÓDICA (tangentes de Catmull-Rom) pelos nós ([ts], [vs]), ts crescente em [0, [period]).
     * C1 nos nós: a velocidade é contínua, inclusive na emenda do ciclo.
     */
    internal fun periodic(t: Float, period: Float, ts: FloatArray, vs: FloatArray): Float {
        val n = ts.size
        val x = ((t % period) + period) % period
        var i = n - 1
        for (k in 0 until n) if (ts[k] > x) { i = k - 1; break }
        if (i < 0) i = n - 1
        val j = (i + 1) % n
        val t0 = ts[i]
        val t1 = if (j == 0) ts[0] + period else ts[j]
        val xx = if (x < t0) x + period else x
        val dt = t1 - t0
        val s = (xx - t0) / dt
        fun at(k: Int): Float = vs[((k % n) + n) % n]
        fun tt(k: Int): Float = if (k < 0) ts[k + n] - period else if (k >= n) ts[k - n] + period else ts[k]
        val m0 = (at(i + 1) - at(i - 1)) / (tt(i + 1) - tt(i - 1)) * dt
        val m1 = (at(i + 2) - at(i)) / (tt(i + 2) - tt(i)) * dt
        val s2 = s * s
        val s3 = s2 * s
        return (2f * s3 - 3f * s2 + 1f) * at(i) + (s3 - 2f * s2 + s) * m0 + (-2f * s3 + 3f * s2) * at(i + 1) + (s3 - s2) * m1
    }

    /** Quanto o cenário já rolou (px de arte) após [t] s no [state] (andar ou voar); 0 nos outros estados. */
    fun scroll(state: String, t: Float): Float = when (state) {
        MascotClipNames.WALK -> walkSpeed() * t
        MascotClipNames.FLY -> FLY_SPEED * t
        else -> 0f
    }

    /** Periodicidade do piso: o desenho do piso repete a cada este tanto de rolagem (divide a distância do ciclo). */
    fun floorPeriod(state: String): Float = when (state) {
        MascotClipNames.WALK -> walkTravel() / 2f
        MascotClipNames.FLY -> flyTravel() / 4f
        else -> 1f
    }

}
