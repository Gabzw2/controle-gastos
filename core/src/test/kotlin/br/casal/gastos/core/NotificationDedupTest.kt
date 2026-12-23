package br.casal.gastos.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class NotificationDedupTest {
    private val t = 180_000L * 1000
    private fun k(bank: String = "Nubank", cents: Long = 4590, type: TransactionType = TransactionType.EXPENSE, at: Long = t, d: String = "Padaria Sol") =
        NotificationDedup.key(bank, cents, type, at, d)

    // antes o balde de 3 min fundia duas compras iguais; agora só o mesmo postTime é o mesmo aviso
    @Test fun mesmoAvisoMesmaChave() = assertEquals(k(), k())
    @Test fun duasComprasIguaisViramDuas() = assertNotEquals(k(), k(at = t + 99_000))
    @Test fun chaveDaV26() {
        assertEquals("Nubank|EXPENSE|4590|padaria sol|1000" to t + 5, NotificationDedup.chaveAntiga(k(at = t + 5)))
        assertEquals(null, NotificationDedup.chaveAntiga("Nubank|EXPENSE|4590|padaria sol|1000"))
        assertEquals(null, NotificationDedup.chaveAntiga("print|EXPENSE|4590|20000|padaria|0"))
    }
    @Test fun diferePorTipoValorBanco() {
        val base = k()
        assertNotEquals(base, k(type = TransactionType.INCOME))
        assertNotEquals(base, k(cents = 4591))
        assertNotEquals(base, k(bank = "Itaú"))
    }
    @Test fun lojasDiferentesMesmoValorNaoColidem() = assertNotEquals(k(d = "PADARIA SOL"), k(d = "MERCADO LUA"))
    @Test fun descricaoNormalizada() = assertEquals(k(d = "Padaria  SOL!"), k(d = "padaria sol"))
    @Test fun descricaoAcentos() = assertEquals(k(d = "Café Açaí"), k(d = "cafe acai"))
    @Test fun formato() = assertEquals("Nubank|EXPENSE|4590|padaria sol|t180000000", k())
    @Test fun semDescricaoPadrao() = assertEquals("Nubank|EXPENSE|4590||t180000000", NotificationDedup.key("Nubank", 4590, TransactionType.EXPENSE, t))

    // ---- RecentNotificationFilter ----
    @Test fun repostDescartado() {
        val f = RecentNotificationFilter()
        assertFalse(f.isRepeat("k1", "Compra", "R$ 10", 1_000))
        assertTrue(f.isRepeat("k1", "Compra", "R$ 10", 2_000))
    }
    @Test fun repostNaViradaDeBaldeDescartado() {
        val f = RecentNotificationFilter()
        assertFalse(f.isRepeat("k1", "Compra", "R$ 10", t + 179_000))
        assertTrue(f.isRepeat("k1", "Compra", "R$ 10", t + 181_000))
    }
    @Test fun textoDiferenteOuChaveDiferenteNaoEhRepost() {
        val f = RecentNotificationFilter()
        assertFalse(f.isRepeat("k1", "Compra", "R$ 10 em A", 0))
        assertFalse(f.isRepeat("k1", "Compra", "R$ 10 em B", 1))
        assertFalse(f.isRepeat("k2", "Compra", "R$ 10 em A", 2))
    }
    @Test fun mesmoTextoDepoisDaJanelaPassa() {
        val f = RecentNotificationFilter()
        assertFalse(f.isRepeat("k1", "a", "b", 0))
        assertFalse(f.isRepeat("k1", "a", "b", 99_000))
    }
    @Test fun mesmoPostTimeNuncaPassa() {
        val f = RecentNotificationFilter()
        assertEquals(Repost.NOVO, f.avaliar("k1", "a", "b", 0, 0))
        assertEquals(Repost.MESMO_AVISO, f.avaliar("k1", "a", "b", 3_600_000, 0))
    }
    @Test fun reenvioCurtoGuardaOPostTimeNovo() {
        val f = RecentNotificationFilter()
        f.avaliar("k1", "a", "b", 0, 0)
        assertEquals(Repost.REPOSTADO, f.avaliar("k1", "a", "b", 5_000, 5_000))
        assertEquals(Repost.MESMO_AVISO, f.avaliar("k1", "a", "b", 60_000, 5_000))
    }
    @Test fun tamanhoLimitado() {
        val f = RecentNotificationFilter(maxEntries = 3)
        for (i in 0 until 5) assertFalse(f.isRepeat("k$i", "a", "b", i.toLong()))
        assertFalse(f.isRepeat("k0", "a", "b", 10)) // já expulsa pelo limite
        assertTrue(f.isRepeat("k4", "a", "b", 11))
    }
}
