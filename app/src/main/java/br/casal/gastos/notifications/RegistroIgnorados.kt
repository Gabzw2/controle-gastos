package br.casal.gastos.notifications

import android.content.Context

/** Últimos avisos ignorados, só neste aparelho. */
object RegistroIgnorados {
    private const val ARQUIVO = "avisos_ignorados"
    private const val CHAVE = "lista"

    private fun prefs(context: Context) = context.applicationContext.getSharedPreferences(ARQUIVO, Context.MODE_PRIVATE)

    fun listar(context: Context): List<Ignorado> = ListaIgnorados.ler(prefs(context).getString(CHAVE, null).orEmpty())

    @Synchronized
    fun anotar(context: Context, aviso: Ignorado) {
        val nova = ListaIgnorados.somar(listar(context), aviso)
        prefs(context).edit().putString(CHAVE, ListaIgnorados.escrever(nova)).apply()
    }
}
