package br.casal.gastos.sync

import java.security.MessageDigest
import java.util.Random

/**
 * Lógica pura do sincronismo (sem Android/Firebase), para ser testada na JVM.
 */

/** Estado mostrado nos Ajustes. */
enum class SyncState { DESLIGADO, CONECTANDO, OK, SEM_CONEXAO, ERRO, FORA_DA_CASA }

/** Resultado de entrar numa casa com código de convite. */
enum class JoinResult { OK, CODIGO_INVALIDO, NAO_ENCONTRADO, EXPIRADO, JA_USADO, RECUSADO, SEM_CONEXAO, ERRO, DESLIGADO }

/** Resultado de sair da casa. */
enum class LeaveResult { OK, SEM_CONEXAO, ERRO }

/** Resultado de tirar o outro celular da casa. */
enum class RemoveResult { OK, SEM_OUTRO, RECUSADO, SEM_CONEXAO, ERRO }

/** O que o servidor diz sobre este celular e a casa. DESCONHECIDA = não deu para perguntar. */
enum class Filiacao { MEMBRO, FORA, DESCONHECIDA }

/** Decisões sobre a casa depois de rede caindo no meio ou de acesso negado. */
object Casa {
    /** [negado]: o servidor recusou a leitura da casa (só membro lê). */
    fun filiacao(negado: Boolean, membros: List<*>?, uid: String): Filiacao = when {
        negado -> Filiacao.FORA
        membros == null -> Filiacao.DESCONHECIDA
        uid in membros -> Filiacao.MEMBRO
        else -> Filiacao.FORA
    }

    /** A entrada já aconteceu (tentativa anterior que caiu no meio)? Convite gasto por mim vale se não estou fora. */
    fun jaEntrei(conviteUsadoPorMim: Boolean, filiacao: Filiacao): Boolean =
        filiacao == Filiacao.MEMBRO || (conviteUsadoPorMim && filiacao == Filiacao.DESCONHECIDA)

    /**
     * Estado depois que a escuta cai. Só o servidor confirmando leva a FORA_DA_CASA, e uma queda de rede depois disso
     * não desfaz o aviso. O código da casa nunca é apagado por aqui: regra publicada errada expulsaria todo mundo.
     */
    fun estadoAposQueda(anterior: SyncState, filiacao: Filiacao, semConexao: Boolean): SyncState = when {
        filiacao == Filiacao.FORA -> SyncState.FORA_DA_CASA
        filiacao == Filiacao.MEMBRO && !semConexao -> SyncState.ERRO
        anterior == SyncState.FORA_DA_CASA -> SyncState.FORA_DA_CASA
        semConexao -> SyncState.SEM_CONEXAO
        else -> SyncState.ERRO
    }
}

/** Frase dos Ajustes sobre o andamento do sincronismo. */
fun textoSituacao(estado: SyncState, pendentes: Int): String {
    val faltam = if (pendentes == 1) "Falta enviar 1 item." else "Faltam enviar $pendentes itens."
    return when (estado) {
        SyncState.OK -> if (pendentes > 0) faltam else "Sincronizado."
        SyncState.CONECTANDO -> "Conectando..."
        SyncState.SEM_CONEXAO ->
            "Sem conexão: o que você lançar fica salvo e sobe quando a internet voltar." +
                if (pendentes > 0) " $faltam" else ""
        SyncState.ERRO -> "Erro ao sincronizar. O app tenta de novo sozinho." + if (pendentes > 0) " $faltam" else ""
        SyncState.FORA_DA_CASA -> "Este celular não está mais na casa."
        SyncState.DESLIGADO -> "Sincronização desligada."
    }
}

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

    /** De quanto em quanto tempo a escuta pode ser reaberta com o cursor novo. */
    const val REABRIR_ESCUTA_MS = 24L * 60 * 60_000L

    /** Vale reabrir só se o cursor andou desde a abertura: a consulta nova lê menos e não perde nada. */
    fun deveReabrir(inicioAberto: Long, cursorAgora: Long): Boolean = inicioConsulta(cursorAgora) > inicioAberto

    /** Início da consulta do listener: cursor salvo menos a margem; 0 = sem filtro (primeira vez). */
    fun inicioConsulta(cursorMillis: Long): Long =
        if (cursorMillis <= 0L) 0L else maxOf(0L, cursorMillis - MARGEM_CURSOR_MS)
}
