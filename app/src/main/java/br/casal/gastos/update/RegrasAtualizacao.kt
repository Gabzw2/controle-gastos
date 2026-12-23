package br.casal.gastos.update

/* Regras puras do atualizador (testadas na JVM). */

private val APK_BAIXADO = Regex("""gastos-casal-v(\d+)\.apk(\.parcial)?""")

/**
 * APK (ou pedaço de download) da pasta de atualização que já não serve: versão igual ou menor que a [instalada].
 * Um download em curso é sempre de versão maior, então nunca entra aqui.
 */
fun apkJaInstalado(nome: String, instalada: Int): Boolean {
    val versao = APK_BAIXADO.matchEntire(nome)?.groupValues?.get(1)?.toIntOrNull() ?: return false
    return versao <= instalada
}

/** 403 e 429 são o limite de consultas do GitHub (sem login), não falta de internet. */
fun limiteDoGitHub(codigoHttp: Int): Boolean = codigoHttp == 403 || codigoHttp == 429
