package br.casal.gastos.ui.treinador

import br.casal.gastos.core.treinador.*
import br.casal.gastos.core.treinador.falas.ContextoFalas
import br.casal.gastos.core.treinador.falas.FalaT
import br.casal.gastos.core.treinador.falas.FalasTreinador
import br.casal.gastos.mascot.Fala
import br.casal.gastos.mascot.FalaAcao
import br.casal.gastos.mascot.FalaTipo
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.LocalDateTime

/** Converte o Painel (núcleo) nas falas do palco. Só cola: os textos vêm de [FalasTreinador]. */
object FalasDoPainel {

    fun contexto(
        p: Painel,
        s: SessaoTreinador,
        agora: LocalDateTime,
        primeiraVezHoje: Boolean,
        checkins: Map<LocalDate, TipoDia>,
        poupadoCents: Long,
    ): ContextoFalas {
        val ontem = p.hoje.minusDays(1)
        val avisos = (s.avisos + p.avisosEnvelope).distinctBy { it.chave }
            // quem cruzou 80 e 100 recebe só o de 100
            .groupBy { it.categoria }.map { (_, v) -> v.maxBy { it.nivel.ordinal } }
        val envelopes = avisos.mapNotNull { a ->
            val st = p.envelopes.firstOrNull { it.categoria == a.categoria } ?: return@mapNotNull null
            Triple(a.categoria, st.pct, st.restanteCents)
        }
        val dividaAlvo = p.dividas.firstOrNull { it.alvoDoPlano }
        return ContextoFalas(
            hora = agora.hour,
            diaSemana = agora.dayOfWeek,
            primeiraVezHoje = primeiraVezHoje,
            faixaSaude = p.saude.faixa.name,
            podeGastarHojeCents = p.podeGastar.hojeCents,
            podeGastarAmanhaCents = p.podeGastar.amanhaCents,
            podeGastarEstado = p.podeGastar.estado.name,
            checkinFeito = p.sequencia.feitoHoje,
            sequencia = p.sequencia.atual,
            congelouOntem = checkins[ontem] == TipoDia.CONGELADO || ontem in p.sequencia.congelarAgora,
            pergunta = p.perguntas.firstOrNull()?.let { Triple(it.txId, it.centavos, it.descricao) },
            envelopesAviso = envelopes,
            contasProximas = p.contasProximas.map { Triple(it.nome, it.valorCents, it.diasAte) },
            desejosProntos = p.desejosProntos.map { Triple(it.id, it.nome, it.valorCents) },
            conquistasNovas = p.conquistasNovas.map { tituloConquista(it) },
            dividaAlvo = dividaAlvo?.nome,
            quitacaoPrevista = dividaAlvo?.quitacao,
            quitacaoSemJuros = dividaAlvo?.semJuros == true,
            quitouAgora = s.quitouAgora,
            metaMarco = s.metaMarco,
            gatilho = if (p.gatilhos.amostraSuficiente) p.gatilhos.principal?.let { gatilhoTexto(it) } else null,
            diasSemGasto = p.diasSemGasto.noMes,
            semGastoOntem = p.diasSemGasto.ontem,
            saldoPrevistoCents = p.previsao?.saldoPrevistoCents,
            poupadoEmDesejosCents = poupadoCents,
            contasIds = p.contasProximas.map { it.id },
            atividadeOntem = p.atividadeOntem || checkins[ontem] == TipoDia.FEITO,
        )
    }

    /** Falas do treinador já no formato do palco; [s] acrescenta a resposta ao motivo ou a oferta de esperar 24 h. */
    fun falas(c: ContextoFalas, s: SessaoTreinador, seed: Int): List<Fala> {
        val base = FalasTreinador.gerar(c, seed).toMutableList()
        if (s.ofertaEspera) base.add(0, FalasTreinador.ofertaEspera())
        else s.respostaMotivo?.let { if (it != Motivo.IMPULSO) base.add(0, FalasTreinador.agradecimento(it.name)) }
        return base.map { it.paraFala() }
    }

    fun FalaT.paraFala(): Fala = Fala(
        texto = texto,
        tipo = FalaTipo.deNome(tipo),
        txId = null,
        prioridade = prioridade,
        acoes = acoes.map { FalaAcao(it.id, it.rotulo) },
        alvo = alvo,
    )

    fun tituloConquista(codigo: String): String =
        Conquista.entries.firstOrNull { it.name == codigo }?.titulo ?: codigo

    /** "Sextas à noite, em Alimentação". */
    fun gatilhoTexto(g: GatilhoPrincipal): String {
        val partes = listOfNotNull(g.dia?.let { diaPlural(it) }, g.faixa?.let { faixaTexto(it.name) })
        val inicio = if (partes.isEmpty()) "Os gastos" else partes.joinToString(" ")
        return if (g.categoria != null) "$inicio, em ${g.categoria}" else inicio
    }

    fun diaPlural(d: DayOfWeek): String = when (d) {
        DayOfWeek.MONDAY -> "Segundas"
        DayOfWeek.TUESDAY -> "Terças"
        DayOfWeek.WEDNESDAY -> "Quartas"
        DayOfWeek.THURSDAY -> "Quintas"
        DayOfWeek.FRIDAY -> "Sextas"
        DayOfWeek.SATURDAY -> "Sábados"
        DayOfWeek.SUNDAY -> "Domingos"
    }

    fun faixaTexto(nome: String): String = when (nome) {
        "MADRUGADA" -> "de madrugada"
        "MANHA" -> "de manhã"
        "TARDE" -> "à tarde"
        "NOITE" -> "à noite"
        else -> ""
    }
}
