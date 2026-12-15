package br.casal.gastos.core

import br.casal.gastos.core.TransactionType.EXPENSE
import br.casal.gastos.core.TransactionType.INCOME
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class CategoryGuesserTest {
    private fun e(s: String) = CategoryGuesser.guess(s, EXPENSE)

    @Test fun alimentacao() { assertEquals("Alimentação", e("IFOOD *RESTAURANTE")); assertEquals("Alimentação", e("PADARIA PAO QUENTE")) }
    @Test fun transporte() { assertEquals("Transporte", e("Uber *Trip")); assertEquals("Transporte", e("POSTO IPIRANGA")) }
    @Test fun saude() { assertEquals("Saúde", e("Drogasil 123")); assertEquals("Saúde", e("FARMÁCIA SÃO JOÃO")) }
    @Test fun assinaturas() { assertEquals("Assinaturas", e("NETFLIX.COM")); assertEquals("Assinaturas", e("Amazon Prime")) }
    @Test fun mercado() { assertEquals("Mercado", e("MERCADO BOM PRECO")); assertEquals("Mercado", e("Pão de Açúcar")); assertEquals("Mercado", e("ATACADÃO")) }
    @Test fun moradia() { assertEquals("Moradia", e("Enel SP")); assertEquals("Moradia", e("Condomínio")); assertEquals("Moradia", e("TIM S/A")) }
    @Test fun pets() = assertEquals("Pets", e("PETZ LOJA 5"))
    @Test fun outros() = assertEquals("Outros", e("XYZ LTDA"))
    @Test fun incomeCats() {
        assertEquals("Salário", CategoryGuesser.guess("Salário empresa", INCOME))
        assertEquals("Pix recebido", CategoryGuesser.guess("MARIA SILVA pix", INCOME))
        assertEquals("Reembolso", CategoryGuesser.guess("Estorno compra", INCOME))
        assertEquals("Outros ganhos", CategoryGuesser.guess("MARIA SILVA", INCOME))
    }
    @Test fun listaFixa() {
        assertEquals(18, CategoryGuesser.categories.size)
        assertTrue(CategoryGuesser.expenseCategories.indexOf("Dívidas") == CategoryGuesser.expenseCategories.indexOf("Outros") - 1)
        assertTrue("Outros ganhos" in CategoryGuesser.categories)
    }
}
