package br.casal.gastos

import android.content.Context
import br.casal.gastos.data.AppDatabase
import br.casal.gastos.data.NomesLembrados
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.data.treinador.PainelTreinador
import br.casal.gastos.data.treinador.TreinadorRepository
import br.casal.gastos.sync.HouseholdSync

class AppContainer(context: Context) {
    private val appContext = context.applicationContext

    val database: AppDatabase = AppDatabase.create(appContext)
    val repository: TransactionRepository = TransactionRepository(database.transactionDao())
    val nomes: NomesLembrados = NomesLembrados(database.nomeLembradoDao())
    val prefs: UserPrefs = UserPrefs(appContext)

    /** Dívidas, metas, limites, contas fixas, desejos, config da casa, check-ins, motivos e conquistas. */
    val treinador: TreinadorRepository = TreinadorRepository(database, prefs)

    val sync: HouseholdSync = HouseholdSync(appContext, repository, prefs, treinador)

    /** Única fonte do treinador para a UI, as falas e o worker. */
    val painel: PainelTreinador = PainelTreinador(repository, treinador, prefs)

    init {
        // sem Firebase (sem google-services.json) o requestFlush() não faz nada: o app roda só local
        repository.onChanged = { sync.requestFlush() }
        treinador.onChanged = { sync.requestFlush() }
    }
}
