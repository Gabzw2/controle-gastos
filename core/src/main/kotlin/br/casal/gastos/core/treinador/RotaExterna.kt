package br.casal.gastos.core.treinador

/**
 * Rota pedida de fora do app (extra "rota" da notificação, fala do treinador). Só passa nome conhecido ou
 * "divida:<uuid>": qualquer outra coisa é ignorada.
 */
object RotaExterna {
    private val uuid = Regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
    private val formato = Regex("^[a-z]{1,24}(:[0-9a-fA-F-]{36})?$")
    const val DIVIDA = "divida:"

    fun idValido(id: String?): Boolean = id != null && uuid.matches(id)

    /** Checagem barata de formato (antes de saber quais rotas existem). */
    fun formatoOk(rota: String?): Boolean = rota != null && rota.length <= 64 && formato.matches(rota)

    /** (rota, id) se [rota] for um nome de [conhecidas] ou "divida:<uuid>"; senão null. */
    fun validar(rota: String?, conhecidas: Set<String>): Pair<String, String?>? {
        if (!formatoOk(rota) || rota == null) return null
        if (rota.startsWith(DIVIDA)) {
            val id = rota.removePrefix(DIVIDA)
            return if (idValido(id)) "divida" to id else null
        }
        return if (rota in conhecidas) rota to null else null
    }
}
