package br.casal.gastos.mascot

/**
 * Teto de ~60 desenhos por segundo para o mascote e o cenário. Em tela de 120 Hz eles eram redesenhados a cada quadro, o
 * dobro do trabalho sem diferença visível. O portão é um só porque fundo, mascote e frente precisam andar no MESMO
 * quadro: quem pergunta com o mesmo instante recebe a mesma resposta. Telas de 60 e 90 Hz não mudam.
 *
 * Só na thread da tela (dentro de withFrameNanos).
 */
class RitmoQuadros {
    private var aceito = Long.MIN_VALUE

    fun desenhar(quadroNanos: Long): Boolean {
        val passou = quadroNanos - aceito
        // passou < 0: relógio voltou (ou primeira vez, em que a conta estoura); não deixa travado
        if (aceito != Long.MIN_VALUE && passou in 1 until MINIMO_NANOS) return false
        aceito = quadroNanos
        return true
    }

    companion object {
        /** Entre o quadro de 120 Hz (8,3 ms) e o de 90 Hz (11,1 ms). */
        const val MINIMO_NANOS = 10_000_000L
        val palco = RitmoQuadros()
    }
}
