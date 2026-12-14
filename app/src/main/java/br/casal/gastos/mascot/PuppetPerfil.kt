package br.casal.gastos.mascot

import kotlin.math.sqrt

/*
 * Perfil de movimento de uma skin (campo "perfil" do <skin>_rig.json) e os números do andar/voar dele. Lógica PURA, testada em
 * PuppetPerfilTest. Perfis: "quadrupede" (o piloto Dragão Negro: andar em diagonal), "sentado" (pulinhos), "bipede" (gingado;
 * variantes por espécie), "slime" (pulos com squash & stretch) e "serpente" (flutua ondulando).
 *
 * Todas as velocidades são em px de ARTE por segundo (a Locomocao converte para px de mundo): o corpo anda na velocidade
 * exata do pé de apoio (passos) ou, nos pulos, a média da distância dos pulos (o deslocamento do corpo em relação ao mundo
 * só acontece no ar; no chão o pé/corpo fica parado no mundo).
 */
class PuppetPerfil private constructor(
    /** "quadrupede" | "sentado" | "bipede" | "slime" | "serpente". */
    val id: String,
    /** Variante do andar: "diagonal", "pulinhos", "gingado", "balanco", "pulos", "ondula". */
    val estilo: String,
    /** A skin voa (o estado Voar existe)? */
    val voa: Boolean,
    /** Alcance (coxa+canela) e distância quadril->pé de repouso da perna 0, px de arte (0 sem pernas). */
    val reach: Float,
    val restDist: Float,
    s: Spec,
    /** Multiplicadores de amplitude vindos do rig ("amplitude" no json); padrão 1 = movimento do perfil sem limite. */
    val amp: PuppetAmplitude = PuppetAmplitude.PADRAO,
) {
    /** Ciclo do andar (s). Nos pulos, o ciclo tem [hops] pulos. */
    val walkT: Float = s.walkT

    /** Curso do pé no apoio (passos) ou distância de um pulo (pulinhos), px de arte. */
    val stride: Float = s.stride
    val duty: Float = s.duty
    val swingH: Float = s.swingH

    /** Pulinhos: pulos por ciclo, altura (px), fração do pulo no ar e fração da preparação (agachar). */
    val hops: Int = s.hops
    val hopH: Float = s.hopH
    val hopAir: Float = s.hopAir
    val hopPre: Float = s.hopPre

    /** Escala do alcance das pernas em relação ao piloto (1 = igual). */
    val legScale: Float = s.legScale

    /** Ciclo do voo (s), velocidade do cenário no voo (px de arte/s) e elevação mínima/máxima do corpo (px de arte). */
    val flyT: Float = s.flyT
    val flySpeed: Float = s.flySpeed
    val flyLiftMin: Float = s.flyLiftMin
    val flyLiftMax: Float = s.flyLiftMax

    /** Altura de flutuação em repouso (px de MUNDO): só a serpente flutua sempre. */
    val hoverAlt: Float = s.hoverAlt

    /** Ganho do squash & stretch dos estados de humor (slime exagera) e da respiração no tronco. */
    val stretchGain: Float = s.stretchGain
    val breathStretch: Float = s.breathStretch

    val isQuadrupede: Boolean get() = id == QUADRUPEDE_ID
    val isHop: Boolean get() = hops > 0

    /** Velocidade do corpo no andar (px de arte/s) = velocidade do pé de apoio (ou média dos pulos). */
    val walkSpeed: Float = if (hops > 0) stride * hops / walkT else stride / (duty * walkT)

    /** Distância que o cenário rola em um ciclo de andar / voar (px de arte). */
    val walkTravel: Float get() = walkSpeed * walkT
    val flyTravel: Float get() = flySpeed * flyT

    /** Agachar mínimo (px) para o quadril alcançar o pé no curso inteiro do passo, com folga para dobrar os joelhos. */
    val crouchMin: Float = if (reach > 1f && hops == 0 && id != SERPENTE_ID && id != SLIME_ID) {
        val r = reach * 0.9995f
        val half = stride * 0.5f
        val need = restDist - sqrt(maxOf(0f, r * r - half * half))
        maxOf(0f, need) + 0.10f * reach
    } else 7f

    internal class Spec(
        val walkT: Float, val stride: Float, val duty: Float = 0.62f, val swingH: Float = 13f,
        val hops: Int = 0, val hopH: Float = 0f, val hopAir: Float = 0.4f, val hopPre: Float = 0.2f,
        val legScale: Float = 1f,
        val flyT: Float = 3.6f, val flySpeed: Float = 110f, val flyLiftMin: Float = 67f, val flyLiftMax: Float = 100f,
        val hoverAlt: Float = 0f, val stretchGain: Float = 1f, val breathStretch: Float = 0.30f,
    )

    companion object {
        const val QUADRUPEDE_ID = "quadrupede"
        const val SENTADO_ID = "sentado"
        const val BIPEDE_ID = "bipede"
        const val SLIME_ID = "slime"
        const val SERPENTE_ID = "serpente"
        val IDS = listOf(QUADRUPEDE_ID, SENTADO_ID, BIPEDE_ID, SLIME_ID, SERPENTE_ID)

        /** Alcance da perna traseira do Dragão Negro (px de arte): referência do tamanho do passo do quadrúpede. */
        private const val REF_REACH = 66.4249f

        /** O piloto (Dragão Negro): os números de sempre. Usado quando a skin não tem rig/perfil. */
        val QUADRUPEDE: PuppetPerfil = of(QUADRUPEDE_ID, null, true, 0f, 0f)

        /** Variante do andar do bípede por espécie (o rig pode mandar "andar" no json). */
        fun estiloBipede(especie: String?): String = when (especie) {
            "pinguim" -> "gingado"
            "coruja" -> "pulinhos"
            else -> "balanco"
        }

        /**
         * Monta o perfil. [id] desconhecido vira "quadrupede"; [estilo] null = o padrão do perfil/espécie; [reach] e [restDist]
         * (da perna 0 do rig; 0 se não tiver pernas) ajustam o tamanho do passo ao tamanho da perna do desenho.
         */
        fun of(id: String?, estilo: String?, voa: Boolean, reach: Float, restDist: Float, amp: PuppetAmplitude = PuppetAmplitude.PADRAO): PuppetPerfil {
            val pid = if (id in IDS) id!! else QUADRUPEDE_ID
            return when (pid) {
                SENTADO_ID -> PuppetPerfil(pid, "pulinhos", voa, reach, restDist, Spec(
                    walkT = 1.30f, stride = 34f, hops = 2, hopH = 15f, hopAir = 0.42f, hopPre = 0.20f,
                    flyT = 3.2f, flyLiftMin = 40f, flyLiftMax = 62f, breathStretch = 0.30f,
                ), amp)
                BIPEDE_ID -> {
                    val e = if (estilo in setOf("gingado", "balanco", "pulinhos")) estilo!! else "balanco"
                    val k = if (reach > 1f) (reach / REF_REACH).coerceIn(0.35f, 1.3f) else 0.6f
                    val spec = when (e) {
                        "gingado" -> Spec(walkT = 1.05f, stride = (30f * k).coerceIn(14f, 34f) * amp.passo, duty = 0.64f, swingH = (9f * k).coerceIn(3f, 10f),
                            flyT = 1.5f, flyLiftMin = 36f, flyLiftMax = 56f)
                        "pulinhos" -> Spec(walkT = 1.0f, stride = 24f, hops = 2, hopH = 10f, hopAir = 0.46f, hopPre = 0.16f,
                            flyT = 1.5f, flyLiftMin = 38f, flyLiftMax = 60f)
                        else -> Spec(walkT = 0.82f, stride = (50f * k).coerceIn(18f, 44f) * amp.passo, duty = 0.60f, swingH = (12f * k).coerceIn(3f, 11f),
                            flyT = 1.5f, flyLiftMin = 38f, flyLiftMax = 60f)
                    }
                    PuppetPerfil(pid, e, voa, reach, restDist, spec, amp)
                }
                SLIME_ID -> PuppetPerfil(pid, "pulos", voa, 0f, 0f, Spec(
                    walkT = 1.20f, stride = 56f, hops = 1, hopH = 34f, hopAir = 0.40f, hopPre = 0.22f,
                    flyT = 3.0f, flyLiftMin = 36f, flyLiftMax = 56f, stretchGain = 1.9f, breathStretch = 0.85f,
                ), amp)
                SERPENTE_ID -> PuppetPerfil(pid, "ondula", voa, 0f, 0f, Spec(
                    walkT = 2.4f, stride = 64f * 2.4f * 0.62f, duty = 0.62f, // walkSpeed = 64 px/s
                    flyT = 4.0f, flyLiftMin = 26f, flyLiftMax = 54f, hoverAlt = 34f, breathStretch = 0.45f,
                ), amp)
                else -> {
                    var k = if (reach > 1f) reach / REF_REACH else 1f
                    if (k > 0.92f && k < 1.08f) k = 1f // o Dragão Negro (e quem tem a mesma perna) fica IDÊNTICO ao piloto
                    k = k.coerceIn(0.5f, 1.25f)
                    PuppetPerfil(pid, "diagonal", voa, reach, restDist, Spec(walkT = 0.9f, stride = 58f * k * amp.passo, swingH = 13f * k, legScale = k), amp)
                }
            }
        }
    }
}

/**
 * Limites de amplitude do movimento de uma skin (campo opcional "amplitude" do rig json), multiplicadores 0..1 (padrão 1):
 * [asa] asas/braços em todos os estados; [aceno] extra só no estado Acenar; [cauda] segmentos da cauda; [cadeia] cadeia do corpo
 * da serpente; [cadeiaVoo] extra da cadeia só no voo (corpos enrolados não esticam na vertical); [corpo] balanço/inclinação do tronco;
 * [passo] encurta o curso do passo (pernas curtas).
 */
class PuppetAmplitude(
    val asa: Float = 1f, val aceno: Float = 1f, val cauda: Float = 1f, val cadeia: Float = 1f,
    val cadeiaVoo: Float = 1f, val corpo: Float = 1f, val passo: Float = 1f,
) {
    val isPadrao: Boolean get() = asa == 1f && aceno == 1f && cauda == 1f && cadeia == 1f && cadeiaVoo == 1f && corpo == 1f && passo == 1f

    companion object {
        val PADRAO = PuppetAmplitude()
        private fun g(m: Map<*, *>, k: String): Float = ((m[k] as? Number)?.toFloat() ?: 1f).coerceIn(0f, 1f)
        fun fromJson(m: Map<*, *>?): PuppetAmplitude = if (m == null) PADRAO else PuppetAmplitude(
            g(m, "asa"), g(m, "aceno"), g(m, "cauda"), g(m, "cadeia"), g(m, "cadeiaVoo"), g(m, "corpo"), g(m, "passo"),
        )
    }

    /** Aplica os multiplicadores à pose já calculada do estado [state]. No-op se tudo é 1. */
    fun apply(o: PuppetPose, state: String) {
        if (isPadrao) return
        if (asa != 1f) { o.wingA *= asa; o.wingTip *= asa; o.wingF *= asa; o.wingFold *= asa }
        if (aceno != 1f && state == MascotClipNames.WAVE) { o.wingA *= aceno; o.wingF *= aceno; o.wingTip *= aceno }
        if (cauda != 1f) { o.tail1 *= cauda; o.tail2 *= cauda; o.tail3 *= cauda; o.tail4 *= cauda }
        val cd = if (state == MascotClipNames.FLY) cadeia * cadeiaVoo else cadeia
        if (cd != 1f) for (i in o.seg.indices) o.seg[i] *= cd
        if (corpo != 1f) { o.sway *= corpo; o.lean *= corpo; o.pitch *= corpo; o.stretch *= corpo; o.belly *= corpo }
    }
}
