package br.casal.gastos.treinador

import android.content.Context
import android.util.Log
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import br.casal.gastos.GastosApp
import br.casal.gastos.core.treinador.falas.ContaLembrete
import br.casal.gastos.core.treinador.falas.EntradaResumo
import br.casal.gastos.core.treinador.falas.Lembretes
import br.casal.gastos.core.treinador.falas.PrefsLembrete
import br.casal.gastos.core.treinador.falas.Texto
import br.casal.gastos.core.treinador.falas.TipoLembrete
import br.casal.gastos.data.treinador.EstadoDesejo
import br.casal.gastos.ui.treinador.FalasDoPainel
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.first
import java.time.LocalDateTime
import java.time.YearMonth
import java.time.ZoneId

/**
 * Diário (09:00): resumo de domingo, contas de hoje/amanhã e, se ligado, o bom dia. Com [DESEJO_ID]: o "ainda quer?" de um
 * item da lista de desejos. Nada sai entre 21h e 8h. Toda decisão é de [Lembretes] (núcleo, testado); aqui só lê o
 * painel e posta.
 */
class TreinadorWorker(context: Context, params: WorkerParameters) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val desejoId = inputData.getString(DESEJO_ID)
        try {
            val container = (applicationContext as GastosApp).container
            val agora = LocalDateTime.now()
            val permitido = Lembretes.horarioPermitido(agora.toLocalTime())
            when {
                desejoId == null -> if (permitido) diario(container)
                permitido -> lembrarDesejo(container, desejoId)
                else -> TreinadorAgenda.adiarDesejo(
                    applicationContext, desejoId,
                    Lembretes.proximoHorarioPermitido(agora).atZone(ZoneId.systemDefault()).toInstant().toEpochMilli(),
                )
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            // nunca insiste: amanhã tem outro
            Log.w(TAG, "lembrete não saiu: ${e.javaClass.simpleName}")
        }
        if (desejoId == null) {
            try {
                TreinadorAgenda.agendarProximo(applicationContext)
            } catch (e: Exception) {
                // a próxima abertura do app reagenda
                Log.w(TAG, "próximo lembrete não agendado: ${e.javaClass.simpleName}")
            }
        }
        return Result.success()
    }

    private suspend fun lembrarDesejo(container: br.casal.gastos.AppContainer, id: String) {
        val d = container.treinador.observeDesejos().first().firstOrNull { it.id == id } ?: return
        if (d.estado != EstadoDesejo.ESPERANDO) return
        Notificacoes.mostrar(
            applicationContext, "desejo-$id", "Ainda quer ${d.nome}?",
            "Já passaram 24 h desde que você anotou ${d.nome} (${Texto.reais(d.valorCents)}). Se ainda fizer sentido, ótimo; se não, é dinheiro que fica com vocês 💚",
            "desejos",
        )
    }

    private suspend fun diario(container: br.casal.gastos.AppContainer) {
        val zona = ZoneId.systemDefault()
        val prefs = container.prefs
        val p = container.painel.agora(zona)
        val agora = LocalDateTime.now(zona)
        val hoje = p.hoje
        val s = p.semana
        val apertado = p.envelopes.filter { it.limiteCents > 0 }.maxByOrNull { it.pct }?.takeIf { it.pct >= 60 }
        val contaSemana = p.contasProximas.minByOrNull { it.diasAte }
        val resumo = EntradaResumo(
            gastosCents = s.gastosCents,
            gastosSemanaAnteriorCents = s.gastosSemanaAnteriorCents,
            diasSemGasto = s.diasSemGasto,
            sequencia = p.sequencia.atual,
            pagoDividasCents = s.pagoDividasCents,
            guardadoCents = s.guardadoCents,
            podeGastarPorDiaCents = p.podeGastar.porDiaCents,
            ultimoDiaDoMes = YearMonth.from(hoje).lengthOfMonth(),
            topCategoria = s.topCategoria,
            topCategoriaCents = s.topCategoriaCents,
            envelopeMaisApertado = apertado?.let { it.categoria to it.pct },
            gatilho = if (p.gatilhos.amostraSuficiente) p.gatilhos.principal?.let { FalasDoPainel.gatilhoTexto(it) } else null,
            contaDaSemana = contaSemana?.let { it.nome to it.valorCents },
        )
        val lembretes = Lembretes.devidos(
            agora = agora,
            prefs = PrefsLembrete(
                resumoDomingoAtivo = prefs.resumoDomingoAtivo,
                lembretesAtivos = prefs.lembretesAtivos,
                bomDiaAtivo = prefs.bomDiaAtivo,
                ultimoResumoSemanalEpochDay = prefs.ultimoResumoSemanalEpochDay,
                ultimoBomDiaEpochDay = prefs.ultimoPodeGastarDia,
                ultimoAvisoContasEpochDay = AvisoContas.ultimoDia(applicationContext),
            ),
            contas = p.contasProximas.map { ContaLembrete(it.id, it.nome, it.valorCents, it.diasAte) },
            resumo = if (p.temDados) resumo else null,
            podeGastarHojeCents = p.podeGastar.hojeCents,
            podeGastarEstado = p.podeGastar.estado.name,
        )
        for (l in lembretes) {
            val saiu = Notificacoes.mostrar(applicationContext, l.chave, l.titulo, l.texto, l.rota)
            if (!saiu) continue
            when (l.tipo) {
                TipoLembrete.RESUMO_SEMANAL -> prefs.ultimoResumoSemanalEpochDay = hoje.toEpochDay()
                TipoLembrete.BOM_DIA -> prefs.ultimoPodeGastarDia = hoje.toEpochDay()
                TipoLembrete.CONTA -> AvisoContas.registrar(
                    applicationContext, l, hoje.toEpochDay(),
                    p.contasProximas.filter { it.diasAte in 0..1 }
                        .associate { it.id to Lembretes.diaDoVencimento(hoje, it.diasAte) },
                )
            }
        }
    }

    companion object {
        const val DESEJO_ID = "desejoId"
        private const val TAG = "TreinadorWorker"
    }
}
