package br.casal.gastos

import android.app.Application
import android.util.Log
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob

class GastosApp : Application() {
    lateinit var container: AppContainer
        private set

    private val applicationScope = CoroutineScope(SupervisorJob() + Dispatchers.Default)

    override fun onCreate() {
        super.onCreate()
        container = AppContainer(this)
        // Sem google-services.json o Firebase não inicializa (isConfigured=false): o app funciona só no celular.
        // A sincronização só envia o que mudou (pendências no Room); nada de reenviar tudo a cada abertura.
        try {
            if (container.sync.isConfigured) {
                container.sync.start(applicationScope)
            }
        } catch (e: Exception) {
            Log.w("GastosApp", "sincronização não iniciada: ${e.javaClass.simpleName}")
        }
    }
}
