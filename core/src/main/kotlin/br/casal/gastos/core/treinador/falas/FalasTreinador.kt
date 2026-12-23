package br.casal.gastos.core.treinador.falas

import java.time.DayOfWeek
import java.time.YearMonth

/*
 * Falas do treinador financeiro (lógica PURA, testada em FalasTreinadorTest). A entrada é só de primitivos: o app
 * (ui/treinador) converte o Painel do núcleo em [ContextoFalas]. O tom é acolhedor e nunca dá bronca ([Tom]).
 */

/** Botão dentro do balão. [id] = "motivo:IMPULSO", "abrir:treinador", "checkin:abrir", "conta:paga", "desejo:DESISTIU"... */
data class AcaoT(val id: String, val rotulo: String)

/** [tipo] = nome de um FalaTipo do app (ver [TiposFala]); [alvo] = id do lançamento, conta ou desejo dos botões. */
data class FalaT(
    val texto: String,
    val tipo: String,
    val prioridade: Int,
    val acoes: List<AcaoT> = emptyList(),
    val alvo: String? = null,
)

/**
 * Tudo que as falas precisam, em primitivos.
 * - [pergunta]: (txId, centavos, descrição) do gasto grande sem motivo.
 * - [envelopesAviso]: (categoria, pct, restanteCents) dos avisos novos de envelope (80% ou 100%).
 * - [contasProximas]: (nome, valorCents, diasAté) das contas fixas a vencer; [contasIds] traz os ids na mesma ordem.
 * - [desejosProntos]: (id, nome, valorCents) dos desejos que já esperaram 24 h.
 * - [conquistasNovas]: títulos das conquistas ainda não vistas.
 * - [gatilho]: padrão já em texto ("sextas à noite, em Alimentação"), só com amostra suficiente.
 */
data class ContextoFalas(
    val hora: Int,
    val diaSemana: DayOfWeek,
    val primeiraVezHoje: Boolean,
    val faixaSaude: String,
    val podeGastarHojeCents: Long,
    val podeGastarAmanhaCents: Long,
    val podeGastarEstado: String,
    val checkinFeito: Boolean,
    val sequencia: Int,
    val congelouOntem: Boolean,
    val pergunta: Triple<String, Long, String>?,
    val envelopesAviso: List<Triple<String, Int, Long>>,
    val contasProximas: List<Triple<String, Long, Int>>,
    val desejosProntos: List<Triple<String, String, Long>>,
    val conquistasNovas: List<String>,
    val dividaAlvo: String?,
    val quitacaoPrevista: YearMonth?,
    val quitouAgora: String?,
    val metaMarco: Pair<String, Int>?,
    val gatilho: String?,
    val diasSemGasto: Int,
    val semGastoOntem: Boolean,
    val saldoPrevistoCents: Long?,
    val poupadoEmDesejosCents: Long,
    /** Ids das [contasProximas], na mesma ordem (o botão "Já paguei" precisa do id). */
    val contasIds: List<String> = emptyList(),
    /** A dívida alvo não tem juros informados. */
    val quitacaoSemJuros: Boolean = false,
    /**
     * Houve check-in, lançamento ou outro registro ontem. Sem isso, "ontem sem gasto" pode ser só o app esquecido:
     * a fala do dia sem gasto não sai.
     */
    val atividadeOntem: Boolean = false,
)

/** Nomes dos tipos (iguais aos do enum FalaTipo do app). */
object TiposFala {
    const val PERGUNTA_MOTIVO = "PERGUNTA_MOTIVO"
    const val PODE_GASTAR = "PODE_GASTAR"
    const val CHECKIN = "CHECKIN"
    const val CONTA_VENCE = "CONTA_VENCE"
    const val LIMITE = "LIMITE"
    const val DESEJO = "DESEJO"
    const val CONQUISTA = "CONQUISTA"
    const val QUITOU = "QUITOU"
    const val META = "META"
    const val SEM_GASTO = "SEM_GASTO"
    const val SEQUENCIA = "SEQUENCIA"
    const val PREVISAO = "PREVISAO"
    const val DIVIDA = "DIVIDA"
    const val GATILHO = "GATILHO"
}

/** Ids dos botões (o app resolve cada prefixo). */
object AcoesFala {
    const val MOTIVO = "motivo:"
    const val ABRIR = "abrir:"
    const val CHECKIN = "checkin:abrir"
    const val CONTA_PAGA = "conta:paga"
    const val DESEJO = "desejo:"
    const val ESPERA_OK = "espera:ok"

    /** Desejo: "Esperar mais" (não é um estado do desejo: só adia o lembrete). */
    const val ESPERAR_MAIS = "ESPERAR"
}

object FalasTreinador {

    /** Sequências que viram comemoração. */
    val MARCOS_SEQUENCIA = setOf(3, 7, 14, 30)

    /** Estados do "pode gastar" (nomes do enum EstadoPodeGastar do núcleo). */
    private const val SEM_DADOS = "SEM_DADOS"
    private const val ZERADO = "ZERADO"
    private const val JUSTO = "JUSTO"

    private val VER_PLANO = AcaoT("${AcoesFala.ABRIR}treinador", "Ver plano")

    /** Falas do treinador em ordem de prioridade (maior primeiro; empate mantém a ordem de criação). [seed] só varia o texto. */
    fun gerar(c: ContextoFalas, seed: Int): List<FalaT> {
        val out = ArrayList<FalaT>()
        fun v(vararg opcoes: String): String = opcoes[Math.floorMod(seed, opcoes.size)]

        // 100: pergunta do motivo (no máximo uma)
        c.pergunta?.let { (txId, centavos, descricao) ->
            val nome = Texto.curto(descricao.ifBlank { "uma compra" })
            out += FalaT(
                v(
                    "Vi ${Texto.reais(centavos)} em $nome. Como foi essa compra?",
                    "Apareceu ${Texto.reais(centavos)} em $nome. Me conta como foi?",
                ),
                TiposFala.PERGUNTA_MOTIVO, 100,
                listOf(
                    AcaoT("${AcoesFala.MOTIVO}NECESSARIO", "Necessário"),
                    AcaoT("${AcoesFala.MOTIVO}PLANEJADO", "Planejado"),
                    AcaoT("${AcoesFala.MOTIVO}IMPULSO", "Impulso"),
                ),
                alvo = txId,
            )
        }

        // 97 (manhã, 1ª abertura do dia) ou 45 (resto do dia): pode gastar hoje
        val manha = c.primeiraVezHoje && c.hora < 12
        out += podeGastar(c, manha, seed)

        // 95: check-in
        if (!c.checkinFeito && (c.hora >= 17 || c.sequencia >= 3)) {
            val texto = if (c.sequencia >= 3) "Check-in de hoje? Sua sequência está em ${c.sequencia} 🔥"
            else v("Check-in de hoje? Leva 10 segundos", "Bora fazer o check-in de hoje? Leva 10 segundos")
            out += FalaT(texto, TiposFala.CHECKIN, 95, listOf(AcaoT(AcoesFala.CHECKIN, "Fazer agora")))
        }

        // 85: contas vencendo hoje ou amanhã
        c.contasProximas.forEachIndexed { i, (nome, valor, diasAte) ->
            if (diasAte !in 0..1) return@forEachIndexed
            val quando = if (diasAte == 0) "hoje" else "amanhã"
            val id = c.contasIds.getOrNull(i)
            out += FalaT(
                "A conta de ${Texto.curto(nome)} (${Texto.reais(valor)}) vence $quando 📅",
                TiposFala.CONTA_VENCE, 85,
                if (id != null) listOf(AcaoT(AcoesFala.CONTA_PAGA, "Já paguei")) else emptyList(),
                alvo = id,
            )
        }

        // 80 / 70: envelopes
        c.envelopesAviso.forEach { (categoria, pct, restante) ->
            if (pct >= 100) {
                out += FalaT(
                    "O envelope de $categoria fechou este mês. Tudo bem: sobra em outro lugar?",
                    TiposFala.LIMITE, 80, listOf(AcaoT("${AcoesFala.ABRIR}limites", "Ver limites")),
                )
            } else if (pct >= 80) {
                out += FalaT(
                    "$categoria está em $pct%. Ainda cabem ${Texto.reais(restante.coerceAtLeast(0))} até o fim do mês",
                    TiposFala.LIMITE, 70,
                )
            }
        }

        // 65: desejos que já esperaram 24 h
        c.desejosProntos.forEach { (id, nome, valor) ->
            out += FalaT(
                "Ainda quer ${Texto.curto(nome)} (${Texto.reais(valor)})?",
                TiposFala.DESEJO, 65,
                listOf(
                    AcaoT("${AcoesFala.DESEJO}COMPROU", "Comprar"),
                    AcaoT("${AcoesFala.DESEJO}${AcoesFala.ESPERAR_MAIS}", "Esperar mais"),
                    AcaoT("${AcoesFala.DESEJO}DESISTIU", "Desisti"),
                ),
                alvo = id,
            )
        }

        // 60: conquistas, dívida quitada, marco de meta
        c.conquistasNovas.forEach { titulo ->
            out += FalaT("Conquista nova: $titulo! 🏅", TiposFala.CONQUISTA, 60, listOf(AcaoT("${AcoesFala.ABRIR}conquistas", "Ver")))
        }
        c.quitouAgora?.let { nome ->
            out += FalaT(
                "Vocês quitaram ${Texto.curto(nome)}! Que orgulho 🎉",
                TiposFala.QUITOU, 60, listOf(AcaoT("${AcoesFala.ABRIR}dividas", "Ver")),
            )
        }
        c.metaMarco?.let { (nome, marco) ->
            val texto = if (marco >= 100) "Meta ${Texto.curto(nome)} completa! 🎯" else "${Texto.curto(nome)} chegou a $marco% 🐷"
            out += FalaT(texto, TiposFala.META, 60, listOf(AcaoT("${AcoesFala.ABRIR}metas", "Ver")))
        }
        if (c.poupadoEmDesejosCents > 0) {
            out += FalaT(
                "Esperar valeu: você se poupou de ${Texto.reais(c.poupadoEmDesejosCents)} este mês 🌱",
                TiposFala.DESEJO, 55,
            )
        }

        // 50: dia sem gasto, sequência, congelamento
        if (c.semGastoOntem && c.atividadeOntem) {
            out += FalaT(
                if (c.diasSemGasto > 1) "Ontem foi dia sem gasto. Já são ${Texto.dias(c.diasSemGasto)} assim este mês 🎉"
                else "Ontem foi um dia sem gasto 🎉",
                TiposFala.SEM_GASTO, 50,
            )
        }
        if (c.congelouOntem) {
            out += FalaT(
                "Ontem ficou sem check-in, então usei o congelamento por você ❄️ A sequência continua",
                TiposFala.SEQUENCIA, 50,
            )
        }
        if (c.checkinFeito && c.sequencia in MARCOS_SEQUENCIA) {
            out += FalaT("${c.sequencia} dias seguidos de check-in! Bonito de ver 🔥", TiposFala.SEQUENCIA, 50)
        }

        // 40: previsão, dívida, gatilho
        c.saldoPrevistoCents?.let { saldo ->
            out += if (saldo >= 0) {
                FalaT("No ritmo atual, o mês fecha com ${Texto.reais(saldo)} sobrando 📈", TiposFala.PREVISAO, 40)
            } else {
                FalaT(
                    "No ritmo atual, faltariam ${Texto.reais(saldo)} no fim do mês. Dá tempo de ajustar, um dia de cada vez 🌱",
                    TiposFala.PREVISAO, 40, listOf(VER_PLANO),
                )
            }
        }
        if (c.dividaAlvo != null && c.quitacaoPrevista != null) {
            out += FalaT(
                "No ritmo atual, ${Texto.curto(c.dividaAlvo)} acaba em ${Texto.mesAno(c.quitacaoPrevista)}" +
                    (if (c.quitacaoSemJuros) " (previsão sem juros)" else "") + " 💪",
                TiposFala.DIVIDA, 40, listOf(AcaoT("${AcoesFala.ABRIR}plano", "Ver plano")),
            )
        }
        c.gatilho?.let { g ->
            out += FalaT(
                "Percebi um padrão: ${g.replaceFirstChar { it.lowercase() }} pesam mais nas compras por impulso. Quer combinar um valor?",
                TiposFala.GATILHO, 40, listOf(AcaoT("${AcoesFala.ABRIR}limites", "Combinar")),
            )
        }

        return out.withIndex()
            .sortedWith(compareByDescending<IndexedValue<FalaT>> { it.value.prioridade }.thenBy { it.index })
            .map { it.value }
    }

    private fun podeGastar(c: ContextoFalas, manha: Boolean, seed: Int): FalaT {
        val prior = if (manha) 97 else 45
        val hoje = Texto.reais(c.podeGastarHojeCents)
        return when (c.podeGastarEstado) {
            SEM_DADOS -> FalaT(
                "Me conta sua renda e eu calculo quanto dá para gastar por dia 💡",
                TiposFala.PODE_GASTAR, prior, listOf(AcaoT("${AcoesFala.ABRIR}treinador", "Contar")),
            )
            ZERADO -> if (c.podeGastarAmanhaCents > 0) {
                FalaT(
                    if (manha) "Bom dia! Hoje o combinado é só o essencial. Amanhã recomeça com ${Texto.reais(c.podeGastarAmanhaCents)} 🌱"
                    else "Por hoje fechamos. Amanhã recomeça com ${Texto.reais(c.podeGastarAmanhaCents)} 🌱",
                    TiposFala.PODE_GASTAR, prior, if (manha) listOf(VER_PLANO) else emptyList(),
                )
            } else {
                // disponível negativo: nada de número, só o próximo passo
                FalaT(
                    if (manha) "Bom dia! Este mês está apertado, e tudo bem. Vamos olhar o plano juntos? 🌱"
                    else "Por hoje fechamos. Que tal olhar o plano juntos? Um passo de cada vez 🌱",
                    TiposFala.PODE_GASTAR, prior, listOf(VER_PLANO),
                )
            }
            JUSTO -> FalaT(
                if (manha) "Bom dia! Hoje dá para gastar $hoje. Dá para ir com calma ☀️"
                else "Hoje ainda cabem $hoje. Com calma, dá certo",
                TiposFala.PODE_GASTAR, prior, if (manha) listOf(VER_PLANO) else emptyList(),
            )
            else -> FalaT(
                if (manha) (if (Math.floorMod(seed, 2) == 0) "Bom dia! Hoje dá para gastar $hoje com tranquilidade ☀️" else "Bom dia! Seu valor de hoje: $hoje, com tranquilidade ☀️")
                else "Hoje ainda dá $hoje com tranquilidade ✨",
                TiposFala.PODE_GASTAR, prior, if (manha) listOf(VER_PLANO) else emptyList(),
            )
        }
    }

    /**
     * Fala que segue a resposta "Impulso" num gasto acima do limiar: oferece a lista de espera de 24 h para a próxima vez.
     * Prioridade 99: entra logo depois da pergunta respondida.
     */
    fun ofertaEspera(): FalaT = FalaT(
        "Obrigado por contar. Da próxima vez, quer deixar na lista por 24 h antes de comprar?",
        TiposFala.DESEJO, 99,
        listOf(AcaoT(AcoesFala.ESPERA_OK, "Combinado"), AcaoT("${AcoesFala.ABRIR}desejos", "Ver lista")),
    )

    /** Resposta curta depois de um motivo "Necessário" ou "Planejado". */
    fun agradecimento(motivo: String): FalaT = FalaT(
        if (motivo == "PLANEJADO") "Anotado, obrigado por contar ✨" else "Anotado: era necessário. Obrigado por contar ✨",
        TiposFala.PERGUNTA_MOTIVO, 99,
    )
}
