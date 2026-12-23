package br.casal.gastos.treinador

import android.content.Context
import android.util.Log
import androidx.work.ExistingWorkPolicy
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.workDataOf
import br.casal.gastos.core.treinador.falas.Lembretes
import java.time.Duration
import java.time.LocalDateTime
import java.util.concurrent.TimeUnit

/** Agenda os lembretes do treinador. Sem rede, sem bateria especial: o horário pode atrasar e tudo bem. */
object TreinadorAgenda {
    /** Trabalho periódico das versões antigas (o horário ia derivando). */
    private const val DIARIO_ANTIGO = "treinador-diario"
    /** Cada execução marca a próxima pelo relógio, então o atraso de um dia não passa para os outros. */
    const val DIARIO = "treinador-diario-9h"

    /** Idempotente: chamado a cada abertura do app (GastosApp). */
    fun agendar(context: Context) {
        WorkManager.getInstance(context).cancelUniqueWork(DIARIO_ANTIGO)
        val agora = LocalDateTime.now()
        val hojeAs9 = agora.toLocalDate().atTime(9, 0)
        val quando = if (hojeAs9.isAfter(agora)) hojeAs9 else hojeAs9.plusDays(1)
        enfileirarDiario(context, ExistingWorkPolicy.KEEP, agora, quando)
        try {
            AvisoContas.observar(context)
        } catch (e: Exception) {
            Log.w("TreinadorAgenda", "aviso de contas não observado: ${e.javaClass.simpleName}")
        }
    }

    /** Chamado pelo próprio worker ao terminar: amanhã às 9h, ou às 8h se caiu no horário de silêncio. */
    fun agendarProximo(context: Context) {
        val agora = LocalDateTime.now()
        enfileirarDiario(context, ExistingWorkPolicy.APPEND_OR_REPLACE, agora, Lembretes.proximaExecucao(agora))
    }

    private fun enfileirarDiario(context: Context, politica: ExistingWorkPolicy, agora: LocalDateTime, quando: LocalDateTime) {
        val req = OneTimeWorkRequestBuilder<TreinadorWorker>()
            .setInitialDelay(Duration.between(agora, quando).toMillis(), TimeUnit.MILLISECONDS)
            .build()
        WorkManager.getInstance(context).enqueueUniqueWork(DIARIO, politica, req)
    }

    /** "Ainda quer?" do item da lista de desejos, em [emMillis] (24 h depois de anotar ou de "esperar mais"). */
    fun lembrarDesejo(context: Context, desejoId: String, emMillis: Long) =
        enfileirarDesejo(context, desejoId, emMillis, ExistingWorkPolicy.REPLACE)

    /** O lembrete caiu no horário de silêncio: fica na fila atrás do que está rodando. */
    fun adiarDesejo(context: Context, desejoId: String, emMillis: Long) =
        enfileirarDesejo(context, desejoId, emMillis, ExistingWorkPolicy.APPEND_OR_REPLACE)

    private fun enfileirarDesejo(context: Context, desejoId: String, emMillis: Long, politica: ExistingWorkPolicy) {
        val atraso = (emMillis - System.currentTimeMillis()).coerceAtLeast(0)
        val req = OneTimeWorkRequestBuilder<TreinadorWorker>()
            .setInitialDelay(atraso, TimeUnit.MILLISECONDS)
            .setInputData(workDataOf(TreinadorWorker.DESEJO_ID to desejoId))
            .build()
        WorkManager.getInstance(context).enqueueUniqueWork("desejo-$desejoId", politica, req)
    }
}
