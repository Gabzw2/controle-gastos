package br.casal.gastos.update

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class RegrasAtualizacaoTest {
    @Test fun apagaSoVersaoIgualOuMenorQueAInstalada() {
        assertTrue(apkJaInstalado("gastos-casal-v26.apk", 27))
        assertTrue(apkJaInstalado("gastos-casal-v27.apk", 27))
        assertTrue(apkJaInstalado("gastos-casal-v27.apk.parcial", 27))
        assertFalse(apkJaInstalado("gastos-casal-v28.apk", 27))
        assertFalse(apkJaInstalado("gastos-casal-v28.apk.parcial", 27)) // download em curso
    }

    @Test fun naoMexeEmArquivoDeOutroNome() {
        for (n in listOf("foto.jpg", "gastos-casal-v.apk", "gastos-casal-v1.apk.bak", "x-gastos-casal-v1.apk", "gastos-casal-v99999999999.apk")) {
            assertFalse(n, apkJaInstalado(n, 100))
        }
    }

    @Test fun limiteDoGitHubEh403Ou429() {
        assertTrue(limiteDoGitHub(403))
        assertTrue(limiteDoGitHub(429))
        for (c in listOf(200, 404, 500, 503)) assertFalse("$c", limiteDoGitHub(c))
    }
}
