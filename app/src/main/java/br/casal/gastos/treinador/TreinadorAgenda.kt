package br.casal.gastos.treinador

import android.content.Context
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.ExistingWorkPolicy
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.workDataOf
import java.time.Duration
import java.time.LocalDateTime
import java.time.LocalTime
import java.util.concurrent.TimeUnit

/** Agenda os lembretes do treinador. Sem rede, sem bateria especial: o horário pode derivar e tudo bem. */
object TreinadorAgenda {
    const val DIARIO = "treinador-diario"
    private val HORA = LocalTime.of(9, 0)

    /** Idempotente: chamado a cada abertura do app (GastosApp). */
    fun agendar(context: Context) {
        val req = PeriodicWorkRequestBuilder<TreinadorWorker>(24, TimeUnit.HOURS)
            .setInitialDelay(ateAs9h(LocalDateTime.now()), TimeUnit.MILLISECONDS)
            .build()
        WorkManager.getInstance(context).enqueueUniquePeriodicWork(DIARIO, ExistingPeriodicWorkPolicy.KEEP, req)
    }

    /** "Ainda quer?" do item da lista de desejos, em [emMillis] (24 h depois de anotar ou de "esperar mais"). */
    fun lembrarDesejo(context: Context, desejoId: String, emMillis: Long) {
        val atraso = (emMillis - System.currentTimeMillis()).coerceAtLeast(0)
        val req = OneTimeWorkRequestBuilder<TreinadorWorker>()
            .setInitialDelay(atraso, TimeUnit.MILLISECONDS)
            .setInputData(workDataOf(TreinadorWorker.DESEJO_ID to desejoId))
            .build()
        WorkManager.getInstance(context).enqueueUniqueWork("desejo-$desejoId", ExistingWorkPolicy.REPLACE, req)
    }

    internal fun ateAs9h(agora: LocalDateTime): Long {
        var alvo = agora.toLocalDate().atTime(HORA)
        if (!alvo.isAfter(agora)) alvo = alvo.plusDays(1)
        return Duration.between(agora, alvo).toMillis()
    }
}
