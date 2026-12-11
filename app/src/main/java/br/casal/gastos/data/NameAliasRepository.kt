package br.casal.gastos.data

import br.casal.gastos.core.NameQuality
import br.casal.gastos.core.TransactionType
import kotlinx.coroutines.flow.Flow

class NameAliasRepository(private val dao: NameAliasDao) {

    fun observeAll(): Flow<List<NameAliasEntity>> = dao.observeAll()

    /** Procura o alias pelo nome bruto (usa NameQuality.normalizeKey). */
    suspend fun find(rawName: String): NameAliasEntity? {
        val key = NameQuality.normalizeKey(rawName)
        if (key.isBlank()) return null
        return dao.getByKey(key)
    }

    /** Grava/atualiza o alias rawName -> displayName + categoria. */
    suspend fun remember(rawName: String, displayName: String, category: String, type: TransactionType?) {
        val key = NameQuality.normalizeKey(rawName)
        if (key.isBlank() || displayName.isBlank()) return
        dao.upsert(
            NameAliasEntity(
                key = key,
                rawName = rawName.trim(),
                displayName = displayName.trim(),
                category = category,
                type = type,
                updatedAtMillis = System.currentTimeMillis(),
            )
        )
    }
}
