package br.casal.gastos.mascot

import androidx.compose.ui.graphics.Color
import kotlin.math.PI
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

/**
 * Estado animado da aura de UM mascote (contrato com o player de sprites). Compose puro: sem android.*.
 *
 * O player cria um por mascote, chama [update] a cada quadro e desenha, nesta ordem:
 * chão ([drawAuraGround]) -> sombra de contato -> traseira ([drawAuraBack]) -> sprite -> rim tingido com
 * [rimColor] (BlendMode.Plus) -> frontal ([drawAuraFront]).
 *
 * - [compact]: card pequeno (120 dp): menos partículas e menos camadas de desenho.
 * - [reducedMotion]: quadro estático e discreto (sem loop de partículas; [update] só guarda a elevação).
 * - [aura] e [mood] podem ser trocados em tempo real.
 */
class AuraFx(
    aura: MascotAura,
    val compact: Boolean,
    val reducedMotion: Boolean,
    private val seed: Int = 1,
) {
    private val capacity = if (compact) AURA_COMPACT_PARTICLES else AURA_MAX_PARTICLES

    private var moodValue: MascotMood = MascotMood.NEUTRAL

    internal var sim: AuraSim = newSim(aura.tipo)
        private set

    /** Aura atual; trocar o tipo reinicia a simulação (o desenho muda na hora). Trocar só a cor é imediato. */
    var aura: MascotAura = aura
        set(value) {
            if (value == field) return
            val tipoMudou = value.tipo != field.tipo
            field = value
            if (tipoMudou) sim = newSim(value.tipo)
            computeRim()
            rev++
        }

    /** Humor: muda intensidade e ritmo da aura. */
    var mood: MascotMood
        get() = moodValue
        set(value) {
            if (value != moodValue) rev++
            moodValue = value
            val dyn = AuraDynamics.forMood(value)
            if (reducedMotion) sim.settle(dyn, freezeBolts = true) else sim.setTargets(dyn)
            computeRim()
        }

    /** Quanto o mascote está acima do chão agora (px de tela); a traseira/frontal sobem junto, o chão não. */
    var liftPx: Float = 0f
        private set

    /**
     * Versão do desenho: sobe quando a aura muda de aparência (passo da simulação, pulso, troca de tipo/cor/humor). Quem
     * guarda o desenho em cache ([AuraRaster]) só redesenha quando ela muda.
     */
    var rev: Int = 0
        private set

    private var rim: Color = Color.Transparent

    /**
     * Cor para tingir a máscara `<skin>_rim.webp` (desenhe com BlendMode.Plus). O alfa é a intensidade do
     * contorno; Transparent quando não há aura.
     */
    val rimColor: Color get() = rim

    /** Tempo da animação (s), já escalado pela velocidade do humor. */
    val time: Float get() = sim.time

    /** Instâncias reutilizáveis do desenho (sem alocação por quadro). */
    internal val pen = AuraPen()

    /** Avança a aura [dtSec] segundos; [liftPx] = elevação atual do mascote em px de tela. */
    fun update(dtSec: Float, liftPx: Float) {
        setLift(liftPx)
        if (!reducedMotion) sim.update(if (dtSec.isFinite()) dtSec else 0f)
        computeRim()
        rev++
    }

    /** Só atualiza a elevação (px de tela), sem avançar a simulação: a traseira/frontal em cache apenas se deslocam. */
    fun setLift(liftPx: Float) {
        this.liftPx = if (liftPx.isFinite()) liftPx.coerceAtLeast(0f) else 0f
    }

    /** Toque / pouso de pulo / evento: clarão, onda no chão e rajada de partículas. */
    fun pulse(strength: Float) {
        if (reducedMotion || !strength.isFinite() || strength <= 0f) return
        sim.triggerPulse(strength)
        rev++
    }

    private fun newSim(tipo: AuraTipo): AuraSim {
        val s = AuraSim(tipo, capacity, seed = seed * 7919 + tipo.ordinal * 31 + 7)
        val dyn = AuraDynamics.forMood(moodValue)
        if (reducedMotion) {
            s.settle(dyn, freezeBolts = true)
        } else {
            // aquece: a aura já nasce "cheia" em vez de encher aos poucos
            s.setTargets(dyn)
            s.snapToTargets()
            repeat(45) { s.update(1f / 30f) }
        }
        return s
    }

    private fun computeRim() {
        val a = aura
        if (a.isNone) {
            rim = Color.Transparent
            return
        }
        val s = sim
        val t = s.time
        val breath = 0.5f + 0.5f * sin(t * TWO_PI / 2.8f)
        // cintila junto com os arcos elétricos (a mesma função do tempo que o desenho usa)
        val arcE = if (reducedMotion) 0.3f else AuraArcs.energy(a.tipo, t, compact)
        val base: Float = if (reducedMotion) {
            0.30f
        } else {
            when (a.tipo) {
                AuraTipo.FOGO -> 0.44f + 0.16f * sin(t * 11f) * sin(t * 3.7f + 1f) + 0.08f * arcE
                AuraTipo.TROVAO -> 0.22f + 0.46f * arcE + 0.55f * s.flash + 0.06f * sin(t * 37f)
                AuraTipo.GELO -> 0.40f + 0.08f * breath + 0.12f * arcE
                AuraTipo.LUZ -> 0.40f + 0.20f * breath + 0.12f * arcE
                AuraTipo.TREVAS -> 0.28f + 0.18f * breath + 0.22f * arcE + 0.3f * s.flash
                AuraTipo.VENTO -> 0.26f + 0.10f * sin(t * 3.1f) + 0.05f * sin(t * 7.3f) + 0.1f * arcE
                AuraTipo.COSMICO -> 0.34f + 0.12f * sin(t * 4.1f) * sin(t * 1.7f) + 0.1f * arcE
                AuraTipo.DRACONICA -> 0.30f + 0.12f * breath + 0.40f * arcE + 0.35f * s.flash + 0.04f * sin(t * 29f)
                AuraTipo.NENHUMA -> 0f
            }
        }
        val alpha = ((base + 0.35f * min(1f, s.pulse)) * min(1.15f, 0.55f + 0.5f * s.intensity)).coerceIn(0f, 0.89f)
        // só 2 tons (muda o RGB raramente: o player guarda um ColorFilter por RGB)
        val tone = if (a.cor.dark || (!reducedMotion && arcE > 0.5f && a.tipo == AuraTipo.DRACONICA)) AuraPalette.HOT else AuraPalette.LIGHT
        rim = Color(AuraPalette.argb(a.cor, tone, t, 0f)).copy(alpha = alpha)
    }

    init {
        computeRim()
    }

    private companion object {
        const val TWO_PI = (2.0 * PI).toFloat()
    }
}
