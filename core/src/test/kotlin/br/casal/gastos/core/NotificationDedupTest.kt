package br.casal.gastos.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Test

class NotificationDedupTest {
    private val t = 180_000L * 1000
    @Test fun mesmaJanela() = assertEquals(
        NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, t),
        NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, t + 179_999),
    )
    @Test fun outraJanela() = assertNotEquals(
        NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, t),
        NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, t + 180_000),
    )
    @Test fun diferePorTipoValorBanco() {
        val base = NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, t)
        assertNotEquals(base, NotificationDedup.key("Nubank", 4590, TransactionType.INCOME, t))
        assertNotEquals(base, NotificationDedup.key("Nubank", 4591, TransactionType.EXPENSE, t))
        assertNotEquals(base, NotificationDedup.key("Itaú", 4590, TransactionType.EXPENSE, t))
    }
    @Test fun formato() = assertEquals("Nubank|EXPENSE|4590|1000", NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, t))
}
