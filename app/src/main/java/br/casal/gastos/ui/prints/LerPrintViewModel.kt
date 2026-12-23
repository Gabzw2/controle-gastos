package br.casal.gastos.ui.prints

import android.content.Context
import android.net.Uri
import android.util.Log
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import br.casal.gastos.core.CategoryGuesser
import br.casal.gastos.core.TransactionType
import br.casal.gastos.core.prints.Candidato
import br.casal.gastos.core.prints.Confianca
import br.casal.gastos.core.prints.DedupPrints
import br.casal.gastos.core.prints.Duplicidade
import br.casal.gastos.core.prints.Existente
import br.casal.gastos.core.prints.LayoutPrints
import br.casal.gastos.core.prints.PrintParser
import br.casal.gastos.core.prints.TipoPrint
import br.casal.gastos.core.prints.Veredito
import br.casal.gastos.data.TransactionEntity
import br.casal.gastos.data.TransactionRepository
import br.casal.gastos.data.TxSource
import br.casal.gastos.data.TxStatus
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.prints.OcrLeitor
import br.casal.gastos.prints.PrintsInbox
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.parseAmountCents
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.time.Instant
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime
import java.time.ZoneId
import kotlin.math.abs

/** Em que passo a tela está. */
sealed interface EtapaLeitura {
    data object Escolhendo : EtapaLeitura
    data class Lendo(val atual: Int, val total: Int) : EtapaLeitura
    data object Revisao : EtapaLeitura
    data object Vazio : EtapaLeitura
    data class Erro(val mensagem: String) : EtapaLeitura
    data object Salvando : EtapaLeitura
}

/** Linha que o leitor pulou (saldo, limite, total...) mas tinha valor: a revisão oferece "Incluir". */
data class ItemPulado(val id: Long, val imagem: Int, val candidato: Candidato)

/** Um print lido (índice = posição na seleção). */
data class ImagemLida(val uri: Uri, val tipo: TipoPrint, val ignoradas: Int, val falhou: Boolean)

/** Cartão da revisão: o candidato do parser com os campos que o usuário pode mexer. */
class ItemRevisao(
    val id: Long,
    /** Índice em [LerPrintViewModel.imagens]; -1 = lançado na mão. */
    val imagem: Int,
    val original: Candidato,
    val tipoPrint: TipoPrint,
    val veredito: Veredito,
    /** O lançamento parecido que já está no aparelho (para mostrar no selo). */
    val existente: Existente?,
    pessoaPadrao: String,
    hoje: LocalDate,
) {
    /** "Confira": confiança baixa ou print sem data (a data proposta é hoje). */
    val confira: Boolean = original.confianca == Confianca.BAIXA || original.data == null
    /** Parcela de compra (de qualquer print): o total pode já ter sido lançado na compra. Vem desmarcada, com aviso. */
    val parcelada: Boolean = original.parcelaAtual != null
    /** Print não reconhecido, data futura, agendado/recusado: vem desmarcado, com o porquê. Na mão não conta. */
    val duvida: String? = if (imagem < 0) null else PrintParser.motivoParaDesmarcar(original, tipoPrint, hoje)

    var marcado by mutableStateOf(
        when {
            veredito.duplicidade != Duplicidade.NOVO -> false
            parcelada -> false
            duvida != null -> false
            else -> true
        },
    )
    var expandido by mutableStateOf(confira)
    var valorTexto by mutableStateOf(if (original.valorCents > 0) centsToInput(original.valorCents) else "")
    var tipo by mutableStateOf(original.tipo)
        private set
    var descricao by mutableStateOf(original.descricao)
        private set
    var data by mutableStateOf(original.data ?: hoje)
    var categoria by mutableStateOf(original.categoria)
        private set
    private var categoriaTocada = false
    var pessoa by mutableStateOf(pessoaPadrao)
    var erro by mutableStateOf<String?>(null)

    val hora: LocalTime? get() = original.hora

    fun mudarTipo(t: TransactionType) {
        tipo = t
        sugerirCategoria()
    }

    fun mudarDescricao(d: String) {
        descricao = d
        sugerirCategoria()
    }

    fun mudarCategoria(c: String) {
        categoria = c
        categoriaTocada = true
    }

    private fun sugerirCategoria() {
        if (!categoriaTocada && descricao.isNotBlank()) categoria = CategoryGuesser.guess(descricao, tipo)
    }

    /** Texto da observação gravada no lançamento. */
    val nota: String?
        get() = when {
            original.parcelaAtual != null && original.parcelaTotal != null -> "Parcela ${original.parcelaAtual}/${original.parcelaTotal}"
            original.parcelaTotal != null -> "Parcelado em ${original.parcelaTotal}x"
            else -> null
        }
}

class LerPrintViewModel(
    context: Context,
    private val repository: TransactionRepository,
    private val prefs: UserPrefs,
) : ViewModel() {
    private val app = context.applicationContext
    private val zona: ZoneId = ZoneId.systemDefault()
    private val ocr = OcrLeitor(app)

    var etapa by mutableStateOf<EtapaLeitura>(EtapaLeitura.Escolhendo)
        private set
    val imagens = mutableStateListOf<ImagemLida>()
    val itens = mutableStateListOf<ItemRevisao>()
    val puladas = mutableStateListOf<ItemPulado>()
    /** Lançamentos do aparelho vistos na última leitura (para o dedup de uma linha pulada incluída depois). */
    private var existentesLidos: List<Existente> = emptyList()
    var erroSalvar by mutableStateOf<String?>(null)
        private set

    private var trabalho: Job? = null
    private var iniciado = false
    private var proximoId = 1L

    /** Cópias em cache que esta tela leu e apaga ao sair. */
    private val copias = mutableSetOf<Uri>()

    val pessoaPadrao: String get() = prefs.personName

    /** Chamar ao abrir. Consome a caixa de entrada; devolve true se ela estava vazia (a tela abre o seletor). */
    fun iniciar(): Boolean {
        if (iniciado) return false
        iniciado = true
        // cópias esquecidas de leituras anteriores (mais de um dia): fora da main thread
        viewModelScope.launch(Dispatchers.IO) {
            try {
                PrintsInbox.limparAntigas(app)
            } catch (e: Exception) {
                Log.w(TAG, "limpeza falhou: ${e.javaClass.simpleName}")
            }
        }
        val recebidas = PrintsInbox.consumir()
        if (recebidas.isEmpty()) return true
        ler(recebidas)
        return false
    }

    val ocupado: Boolean get() = etapa is EtapaLeitura.Lendo || etapa is EtapaLeitura.Salvando

    fun ler(uris: List<Uri>) {
        if (uris.isEmpty() || ocupado) return
        iniciado = true
        val lista = uris.distinct().take(PrintsInbox.MAX_IMAGENS)
        lista.filterTo(copias) { PrintsInbox.ehCopia(app, it) }
        erroSalvar = null
        trabalho = viewModelScope.launch {
            etapa = EtapaLeitura.Lendo(0, lista.size)
            val hoje = LocalDate.now(zona)
            val nomes = listOf(prefs.personName).filter { it.isNotBlank() && !it.trim().equals("Eu", ignoreCase = true) }
            val lidas = mutableListOf<ImagemLida>()
            val porImagem = mutableListOf<List<Candidato>>()
            val puladasLidas = mutableListOf<ItemPulado>()
            for ((i, uri) in lista.withIndex()) {
                etapa = EtapaLeitura.Lendo(i + 1, lista.size)
                val r = try {
                    val linhas = ocr.ler(uri)
                    withContext(Dispatchers.Default) {
                        PrintParser.parse(LayoutPrints.linhasVisuais(linhas), hoje, nomes)
                    }
                } catch (e: CancellationException) {
                    throw e
                } catch (e: Exception) {
                    // só o tipo do erro: o conteúdo do print nunca vai para o log
                    Log.w(TAG, "print não lido: ${e.javaClass.simpleName}")
                    null
                }
                lidas += ImagemLida(uri, r?.tipoPrint ?: TipoPrint.DESCONHECIDO, r?.ignoradas ?: 0, falhou = r == null)
                porImagem += r?.candidatos.orEmpty()
                r?.puladas.orEmpty().forEach { puladasLidas += ItemPulado(proximoId++, i, it) }
            }
            val unidos = withContext(Dispatchers.Default) { DedupPrints.unirLoteIndexado(porImagem) }
            val existentes = existentesPara(unidos.map { it.second } + puladasLidas.map { it.candidato }, hoje)
            existentesLidos = existentes
            val porId = existentes.associateBy { it.id }
            // compara cada item com até 400 dias de lançamentos: fora da thread da tela
            val vereditos = withContext(Dispatchers.Default) { DedupPrints.compararLote(unidos.map { it.second }, existentes, hoje) }
            val novos = unidos.mapIndexed { k, (img, c) ->
                val v = vereditos[k]
                ItemRevisao(proximoId++, img, c, lidas[img].tipo, v, v.existenteId?.let { porId[it] }, prefs.personName, hoje)
            }
            imagens.clear()
            imagens.addAll(lidas)
            itens.clear()
            itens.addAll(novos)
            puladas.clear()
            puladas.addAll(puladasLidas)
            etapa = when {
                novos.isNotEmpty() || puladasLidas.isNotEmpty() -> EtapaLeitura.Revisao
                lidas.all { it.falhou } -> EtapaLeitura.Erro(
                    if (lidas.size == 1) "Não consegui ler este print. Tenta outro?" else "Não consegui ler esses prints. Tenta outros?",
                )
                else -> EtapaLeitura.Vazio
            }
        }
    }

    /** Lançamentos do aparelho perto das datas lidas (e, para parcelas, até 400 dias antes). Falhou? Segue sem dedup. */
    private suspend fun existentesPara(cands: List<Candidato>, hoje: LocalDate): List<Existente> {
        if (cands.isEmpty()) return emptyList()
        val datas = cands.map { it.data ?: hoje }
        var de = datas.min().minusDays(3)
        val ate = datas.max().plusDays(4) // intervalo semiaberto: o dia "maior + 3" entra inteiro
        cands.filter { (it.parcelaTotal ?: 0) >= 2 }.minOfOrNull { it.data ?: hoje }?.let { d ->
            de = minOf(de, d.minusDays(400))
        }
        return try {
            repository.getAtivosEntre(millis(de), millis(ate)).map { t ->
                Existente(
                    id = t.id,
                    valorCents = t.amountCents,
                    tipo = t.type,
                    // com nome lembrado a descrição é a escolhida pela pessoa; o print traz o nome do banco
                    descricao = t.nomeOriginal ?: t.description,
                    quando = LocalDateTime.ofInstant(Instant.ofEpochMilli(t.occurredAtMillis), zona),
                    pendente = t.status == TxStatus.PENDING_REVIEW,
                    horaConfiavel = t.source == TxSource.NOTIFICATION ||
                        abs(t.createdAtMillis - t.occurredAtMillis) < SEIS_HORAS,
                )
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "sem dedup: ${e.javaClass.simpleName}")
            emptyList()
        }
    }

    private fun millis(d: LocalDate) = d.atStartOfDay(zona).toInstant().toEpochMilli()

    fun cancelar() {
        trabalho?.cancel()
        trabalho = null
        if (etapa is EtapaLeitura.Lendo) etapa = EtapaLeitura.Escolhendo
    }

    /** Volta ao começo (para escolher outros prints). */
    fun recomecar() {
        if (ocupado) return
        itens.clear()
        puladas.clear()
        imagens.clear()
        erroSalvar = null
        etapa = EtapaLeitura.Escolhendo
    }

    /** Cartão em branco, para lançar na mão o que o print não mostrou bem. */
    fun lancarNaMao() {
        val hoje = LocalDate.now(zona)
        val vazio = Candidato(
            valorCents = 0, tipo = TransactionType.EXPENSE, descricao = "", data = hoje, hora = null,
            parcelaAtual = null, parcelaTotal = null, categoria = "Outros", banco = null,
            confianca = Confianca.BAIXA, avisos = emptyList(),
        )
        val item = ItemRevisao(proximoId++, -1, vazio, TipoPrint.DESCONHECIDO, Veredito(Duplicidade.NOVO, null), null, prefs.personName, hoje)
        item.expandido = true
        itens.add(item)
        etapa = EtapaLeitura.Revisao
    }

    /** "Incluir" uma linha pulada: vira um cartão marcado (desmarcado se já existir no aparelho). */
    fun incluir(p: ItemPulado) {
        if (!puladas.remove(p)) return
        val hoje = LocalDate.now(zona)
        // o que já casou com outro cartão não casa de novo
        val usados = itens.mapNotNull { it.veredito.existenteId }.toSet()
        val v = DedupPrints.comparar(p.candidato, existentesLidos.filterNot { it.id in usados }, hoje)
        val item = ItemRevisao(
            proximoId++, p.imagem, p.candidato, imagens.getOrNull(p.imagem)?.tipo ?: TipoPrint.DESCONHECIDO, v,
            v.existenteId?.let { id -> existentesLidos.firstOrNull { it.id == id } }, prefs.personName, hoje,
        )
        if (v.duplicidade == Duplicidade.NOVO) item.marcado = true
        item.expandido = true
        itens.add(item)
        etapa = EtapaLeitura.Revisao
    }

    fun descartar(item: ItemRevisao) {
        itens.remove(item)
        if (itens.isEmpty() && puladas.isEmpty() && etapa == EtapaLeitura.Revisao) etapa = EtapaLeitura.Vazio
    }

    val marcados: Int get() = itens.count { it.marcado }

    /** [onConcluido] recebe quantos entraram e quantos já existiam (dedupKey repetida). */
    fun salvar(onConcluido: (salvos: Int, jaExistiam: Int) -> Unit) {
        if (ocupado) return
        val escolhidos = itens.filter { it.marcado }
        if (escolhidos.isEmpty()) return
        var algumErro = false
        val valores = escolhidos.map { item ->
            val cents = parseAmountCents(item.valorTexto)
            item.erro = when {
                cents == null || cents <= 0 -> "Informe um valor válido, como 45,90"
                item.descricao.isBlank() -> "Informe uma descrição"
                else -> null
            }
            if (item.erro != null) {
                algumErro = true
                item.expandido = true
            }
            cents ?: 0L
        }
        if (algumErro) {
            erroSalvar = "Confira os cartões destacados"
            return
        }
        erroSalvar = null
        val editados = escolhidos.zip(valores).map { (item, cents) ->
            item.original.copy(
                valorCents = cents,
                tipo = item.tipo,
                descricao = item.descricao.trim(),
                data = item.data,
                categoria = item.categoria,
            ) to item.data
        }
        // marcado à mão sobre um "Já lançado"/"Parecido": ordinal novo na dedupKey (senão o banco descartaria)
        // o gêmeo de um "Já lançado" (2º café) também: o ordinal 0 pode ser o do que já está gravado
        val jaCasados = itens.filter { it.veredito.duplicidade != Duplicidade.NOVO }
            .map { DedupPrints.base(it.original, it.data) }.toSet()
        val forcar = escolhidos.mapIndexed { i, item ->
            val (c, d) = editados[i]
            item.veredito.duplicidade != Duplicidade.NOVO || DedupPrints.base(c, d) in jaCasados
        }
        etapa = EtapaLeitura.Salvando
        viewModelScope.launch {
            val chaves = try {
                val ocupadas = editados.filterIndexed { i, _ -> forcar[i] }
                    .map { (c, d) -> DedupPrints.base(c, d) + "|" }.distinct()
                    .flatMap { repository.dedupKeysComPrefixo(it) }.toSet()
                DedupPrints.chaves(editados, forcar, ocupadas)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                Log.w(TAG, "sem ordinais novos: ${e.javaClass.simpleName}")
                DedupPrints.chaves(editados)
            }
            gravar(escolhidos, editados, chaves, onConcluido)
        }
    }

    private suspend fun gravar(
        escolhidos: List<ItemRevisao>,
        editados: List<Pair<Candidato, LocalDate>>,
        chaves: List<String>,
        onConcluido: (salvos: Int, jaExistiam: Int) -> Unit,
    ) {
        val entidades = escolhidos.indices.map { i ->
            val item = escolhidos[i]
            val (c, data) = editados[i]
            TransactionEntity(
                amountCents = c.valorCents,
                type = c.tipo,
                description = c.descricao,
                category = c.categoria,
                person = item.pessoa.trim().ifBlank { prefs.personName },
                bankName = c.banco,
                source = TxSource.PRINT,
                status = TxStatus.CONFIRMED,
                occurredAtMillis = data.atTime(item.hora ?: LocalTime.NOON).atZone(zona).toInstant().toEpochMilli(),
                dedupKey = chaves[i],
                note = item.nota,
            )
        }
        val r = try {
            repository.addFromPrint(entidades)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            Log.w(TAG, "falha ao salvar: ${e.javaClass.simpleName}")
            erroSalvar = "Não foi possível salvar. Tente de novo."
            etapa = EtapaLeitura.Revisao
            return
        }
        apagarCopias()
        // etapa continua Salvando: a tela está fechando e um segundo toque não pode duplicar
        onConcluido(r.entraram, r.jaExistiam)
    }

    private fun apagarCopias() {
        val alvo = copias.toList()
        copias.clear()
        if (alvo.isNotEmpty()) PrintsInbox.apagar(app, alvo)
    }

    override fun onCleared() {
        trabalho?.cancel()
        ocr.close()
        apagarCopias()
        super.onCleared()
    }

    private companion object {
        const val TAG = "LerPrint"
        const val SEIS_HORAS = 6L * 60 * 60 * 1000
    }
}
