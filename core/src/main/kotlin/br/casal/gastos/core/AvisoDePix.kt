package br.casal.gastos.core

/** Perguntas simples sobre um aviso, para explicar nos Ajustes por que ele não entrou. */
object AvisoDePix {
    private val pix = Regex("""\b(pix|transferencia)\b""")
    private val movimento = Regex("""\b(pix|transferencia|compra|pagamento)\b""")

    /** Fala de Pix, compra ou pagamento, mas o banco não mostrou o valor. */
    fun semValor(titulo: String, texto: String): Boolean =
        movimento.containsMatchIn(CategoryGuesser.normalize("$titulo $texto")) && MoneyParser.find("$titulo $texto") == null

    fun temPixComValor(titulo: String, texto: String): Boolean =
        pix.containsMatchIn(CategoryGuesser.normalize("$titulo $texto")) && MoneyParser.find("$titulo $texto") != null
}
