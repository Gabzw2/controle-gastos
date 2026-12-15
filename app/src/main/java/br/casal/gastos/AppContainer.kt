package br.casal.gastos

import android.content.Context
import br.casal.gastos.data.AppDatabase
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.sync.HouseholdSync

class AppContainer(context: Context) {
    private val appContext = context.applicationContext

    val database: AppDatabase = AppDatabase.create(appContext)
    val repository: TransactionRepository = TransactionRepository(database.transactionDao())
    val prefs: UserPrefs = UserPrefs(appContext)
    val sync: HouseholdSync = HouseholdSync(appContext, repository, prefs)

    init {
        // sem Firebase (sem google-services.json) o requestFlush() não faz nada: o app roda só local
        repository.onChanged = { sync.requestFlush() }
    }
}
