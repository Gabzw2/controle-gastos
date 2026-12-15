package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class MascotEventsTest {
    private fun month(income: Long, expense: Long) = MascotMonth(income, expense, null, 0, 0)

    @Test
    fun eventsMapToTheRequestedClips() {
        assertEquals("surpreso", MascotEvents.clipFor(MascotEvent.BIG_EXPENSE))
        assertEquals("comemorar", MascotEvents.clipFor(MascotEvent.GOAL_REACHED))
        assertEquals("comemorar", MascotEvents.clipFor(MascotEvent.INCOME))
        assertEquals("pensar", MascotEvents.clipFor(MascotEvent.BUDGET_EXCEEDED))
        assertEquals("pensar", MascotEvents.clipFor(MascotEvent.NAME_REVIEW))
        assertEquals("dormir", MascotEvents.clipFor(MascotEvent.INACTIVITY))
        assertEquals("timido", MascotEvents.clipFor(MascotEvent.REPEATED_TAPS))
    }

    @Test
    fun nenhumEventoDeFinancasTocaBravo() {
        for (e in MascotEvent.entries) {
            assertTrue("$e", MascotEvents.clipFor(e) != MascotClipNames.ANGRY && MascotEvents.clipFor(e) != MascotClipNames.SAD)
        }
    }

    @Test
    fun eventosDoTreinadorComemoram() {
        val novos = listOf(
            MascotEvent.DEBT_PAID, MascotEvent.DEBT_CLEARED, MascotEvent.GOAL_STEP,
            MascotEvent.STREAK, MascotEvent.ACHIEVEMENT, MascotEvent.PRINT_READ,
        )
        val old = setOf("idle", "feliz", "acenar", "triste", "atencao", "andar")
        for (e in novos) {
            assertEquals("$e", MascotClipNames.CELEBRATE, MascotEvents.clipFor(e))
            assertEquals("$e", MascotClipNames.HAPPY, MascotEvents.fallbackFor(e))
            assertEquals("$e", "feliz", MascotEvents.resolveClip(e) { it in old })
        }
    }

    @Test
    fun everyEventClipIsAKnownClipName() {
        for (e in MascotEvent.entries) {
            assertTrue("$e", MascotEvents.clipFor(e) in MascotClipNames.ALL)
            MascotEvents.fallbackFor(e)?.let { assertTrue("$e fallback", it in MascotClipNames.ALL) }
        }
    }

    @Test
    fun allClipNamesAreUniqueAndHaveLabels() {
        assertEquals(13, MascotClipNames.ALL.size)
        assertEquals(MascotClipNames.ALL.size, MascotClipNames.ALL.toSet().size)
        for (n in MascotClipNames.ALL) assertTrue(n, MascotClipNames.label(n) != n)
    }

    @Test
    fun resolveUsesTheNewClipWhenPresent() {
        val all = MascotClipNames.ALL.toSet()
        assertEquals("surpreso", MascotEvents.resolveClip(MascotEvent.BIG_EXPENSE) { it in all })
    }

    @Test
    fun resolveFallsBackOnOldModels() {
        val old = setOf("idle", "feliz", "acenar", "triste", "atencao", "andar")
        assertEquals("atencao", MascotEvents.resolveClip(MascotEvent.BIG_EXPENSE) { it in old })
        assertEquals("feliz", MascotEvents.resolveClip(MascotEvent.INCOME) { it in old })
        assertEquals("feliz", MascotEvents.resolveClip(MascotEvent.GOAL_REACHED) { it in old })
        assertEquals("atencao", MascotEvents.resolveClip(MascotEvent.BUDGET_EXCEEDED) { it in old })
        assertNull(MascotEvents.resolveClip(MascotEvent.NAME_REVIEW) { it in old })
        assertNull(MascotEvents.resolveClip(MascotEvent.BIG_EXPENSE) { false })
    }

    @Test
    fun transactionEvents() {
        assertEquals(MascotEvent.INCOME, MascotEvents.forTransaction(true, 1_00))
        assertEquals(MascotEvent.INCOME, MascotEvents.forTransaction(true, 8_000_00))
        assertEquals(MascotEvent.BIG_EXPENSE, MascotEvents.forTransaction(false, MascotEvents.BIG_EXPENSE_CENTS))
        assertEquals(MascotEvent.BIG_EXPENSE, MascotEvents.forTransaction(false, 1_200_00))
        assertNull(MascotEvents.forTransaction(false, MascotEvents.BIG_EXPENSE_CENTS - 1))
        assertNull(MascotEvents.forTransaction(false, 45_90))
        assertNull(MascotEvents.forTransaction(true, 0))
    }

    @Test
    fun crossingIntoNegativeBalanceBlowsTheBudget() {
        assertEquals(MascotEvent.BUDGET_EXCEEDED, MascotEvents.forMonth(month(5000_00, 4800_00), month(5000_00, 5100_00)))
        // já estava negativo: não repete
        assertNull(MascotEvents.forMonth(month(5000_00, 5100_00), month(5000_00, 5300_00)))
        // saldo exatamente zero não estoura
        assertNull(MascotEvents.forMonth(month(5000_00, 4000_00), month(5000_00, 5000_00)))
    }

    @Test
    fun crossingTheSavingsGoalCelebrates() {
        // meta = sobrar 20% de 5.000 = 1.000
        assertFalse(MascotEvents.reachedGoal(month(5000_00, 4100_00)))
        assertTrue(MascotEvents.reachedGoal(month(5000_00, 4000_00)))
        assertEquals(MascotEvent.GOAL_REACHED, MascotEvents.forMonth(month(5000_00, 4100_00), month(5000_00, 3900_00)))
        // um ganho que empurra a poupança para a meta também conta
        assertEquals(MascotEvent.GOAL_REACHED, MascotEvents.forMonth(month(4000_00, 3500_00), month(5000_00, 3500_00)))
        // já estava acima: sem repetir
        assertNull(MascotEvents.forMonth(month(5000_00, 3900_00), month(5000_00, 3800_00)))
    }

    @Test
    fun noEventOnFirstOrEmptySnapshot() {
        assertNull(MascotEvents.forMonth(null, month(5000_00, 6000_00)))
        // antes dos dados chegarem (0/0) -> carga inicial não é "estourou"
        assertNull(MascotEvents.forMonth(month(0, 0), month(5000_00, 6000_00)))
        assertNull(MascotEvents.forMonth(month(5000_00, 1000_00), month(5000_00, 1000_00)))
    }

    @Test
    fun budgetBeatsGoalWhenBothCouldFire() {
        // gasto sobe e cruza para negativo; não pode cruzar a meta ao mesmo tempo, mas a prioridade é do estouro
        assertEquals(MascotEvent.BUDGET_EXCEEDED, MascotEvents.forMonth(month(1000_00, 900_00), month(1000_00, 1100_00)))
    }

    @Test
    fun busDeliversTheLastEventOnceWithinTheTtl() {
        MascotEventBus.consume(0L)
        MascotEventBus.post(MascotEvent.NAME_REVIEW, 1_000L)
        MascotEventBus.post(MascotEvent.INCOME, 2_000L)
        assertEquals(MascotEvent.INCOME, MascotEventBus.consume(3_000L))
        assertNull(MascotEventBus.consume(3_001L))
    }

    @Test
    fun busExpiresOldEvents() {
        MascotEventBus.post(MascotEvent.BIG_EXPENSE, 1_000L)
        assertNull(MascotEventBus.consume(1_000L + MascotEventBus.TTL_MS + 1))
        MascotEventBus.post(MascotEvent.BIG_EXPENSE, 1_000L)
        assertNotNull(MascotEventBus.consume(1_000L + MascotEventBus.TTL_MS))
        MascotEventBus.post(null, 5_000L)
        assertNull(MascotEventBus.consume(5_000L))
    }

    private fun assertFalse(b: Boolean) = org.junit.Assert.assertFalse(b)
}
