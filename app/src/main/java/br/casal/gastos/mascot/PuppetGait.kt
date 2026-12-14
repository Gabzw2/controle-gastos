package br.casal.gastos.mascot

import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.floor
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

/*
 * Andar e voar do puppet: um por PERFIL ([PuppetPerfil]): quadrúpede (o piloto Dragão Negro, abaixo), sentado e coruja (pulinhos),
 * bípede (gingado do pinguim, balanço do pato), slime (pulos com squash & stretch) e serpente (ondulação flutuante). Todos sem
 * patinar e fechando em laço. O texto a seguir descreve o do piloto (os outros seguem a mesma lei: pé de apoio parado no
 * mundo; nos pulos, o corpo só avança no ar, via [PuppetPose.shiftX]).
 *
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
    const val WALK_T = 0.9f

    /** Curso do pé durante o apoio (px de arte), fração do ciclo em apoio e altura do arco do pé em balanço. */
    const val STRIDE = 58f
    const val DUTY = 0.62f
    const val SWING_H = 13f

    /** Velocidade do chão (px de arte/s) que o pé de apoio acompanha. */
    fun walkSpeed(): Float = STRIDE / (DUTY * WALK_T)
    fun walkSpeed(p: PuppetPerfil): Float = p.walkSpeed

    /** Distância que o cenário rola em um ciclo (px de arte): o piso se repete a cada submúltiplo dela. */
    fun walkTravel(): Float = walkSpeed() * WALK_T
    fun walkTravel(p: PuppetPerfil): Float = p.walkSpeed * p.walkT

    /** Fase (0..1) do pé de cada pata: a diagonal A (TP e DL) em 0, a B (TL e DP) em 0,5. Ordem TP, TL, DP, DL. */
    val LEG_PHASE = floatArrayOf(0f, 0.5f, 0.5f, 0f)

    /**
     * Posição do pé em relação ao pé de repouso na fase [u] do passo (0..1): [out]0 = x (+ para a frente), [out]1 = altura
     * (+ para cima). No apoio (u < [DUTY]) x decresce linearmente na velocidade do chão e a altura é 0.
     */
    fun foot(u: Float, out: FloatArray) = foot(u, out, PuppetPerfil.QUADRUPEDE)

    /** Idem para o perfil [p] (curso, duração, apoio e altura do passo do perfil). */
    fun foot(u: Float, out: FloatArray, p: PuppetPerfil) {
        val stride = p.stride
        val duty = p.duty
        val v = p.walkSpeed
        if (u < duty) {
            out[0] = stride * 0.5f - stride * (u / duty)
            out[1] = 0f
        } else {
            val ds = (1f - duty) * p.walkT
            val s = (u - duty) / (1f - duty)
            val s2 = s * s
            val s3 = s2 * s
            val m = -v * ds // tangente (por unidade de s): sai e chega na velocidade do chão
            out[0] = (2f * s3 - 3f * s2 + 1f) * (-stride * 0.5f) + (s3 - 2f * s2 + s) * m +
                (-2f * s3 + 3f * s2) * (stride * 0.5f) + (s3 - s2) * m
            out[1] = p.swingH * sin(PI.toFloat() * s)
        }
    }

    /** O pé da pata [leg] está no apoio (no chão) no tempo [t]? */
    fun inStance(leg: Int, t: Float): Boolean = frac(t / WALK_T - LEG_PHASE[leg]) < DUTY
    fun inStance(leg: Int, t: Float, p: PuppetPerfil): Boolean =
        frac(t / p.walkT - (if (p.id == PuppetPerfil.BIPEDE_ID) BIPED_PHASE[leg] else LEG_PHASE[leg])) < p.duty

    private val ft = FloatArray(2)

    /** Fase (0..1) do pé de cada perna do bípede: perto em 0, longe em 0,5. */
    val BIPED_PHASE = floatArrayOf(0f, 0.5f)

    fun walk(t: Float, o: PuppetPose) = walkQuad(t, o, PuppetPerfil.QUADRUPEDE)

    /** Andar do perfil [p] (preenche [o] por completo, após reset). */
    fun walk(t: Float, o: PuppetPose, p: PuppetPerfil) {
        when (p.id) {
            PuppetPerfil.SENTADO_ID -> walkSentado(t, o, p)
            PuppetPerfil.BIPEDE_ID -> if (p.isHop) walkCoruja(t, o, p) else walkBipede(t, o, p)
            PuppetPerfil.SLIME_ID -> walkSlime(t, o, p)
            PuppetPerfil.SERPENTE_ID -> walkSerpente(t, o, p)
            else -> walkQuad(t, o, p)
        }
    }

    private fun walkQuad(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.walkT
        for (k in 0 until 4) {
            foot(frac(ph - LEG_PHASE[k]), ft, p)
            o.footX[k] = ft[0]; o.footY[k] = ft[1]
        }
        val bob = cos(2f * TAU * (ph - 0.31f))                   // 1 no meio do apoio de cada diagonal (2x por ciclo)
        o.crouch = (7f - 2.2f * bob) * p.legScale                // tronco mais alto no meio do apoio, mais baixo na troca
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
    fun flyTravel(p: PuppetPerfil): Float = p.flySpeed * p.flyT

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

    fun fly(t: Float, o: PuppetPose) = flyQuad(t, o)

    /** Voar do perfil [p]: quadrúpede alado = o piloto; bípede bate as asas; serpente sobe e desce ondulando; os outros flutuam. */
    fun fly(t: Float, o: PuppetPose, p: PuppetPerfil) {
        when (p.id) {
            PuppetPerfil.BIPEDE_ID -> flyBipede(t, o, p)
            PuppetPerfil.SERPENTE_ID -> flySerpente(t, o, p)
            PuppetPerfil.SENTADO_ID, PuppetPerfil.SLIME_ID -> flyFloat(t, o, p)
            else -> flyQuad(t, o)
        }
    }

    private fun flyQuad(t: Float, o: PuppetPose) {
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


    // ------------------------------------------------------------------------------------------------ pulinhos (sentado, coruja, slime)
    /**
     * Pulinhos: [PuppetPerfil.hops] pulos por ciclo. Cada pulo: agacha (preparação), sobe em parábola (no ar o corpo AVANÇA
     * [PuppetPerfil.stride] px em relação ao mundo; no chão fica parado no mundo) e amortece. Aqui sai o que é comum: lift, shiftX
     * e o squash & stretch de [aStretch]/[aAir]/[aLand] (amplitudes); devolve a fase do pulo (0..1). [hopStretch] reaproveita a curva.
     */
    private fun hopCore(t: Float, o: PuppetPose, p: PuppetPerfil, aPre: Float, aAir: Float, aLand: Float): Float {
        val uh = frac(t / p.walkT * p.hops)
        val ua = p.hopPre
        val air = p.hopAir
        val s = (uh - ua) / air
        o.lift = if (s > 0f && s < 1f) 4f * p.hopH * s * (1f - s) else 0f
        val lin = s.coerceIn(0f, 1f)
        val prog = 0.6f * lin + 0.4f * smooth01(lin)          // fração do pulo já avançada no mundo (só muda no ar)
        o.shiftX = p.stride * (prog - uh)                      // relativo à Locomocao (que avança a média): no chão = parado no mundo
        o.stretch = hopStretch(uh, p, aPre, aAir, aLand)
        return uh
    }

    /** Squash & stretch do pulo: agacha antes, estica na subida, achata ao pousar e assenta (periódica C1). */
    private fun hopStretch(uh: Float, p: PuppetPerfil, aPre: Float, aAir: Float, aLand: Float): Float {
        val ua = p.hopPre
        val air = p.hopAir
        val ul = ua + air
        val rest = 1f - ul - 0.07f
        hopTs[0] = 0f; hopTs[1] = ua * 0.78f; hopTs[2] = ua + 0.03f * air; hopTs[3] = ua + 0.5f * air
        hopTs[4] = ul - 0.04f * air; hopTs[5] = ul + 0.07f; hopTs[6] = ul + 0.07f + rest * 0.45f; hopTs[7] = ul + 0.07f + rest * 0.80f
        hopVs[0] = 0f; hopVs[1] = -aPre; hopVs[2] = 0.55f * aAir; hopVs[3] = aAir
        hopVs[4] = 0.5f * aAir; hopVs[5] = -aLand; hopVs[6] = 0.22f * aLand; hopVs[7] = -0.05f * aLand
        return periodic(uh, 1f, hopTs, hopVs)
    }

    private val hopTs = FloatArray(8)
    private val hopVs = FloatArray(8)

    /** Pulo suave 0..1..0 nos limites [a], [b] (fase do pulo). */
    private fun bumpS(x: Float, a: Float, b: Float): Float = if (x <= a || x >= b) 0f else sin(PI.toFloat() * (x - a) / (b - a))

    /** Gato/cachorro sentado: corpo inteiro em arco curto, patas dianteiras alternando, cauda balançando. */
    private fun walkSentado(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.walkT
        val uh = hopCore(t, o, p, 0.07f, 0.05f, 0.08f)
        val ua = p.hopPre
        val ul = ua + p.hopAir
        val inAir = bumpS(uh, ua, ul)
        val hi = ((floor(ph * p.hops).toInt() % 2) + 2) % 2          // qual das duas patas dianteiras lidera neste pulo
        val reach = bumpS(uh, ua * 0.4f, ul + 0.06f)
        for (k in 0 until 4) {
            o.footX[k] = o.shiftX                               // as patas acompanham o corpo (no chão, parado no mundo = relativo ao corpo constante)
            o.footY[k] = 4.5f * inAir
        }
        o.footX[2 + hi] += 8f * reach                           // a pata dianteira da vez estica para a frente
        o.footY[2 + hi] += 6f * reach                           // a pata da vez sai do chão enquanto avança (o outro pé fica plantado)
        o.footX[3 - hi] += 0f
        o.pitch = -0.05f * inAir + 0.035f * bumpS(uh, ul, ul + 0.2f)
        o.lean = 0.02f + 0.012f * sin(TAU * ph * p.hops)
        o.crouch = 1.5f * bumpS(uh, 0f, ua)
        o.sway = 0.8f * sin(TAU * ph)
        o.headDy = 1.6f * bumpS(uh, 0f, ua) - 1.4f * inAir
        o.headAng = 0.03f * sin(TAU * ph * p.hops - 1.2f) - 0.03f * inAir
        o.neck = 0.5f * o.headAng
        o.mane = 0.06f * sin(TAU * ph * p.hops - 1.8f)
        o.breath = 0.022f * sin(TAU * ph * p.hops - 0.4f)
        tailWave(o, ph, 2f, 0.22f)
        o.wingA = 0.10f + 0.20f * inAir; o.wingF = 0.10f + 0.18f * inAir; o.wingTip = 0.1f * sin(TAU * ph * 2f - 1f)
        o.eyeGlow = 0.28f
    }

    /** Coruja: pulinhos curtos de pés juntos, asas se abrindo um pouco no ar. */
    private fun walkCoruja(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.walkT
        val uh = hopCore(t, o, p, 0.07f, 0.06f, 0.09f)
        val ua = p.hopPre
        val ul = ua + p.hopAir
        val inAir = bumpS(uh, ua, ul)
        for (k in 0 until 2) { o.footX[k] = o.shiftX; o.footY[k] = 3f * inAir }
        o.tuck = 0.45f * inAir
        o.wingA = 0.12f + 0.75f * inAir + 0.12f * bumpS(uh, ul, ul + 0.2f)
        o.wingF = 0.12f + 0.68f * inAir + 0.10f * bumpS(uh, ul, ul + 0.2f)
        o.wingLen = 1f - 0.05f * inAir
        o.wingFLen = o.wingLen
        o.pitch = -0.05f * inAir + 0.04f * bumpS(uh, ul, ul + 0.2f)
        o.crouch = 1.2f * bumpS(uh, 0f, ua)
        o.headDy = 1.5f * bumpS(uh, 0f, ua) - 1.2f * inAir
        o.headAng = 0.04f * sin(TAU * ph * p.hops - 1f)
        o.neck = 0.5f * o.headAng
        o.tail1 = 0.10f * sin(TAU * ph * p.hops - 0.6f)
        o.breath = 0.022f * sin(TAU * ph * p.hops - 0.4f)
        o.eyeGlow = 0.28f
    }

    /** Slime: pulos com squash & stretch exagerado, a base espalha ao achatar e o topo atrasa (follow-through). */
    private fun walkSlime(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.walkT
        val uh = hopCore(t, o, p, 0.26f, 0.20f, 0.30f)
        val ua = p.hopPre
        val ul = ua + p.hopAir
        val lag = hopStretch(frac(uh - 0.06f), p, 0.26f, 0.20f, 0.30f)
        o.baseSpread = (-0.9f * o.stretch).coerceIn(-0.18f, 0.5f)
        o.belly = 0.35f * max(0f, -o.stretch)
        o.headDy = 6f * (o.stretch - lag)
        o.headAng = 0.05f * sin(TAU * ph - 0.8f)
        o.pitch = -0.04f * bumpS(uh, ua, ul)
        o.lean = 0.03f * sin(TAU * ph)
        o.eyeGlow = 0.28f
    }

    /** Cauda em onda que viaja do quadril à ponta (periódica no ciclo), [k] ondas por ciclo. */
    private fun tailWave(o: PuppetPose, ph: Float, k: Float, amp: Float) {
        val lag = 0.85f
        o.tail1 = 0.30f * amp * sin(TAU * k * ph)
        o.tail2 = 0.60f * amp * sin(TAU * k * ph - lag)
        o.tail3 = 0.95f * amp * sin(TAU * k * ph - 2f * lag)
        o.tail4 = 1.25f * amp * sin(TAU * k * ph - 3f * lag)
    }

    // ------------------------------------------------------------------------------------------------ bípede
    /**
     * Bípede (pinguim "gingado": balanço lateral forte e curto, asas balançando em oposição; pato "balanco": passo com balanço,
     * cabeça e rabo acompanhando). Pés com o mesmo apoio parado no mundo do quadrúpede (perna perto em 0, longe em 0,5).
     */
    private fun walkBipede(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.walkT
        val gingado = p.estilo == "gingado"
        for (k in 0 until 2) {
            foot(frac(ph - BIPED_PHASE[k]), ft, p)
            o.footX[k] = ft[0]; o.footY[k] = ft[1]
        }
        val mid = p.duty * 0.5f
        val bob = cos(2f * TAU * (ph - mid))                    // 1 no meio do apoio de cada pé (2x por ciclo)
        val side = TAU * (ph - mid)
        if (p.reach > 1f) o.crouch = p.crouchMin + (if (gingado) 2.4f else 2.0f) * 0.5f * (1f - bob)
        else o.lift = 1.2f * (1f + bob) * 0.5f
        if (gingado) {
            o.sway = 5.5f * cos(side)                            // o corpo vai por cima do pé de apoio
            o.lean = 0.10f * sin(side)
            o.pitch = 0.012f * sin(2f * side)
            o.headAng = -0.45f * o.lean + 0.03f * sin(side - 0.8f)
            o.neck = 0.3f * o.headAng
            o.wingA = 0.20f + 0.55f * sin(side + 0.3f)           // as asinhas balançam em oposição, para fora do lado que desce
            o.wingF = 0.20f - 0.55f * sin(side + 0.3f)
            o.wingLen = 1f; o.wingFLen = 1f
            o.tail1 = 0.12f * sin(2f * side - 0.5f)
            o.headDy = 0.8f * sin(2f * side - 0.9f)
        } else {
            o.sway = 2.2f * cos(side)
            o.lean = 0.045f * sin(side) + 0.02f
            o.pitch = 0.016f * sin(2f * side + 0.6f)
            o.headDx = 2.6f * sin(2f * side - 0.7f)              // a cabeça vai e volta a cada passo
            o.headDy = 1.4f * sin(2f * side - 1.5f)
            o.headAng = 0.035f * sin(2f * side - 1.6f) - 0.3f * o.lean
            o.neck = 0.05f * sin(2f * side - 1.1f)
            o.wingA = 0.10f + 0.16f * sin(side - 0.5f)
            o.wingF = 0.10f - 0.14f * sin(side - 0.5f)
            o.tail1 = 0.22f * sin(2f * side - 0.4f) + 0.04f
        }
        o.stretch = 0.010f * bob
        o.breath = 0.022f * sin(TAU * ph - 0.4f)
        o.eyeGlow = 0.28f
    }

    /** Voo do bípede: 2 batidas por ciclo (descida rápida, subida mais lenta com a asa encurtada); patas recolhidas. */
    private fun flyBipede(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.flyT
        val w = TAU * 2f * ph
        val flap = sin(w) + 0.22f * sin(2f * w + 0.6f)          // + = asas para cima
        val flapF = sin(w - 0.4f) + 0.22f * sin(2f * (w - 0.4f) + 0.6f)
        o.wingA = 0.95f + 0.95f * flap
        o.wingF = 0.95f + 0.85f * flapF
        val up = smooth01(cos(w) * 0.5f + 0.5f)                 // 0..1 na subida das asas (cos>0: ângulo crescendo)
        o.wingLen = 1f - 0.16f * up
        o.wingFLen = 1f - 0.14f * smooth01(cos(w - 0.4f) * 0.5f + 0.5f)
        val mid = (p.flyLiftMin + p.flyLiftMax) * 0.5f
        val amp = (p.flyLiftMax - p.flyLiftMin) * 0.5f
        o.lift = mid - amp * sin(w - 0.6f)                      // o corpo sobe no fim da descida das asas
        o.tuck = 1f
        o.pitch = -0.05f * cos(w - 0.6f) - 0.02f
        o.lean = 0.04f
        o.sway = 2.5f * sin(TAU * ph)
        o.stretch = 0.02f * sin(w - 0.9f)
        o.breath = 0.03f * flap.coerceIn(-1f, 1f)
        o.headAng = 0.04f * cos(w - 1.2f) + 0.02f
        o.neck = 0.4f * o.headAng
        o.headDy = -1.2f * sin(w - 1.4f)
        o.tail1 = 0.14f * sin(w - 1.8f)
        o.eyeGlow = 0.35f
    }

    // ------------------------------------------------------------------------------------------------ serpente
    private fun serpWave(o: PuppetPose, ph: Float, amp: Float, lag: Float, extra: Float) {
        for (i in 0 until PuppetPose.SEGS) o.seg[i] = (amp * (0.7f + 0.17f * i)) * sin(TAU * ph - lag * i) + extra
    }

    /** Serpente flutuante: desliza ondulando no ar; a onda viaja da cabeça à cauda, a cabeça compensa e as patinhas balançam. */
    private fun walkSerpente(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.walkT
        serpWave(o, ph, 0.20f, 0.95f, 0.01f)
        o.lift = 3f * sin(TAU * ph - 0.5f)                      // flutuação (a altitude base vem da Locomocao)
        o.lean = 0.03f + 0.012f * sin(TAU * ph + 0.4f)
        o.pitch = 0.02f * sin(TAU * ph - 1.0f)
        o.sway = 1.5f * sin(TAU * ph)
        o.headAng = -0.10f * sin(TAU * ph - 0.95f * 5f) + 0.02f
        o.neck = 0.4f * o.headAng
        o.headDy = 1.4f * sin(TAU * ph - 4.0f)
        o.mane = 0.10f * sin(TAU * ph - 1.3f)
        o.wingF = 0.20f * sin(TAU * ph - 0.6f) + 0.05f           // bracoD
        o.tail1 = 0.12f * sin(TAU * ph - 6.5f)
        o.breath = 0.022f * sin(TAU * ph - 0.4f)
        o.eyeGlow = 0.30f
    }

    /** Voo da serpente: sobe e desce ondulando, com onda maior e a cabeça puxando a subida. */
    private fun flySerpente(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.flyT
        val mid = (p.flyLiftMin + p.flyLiftMax) * 0.5f
        val amp = (p.flyLiftMax - p.flyLiftMin) * 0.5f
        o.lift = mid + amp * sin(TAU * ph)
        serpWave(o, ph * 2f, 0.30f, 0.80f, 0f)
        for (i in 0 until PuppetPose.SEGS) o.seg[i] += 0.05f * cos(TAU * ph) * (i + 1) * 0.3f
        o.pitch = -0.10f * cos(TAU * ph)                        // sobe com o focinho levantado
        o.lean = 0.04f
        o.sway = 4f * sin(TAU * ph + 0.6f)
        o.headAng = 0.06f * cos(TAU * ph - 0.5f)
        o.neck = 0.4f * o.headAng
        o.headDy = -1.5f * cos(TAU * ph - 0.8f)
        o.mane = 0.14f * sin(TAU * 2f * ph - 1.4f)
        o.wingF = 0.28f * sin(TAU * 2f * ph - 0.6f) + 0.1f
        o.tail1 = 0.16f * sin(TAU * 2f * ph - 7f)
        o.breath = 0.03f * sin(TAU * ph)
        o.eyeGlow = 0.40f
    }

    /** Flutuar de quem não tem voo próprio (sentado, slime) mas "voa": levita com leve balanço, patas recolhidas. */
    private fun flyFloat(t: Float, o: PuppetPose, p: PuppetPerfil) {
        val ph = t / p.flyT
        val mid = (p.flyLiftMin + p.flyLiftMax) * 0.5f
        val amp = (p.flyLiftMax - p.flyLiftMin) * 0.5f
        o.lift = mid + amp * sin(TAU * ph)
        o.tuck = 0.8f
        o.pitch = -0.04f * cos(TAU * ph)
        o.lean = 0.03f
        o.sway = 3f * sin(TAU * ph + 0.6f)
        o.stretch = 0.03f * sin(TAU * 2f * ph)
        o.wingA = 0.9f + 0.7f * sin(TAU * 3f * ph); o.wingF = 0.9f + 0.6f * sin(TAU * 3f * ph - 0.4f)
        o.wingLen = 1f - 0.12f * (0.5f + 0.5f * cos(TAU * 3f * ph))
        o.wingFLen = o.wingLen
        o.headDy = -1.0f * cos(TAU * ph - 0.8f)
        o.tail1 = 0.15f * sin(TAU * 2f * ph - 0.5f)
        o.eyeGlow = 0.35f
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

    /** Idem para o perfil [p]. */
    fun scroll(state: String, t: Float, p: PuppetPerfil): Float = when (state) {
        MascotClipNames.WALK -> p.walkSpeed * t
        MascotClipNames.FLY -> p.flySpeed * t
        else -> 0f
    }

    fun floorPeriod(state: String, p: PuppetPerfil): Float = when (state) {
        MascotClipNames.WALK -> walkTravel(p) / 2f
        MascotClipNames.FLY -> flyTravel(p) / 4f
        else -> 1f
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
