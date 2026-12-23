package br.casal.gastos.core.treinador

import java.time.LocalDate
import java.time.YearMonth

enum class Estrategia { BOLA_DE_NEVE, AVALANCHE }

/** Por que o gasto aconteceu (pessoal: fica só no aparelho). */
enum class Motivo { NECESSARIO, PLANEJADO, IMPULSO }

/** Check-in do dia: feito pelo usuário ou congelado automaticamente (tolerância de 1 por semana). */
enum class TipoDia { FEITO, CONGELADO }

/** Faixas do índice de saúde: nomes sempre gentis. */
enum class FaixaSaude { FLORESCENDO, EQUILIBRADO, CUIDANDO, RECOMECANDO }

/**
 * Tudo que a UI, as falas e o worker precisam, sempre do mês corrente. Montado por [MontarPainel].
 * Os campos depois de [semana] são acréscimos (com valor padrão) para a conta aberta do hub e para as falas.
 */
data class Painel(
    val hoje: LocalDate,
    val temDados: Boolean,
    val podeGastar: PodeGastar,
    val saude: IndiceSaude,
    val sequencia: EstadoSequencia,
    val envelopes: List<EnvelopeStatus>,
    val avisosEnvelope: List<AvisoEnvelope>,
    val dividas: List<DividaResumo>,
    val plano: PlanoDividas?,
    val metas: List<MetaProgresso>,
    val contasProximas: List<ContaProxima>,
    val desejosProntos: List<DesejoPronto>,
    val perguntas: List<PerguntaMotivo>,
    val gatilhos: Gatilhos,
    val previsao: Previsao?,
    val diasSemGasto: DiasSemGasto,
    val conquistas: Set<String>,
    val conquistasNovas: List<String>,
    val semana: SemanaNumeros,
    // ---- acréscimos (A): conta aberta do "pode gastar" e insumos das falas
    /** max(renda configurada, ganhos do mês). */
    val rendaMesCents: Long = 0,
    val ganhosMesCents: Long = 0,
    val gastosMesCents: Long = 0,
    /** Depósitos em metas + pagamentos de dívida e contas fixas pagas sem lançamento, no mês. */
    val guardadoMesCents: Long = 0,
    val reservadoRestanteCents: Long = 0,
    /** Fila "A revisar". */
    val pendentesRevisao: Int = 0,
    /** Ontem foi congelado (já gravado ou sendo gravado agora). */
    val congelouOntem: Boolean = false,
    /** Soma dos desejos que viraram DESISTIU neste mês ("você se poupou de R$ X"). */
    val poupadoEmDesejosMesCents: Long = 0,
    /** Dívida quitada nas últimas 24 h (nome). */
    val quitouRecente: String? = null,
    /** Marco de meta cruzado por movimento das últimas 24 h: (nome da meta, 25/50/75/100). */
    val marcoRecente: Pair<String, Int>? = null,
    /** Sobras dos envelopes do mês anterior (categoria, centavos), com os limites atuais. */
    val sobrasMesAnterior: List<Pair<String, Long>> = emptyList(),
    /** Reserva de emergência sugerida (3x a média de gastos dos meses fechados disponíveis). */
    val reservaSugeridaCents: Long = 0,
    val estrategia: Estrategia = Estrategia.BOLA_DE_NEVE,
    val extraDividasCents: Long = 0,
    /** Houve check-in feito, lançamento ou movimento ontem (sem isso o app não sabe se ontem foi mesmo sem gasto). */
    val atividadeOntem: Boolean = false,
)

data class DividaResumo(
    val id: String,
    val nome: String,
    val saldoAtualCents: Long,
    val pagoNoMesCents: Long,
    val alvoDoPlano: Boolean,
    val quitacao: YearMonth?,
    /** Juros não informados: a previsão não conta juros. */
    val semJuros: Boolean = false,
)

data class ContaReserva(
    val id: String,
    val nome: String,
    val valorCents: Long,
    val diaVencimento: Int,
    val pagaNoMes: Boolean,
    /** O mês seguinte já foi pago adiantado: não lembrar. */
    val pagaNoProximo: Boolean = false,
)

data class DividaReserva(val parcelaMinCents: Long, val extraCents: Long, val pagoNoMesCents: Long)

data class MetaReserva(val aporteMensalCents: Long, val depositadoNoMesCents: Long)

data class DesejoPronto(val id: String, val nome: String, val valorCents: Long)
