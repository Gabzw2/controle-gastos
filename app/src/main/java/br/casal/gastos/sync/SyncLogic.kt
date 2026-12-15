package br.casal.gastos.sync

import java.security.MessageDigest
import java.util.Random

/**
 * Lógica pura do sincronismo (sem Android/Firebase), para ser testada na JVM.
 */

/** Estado mostrado nos Ajustes. */
enum class SyncState { DESLIGADO, CONECTANDO, OK, SEM_CONEXAO, ERRO }

/** Resultado de entrar numa casa com código de convite. */
enum class JoinResult { OK, CODIGO_INVALIDO, NAO_ENCONTRADO, EXPIRADO, JA_USADO, RECUSADO, SEM_CONEXAO, ERRO, DESLIGADO }

/** Resultado de sair da casa. */
enum class LeaveResult { OK, SEM_CONEXAO, ERRO }

/** Lançamento no Firestore: id do documento determinístico quando há dedupKey (conta conjunta). */
object DocIds {
    /** SHA-256 de [texto] em hexadecimal minúsculo. */
    fun sha256Hex(texto: String): String {
        val bytes = MessageDigest.getInstance("SHA-256").digest(texto.toByteArray(Charsets.UTF_8))
        val sb = StringBuilder(bytes.size * 2)
        for (b in bytes) {
            val v = b.toInt() and 0xFF
            sb.append(HEX[v ushr 4]).append(HEX[v and 0x0F])
        }
        return sb.toString()
    }

    /**
     * Com dedupKey: "d" + 32 hex do SHA-256 (o mesmo gasto notificado nos dois celulares cai no MESMO documento).
     * Sem dedupKey: o próprio [id] (UUID) do lançamento.
     */
    fun transacao(id: String, dedupKey: String?): String =
        if (dedupKey.isNullOrEmpty()) id else "d" + sha256Hex(dedupKey).take(32)

    private const val HEX = "0123456789abcdef"
}

/** Reconexão com backoff exponencial. */
object Backoff {
    const val BASE_MS = 2_000L
    const val TETO_MS = 5 * 60_000L

    /** [tentativa] começa em 0: 2 s, 4 s, 8 s ... até 5 min. */
    fun atrasoMs(tentativa: Int): Long {
        if (tentativa <= 0) return BASE_MS
        if (tentativa >= 20) return TETO_MS
        return minOf(BASE_MS shl tentativa, TETO_MS)
    }
}

/** Código da casa (id interno, longo) e código de convite (curto, expira, uso único). */
object Codigos {
    /** Sem caracteres ambíguos (0/O, 1/I). */
    const val ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    const val TAM_CONVITE = 10
    const val TAM_CASA = 20
    const val VALIDADE_CONVITE_MS = 24L * 60 * 60 * 1000

    fun gerar(tamanho: Int, random: Random): String =
        buildString(tamanho) { repeat(tamanho) { append(ALFABETO[random.nextInt(ALFABETO.length)]) } }

    /** Maiúsculas, sem espaços/hífens; null se não for um código de convite válido. */
    fun normalizarConvite(texto: String): String? {
        val n = texto.uppercase().filter { it.isLetterOrDigit() }
        if (n.length != TAM_CONVITE) return null
        if (n.any { it !in ALFABETO }) return null
        return n
    }

    /** "ABCDE-FGHJK" para exibir. */
    fun formatarConvite(codigo: String): String =
        if (codigo.length == TAM_CONVITE) codigo.substring(0, 5) + "-" + codigo.substring(5) else codigo

    fun expirou(expiraEmMillis: Long, agoraMillis: Long): Boolean = agoraMillis >= expiraEmMillis
}

/** Regras de conflito entre cópia local e cópia remota (vence a edição mais nova). */
object Mescla {
    /** Margem ao filtrar o listener por updatedAt (relógios e ordem de chegada). */
    const val MARGEM_CURSOR_MS = 10 * 60_000L

    /** Foto do que existe localmente. */
    data class Local(val updatedAtMillis: Long, val aguardandoRevisao: Boolean)

    /**
     * Aplica o remoto? Sem cópia local: sim. Local ainda em revisão (nunca confirmado aqui): o remoto confirmado/apagado
     * por quem já decidiu vence. Caso contrário só se o remoto for estritamente mais novo.
     */
    fun aplicarRemoto(local: Local?, remotoUpdatedAtMillis: Long): Boolean {
        if (local == null) return true
        if (local.aguardandoRevisao) return true
        return remotoUpdatedAtMillis > local.updatedAtMillis
    }

    /** Carimbo de uma edição local: nunca menor que a versão anterior (relógio atrasado não perde para si mesmo). */
    fun proximoCarimbo(agoraMillis: Long, anteriorMillis: Long): Long =
        maxOf(agoraMillis, anteriorMillis + 1)

    /** Início da consulta do listener: cursor salvo menos a margem; 0 = sem filtro (primeira vez). */
    fun inicioConsulta(cursorMillis: Long): Long =
        if (cursorMillis <= 0L) 0L else maxOf(0L, cursorMillis - MARGEM_CURSOR_MS)
}
