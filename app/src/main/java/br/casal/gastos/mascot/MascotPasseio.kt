package br.casal.gastos.mascot

import kotlin.random.Random

/*
 * Diretor do passeio do mascote no Resumo (lógica PURA, testada em MascotPasseioTest): devolve o próximo "passo" da
 * rotina andar -> pausa -> andar -> (voar) -> pausa, sem parar. Quem voa alterna Voar; quem não voa nunca recebe Voar.
 * [Passo.clipe] é o clipe de fundo da caminhada (andar/voar) ou null para ficar parado (idle); [Passo.humor] é um clipe
 * de uma vez só para a pausa (feliz, pensar, tímido...), quando a skin tem.
 * O mundo (Locomocao) segura o mascote dentro da tela: vira nas pontas e nunca passa de X_MIN..X_MAX.
 */
class MascotPasseio(
    private val voa: Boolean,
    private val disponiveis: Set<String>,
    private val random: Random = Random.Default,
) {
    data class Passo(val clipe: String?, val humor: String?, val duracao: Float)

    private var n = 0

    fun proximo(): Passo {
        val i = n++ % CICLO
        return when (i) {
            0, 2 -> andar()
            3 -> if (voa && MascotClipNames.FLY in disponiveis) voar() else andar()
            else -> pausa()
        }
    }

    private fun andar() = Passo(
        if (MascotClipNames.WALK in disponiveis) MascotClipNames.WALK else null,
        null,
        3.2f + random.nextFloat() * 2.4f,
    )

    private fun voar() = Passo(MascotClipNames.FLY, null, 3.6f + random.nextFloat() * 2.0f)

    private fun pausa(): Passo {
        val humor = HUMORES.filter { it in disponiveis }.let { if (it.isEmpty() || random.nextInt(3) == 0) null else it[random.nextInt(it.size)] }
        return Passo(null, humor, 2.2f + random.nextFloat() * 1.6f)
    }

    private companion object {
        const val CICLO = 5
        val HUMORES = listOf(
            MascotClipNames.HAPPY, MascotClipNames.THINK, MascotClipNames.SHY,
            MascotClipNames.SURPRISED, MascotClipNames.WAVE,
        )
    }
}
