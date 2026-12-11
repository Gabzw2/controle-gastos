package br.casal.gastos

import android.content.Context
import br.casal.gastos.data.AppDatabase
import br.casal.gastos.data.NameAliasRepository
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.sync.HouseholdSync

class AppContainer(context: Context) {
    private val appContext = context.applicationContext

    val database: AppDatabase = AppDatabase.create(appContext)
    val repository: TransactionRepository = TransactionRepository(database.transactionDao())
    val names: NameAliasRepository = NameAliasRepository(database.nameAliasDao())
    val prefs: UserPrefs = UserPrefs(appContext)
    val sync: HouseholdSync = HouseholdSync(appContext, repository, prefs)

    init {
        repository.onChanged = { entity, deleted -> sync.push(entity, deleted) }
    }
}
