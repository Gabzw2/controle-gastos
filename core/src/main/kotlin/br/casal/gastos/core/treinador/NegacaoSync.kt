package br.casal.gastos.core.treinador

/**
 * O Firestore negou (PERMISSION_DENIED) uma escrita do treinador. Dois motivos bem diferentes:
 * - a nuvem já tem uma versão mais nova do doc (as regras exigem updatedAtMillis >= o remoto): a remota vence e a
 *   linha local deixa de ser pendente;
 * - as regras publicadas não têm `match /treinador` (a releitura do doc também é negada): avisar nos Ajustes.
 */
object NegacaoSync {
    /** Esperas para reabrir a escuta negada pelas regras: 1, 5 e 15 min, depois fica em 15. */
    val ESPERAS_REABRIR_MS = longArrayOf(60_000L, 5 * 60_000L, 15 * 60_000L)

    fun esperaReabrirMs(tentativa: Int): Long = ESPERAS_REABRIR_MS[tentativa.coerceIn(0, ESPERAS_REABRIR_MS.lastIndex)]

    /** Releitura deu certo: a negação foi por versão velha se o remoto existe e não é mais antigo que o local. */
    fun versaoVelha(remotoExiste: Boolean, remotoUpdatedAtMillis: Long?, localUpdatedAtMillis: Long): Boolean =
        remotoExiste && remotoUpdatedAtMillis != null && remotoUpdatedAtMillis >= localUpdatedAtMillis
}
