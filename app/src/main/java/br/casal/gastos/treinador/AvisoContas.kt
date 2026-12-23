package br.casal.gastos.treinador

import android.content.Context
import android.util.Log
import br.casal.gastos.GastosApp
import br.casal.gastos.core.treinador.ContaTreinador
import br.casal.gastos.core.treinador.falas.Lembrete
import br.casal.gastos.core.treinador.falas.Lembretes
import br.casal.gastos.data.treinador.ContaFixaEntity
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

/**
 * Lembra o que foi avisado no aviso único de contas, para sair um só por dia e sumir quando a conta for paga
 * (neste celular ou no outro).
 */
object AvisoContas {
    private const val PREFS = "treinador_avisos"
    private const val DIA = "dia"
    private const val CHAVE = "chave"
    private const val ITENS = "itens"

    private var observando = false

    private fun prefs(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    fun ultimoDia(context: Context): Long = prefs(context).getLong(DIA, Long.MIN_VALUE)

    /** [itens]: id da conta -> dia do vencimento. */
    @Synchronized
    fun registrar(context: Context, aviso: Lembrete, hoje: Long, itens: Map<String, Long>) {
        val p = prefs(context)
        p.getString(CHAVE, null)?.takeIf { it != aviso.chave }?.let { Notificacoes.cancelar(context, it) }
        p.edit().putLong(DIA, hoje).putString(CHAVE, aviso.chave).putStringSet(ITENS, gravar(itens)).apply()
    }

    @Synchronized
    fun atualizar(context: Context, contas: List<ContaFixaEntity>) {
        val p = prefs(context)
        val itens = ler(p.getStringSet(ITENS, null).orEmpty())
        if (itens.isEmpty()) return
        val chave = p.getString(CHAVE, null) ?: return
        val dia = p.getLong(DIA, 0L)
        val devidas = Lembretes.aindaDevidas(
            itens,
            contas.map { ContaTreinador(it.id, it.nome, it.valorCents, it.diaVencimento, it.categoria, it.ativa, it.pagaMes) },
            dia,
        )
        if (devidas.size == itens.size) return
        if (devidas.isEmpty()) {
            Notificacoes.cancelar(context, chave)
        } else if (Notificacoes.visivel(context, chave)) {
            // quem já dispensou o aviso não o recebe de novo
            val novo = Lembretes.avisoContas(devidas, dia)
            Notificacoes.mostrar(context, chave, novo.titulo, novo.texto, novo.rota)
        }
        val ids = devidas.mapTo(HashSet()) { it.id }
        p.edit().putStringSet(ITENS, gravar(itens.filterKeys { it in ids })).apply()
    }

    /** Enquanto o app está vivo, acompanha as contas. */
    @Synchronized
    fun observar(context: Context) {
        val app = context.applicationContext as? GastosApp ?: return
        if (observando) return
        observando = true
        CoroutineScope(SupervisorJob() + Dispatchers.IO).launch {
            try {
                app.container.treinador.observeContas().collect { atualizar(app, it) }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w("AvisoContas", "aviso de contas parou: ${e.javaClass.simpleName}")
            }
        }
    }

    private fun gravar(itens: Map<String, Long>): Set<String> = itens.map { "${it.key}@${it.value}" }.toSet()

    private fun ler(itens: Set<String>): Map<String, Long> = itens.mapNotNull { s ->
        val dia = s.substringAfterLast('@').toLongOrNull() ?: return@mapNotNull null
        s.substringBeforeLast('@') to dia
    }.toMap()
}
