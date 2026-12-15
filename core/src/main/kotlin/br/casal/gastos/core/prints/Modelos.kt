package br.casal.gastos.core.prints

import br.casal.gastos.core.TransactionType
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime

/** Uma linha devolvida pelo OCR, com a caixa em pixels da imagem inteira. */
data class LinhaOcr(val texto: String, val esq: Int, val topo: Int, val dir: Int, val base: Int)

enum class TipoPrint { COMPROVANTE, EXTRATO, FATURA_CARTAO, PEDIDO_LOJA, PEDIDO_DELIVERY, DESCONHECIDO }

enum class Confianca { ALTA, MEDIA, BAIXA }

/** Lançamento que o parser achou no print; a tela de revisão decide se entra. Valor sempre positivo, em centavos. */
data class Candidato(
    val valorCents: Long,
    val tipo: TransactionType,
    val descricao: String,
    val data: LocalDate?,
    val hora: LocalTime?,
    val parcelaAtual: Int?,
    val parcelaTotal: Int?,
    val categoria: String,
    val banco: String?,
    val confianca: Confianca,
    val avisos: List<String>,
)

/**
 * [ignoradas] = linhas com valor (ou rótulo) que foram puladas de propósito: saldo, limite, total, propaganda...
 * [puladas] = as puladas que tinham valor, já como candidatos de confiança baixa (a revisão oferece "Incluir").
 */
data class ResultadoPrint(
    val tipoPrint: TipoPrint,
    val candidatos: List<Candidato>,
    val ignoradas: Int,
    val puladas: List<Candidato> = emptyList(),
)

/** Lançamento que já está no aparelho (confirmado ou na fila "A revisar"), visto pelo dedup. */
data class Existente(
    val id: String,
    val valorCents: Long,
    val tipo: TransactionType,
    val descricao: String,
    val quando: LocalDateTime,
    val pendente: Boolean,
    val horaConfiavel: Boolean,
)

enum class Duplicidade { NOVO, PROVAVEL, CERTO }

data class Veredito(val duplicidade: Duplicidade, val existenteId: String?)
