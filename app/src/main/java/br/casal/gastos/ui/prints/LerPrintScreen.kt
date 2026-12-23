package br.casal.gastos.ui.prints

import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.outlined.Edit
import androidx.compose.material.icons.outlined.Receipt
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.prints.PrintsInbox
import br.casal.gastos.ui.containerViewModel
import java.time.Instant
import java.time.ZoneOffset

/**
 * Tela "Ler print". Consome a [PrintsInbox] ao abrir; se ela estiver vazia, abre o seletor de fotos.
 * Lê no aparelho, mostra os lançamentos achados para revisar e grava os marcados.
 * [onConcluido] recebe quantos lançamentos entraram de fato e quantos já existiam (dedupKey repetida).
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LerPrintScreen(onBack: () -> Unit, onConcluido: (salvos: Int, jaExistiam: Int) -> Unit) {
    val appContext = LocalContext.current.applicationContext
    val vm = containerViewModel(key = "ler-print") { LerPrintViewModel(appContext, it.repository, it.prefs) }

    val seletor = rememberLauncherForActivityResult(
        ActivityResultContracts.PickMultipleVisualMedia(PrintsInbox.MAX_IMAGENS),
    ) { uris -> if (uris.isNotEmpty()) vm.ler(uris) }
    // aparelho sem seletor de fotos nem documento (raro): cai no "abrir arquivo" genérico
    val seletorAlternativo = rememberLauncherForActivityResult(ActivityResultContracts.GetMultipleContents()) { uris ->
        if (uris.isNotEmpty()) vm.ler(uris.take(PrintsInbox.MAX_IMAGENS))
    }
    var semSeletor by remember { mutableStateOf(false) }
    val abrirSeletor: () -> Unit = {
        try {
            seletor.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
        } catch (e: Exception) {
            try {
                seletorAlternativo.launch("image/*")
            } catch (e2: Exception) {
                semSeletor = true
            }
        }
    }

    // abre o seletor uma vez só (não reabre ao girar a tela)
    var seletorAberto by rememberSaveable { mutableStateOf(false) }
    LaunchedEffect(Unit) {
        if (vm.iniciar() && !seletorAberto) {
            seletorAberto = true
            abrirSeletor()
        }
    }
    // prints compartilhados com a tela já aberta
    val chegando by PrintsInbox.pendentes.collectAsStateWithLifecycle()
    val etapa = vm.etapa
    LaunchedEffect(chegando, etapa) {
        val livre = etapa is EtapaLeitura.Escolhendo || etapa is EtapaLeitura.Vazio || etapa is EtapaLeitura.Erro
        if (chegando.isNotEmpty() && livre) vm.ler(PrintsInbox.consumir())
    }

    BackHandler(enabled = etapa is EtapaLeitura.Lendo) { vm.cancelar() }

    var ampliada by rememberSaveable { mutableStateOf<Int?>(null) }
    var dataDe by remember { mutableStateOf<ItemRevisao?>(null) }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Ler print") },
                navigationIcon = {
                    IconButton(onClick = { if (etapa is EtapaLeitura.Lendo) vm.cancelar(); onBack() }) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Voltar")
                    }
                },
            )
        },
        bottomBar = {
            if (etapa is EtapaLeitura.Revisao || etapa is EtapaLeitura.Salvando) {
                RodapeSalvar(vm, onConcluido)
            }
        },
    ) { padding ->
        Box(Modifier.padding(padding).fillMaxSize()) {
            when (etapa) {
                EtapaLeitura.Escolhendo -> Explicacao(
                    titulo = "Leia um print e eu lanço para você",
                    texto = "Escolha até ${PrintsInbox.MAX_IMAGENS} prints de extrato, fatura, comprovante de Pix ou pedido. " +
                        "Eu leio aqui no celular: a imagem não sai daqui. Depois é só conferir e salvar.",
                    principal = "Escolher prints" to abrirSeletor,
                    extra = if (semSeletor) "Não achei um jeito de abrir as fotos neste aparelho. Use \"Compartilhar\" na galeria e escolha \"Ler print\"." else null,
                )
                is EtapaLeitura.Lendo -> Lendo(etapa, onCancelar = { vm.cancelar() })
                EtapaLeitura.Vazio -> Explicacao(
                    titulo = "Não achei lançamentos neste print",
                    texto = "Funciona melhor com o print da lista do extrato, da fatura, de um comprovante ou de um pedido, " +
                        "com o valor aparecendo. Saldo, limite e totais eu pulo de propósito.",
                    principal = "Lançar na mão" to { vm.lancarNaMao() },
                    secundario = "Escolher outros prints" to { vm.recomecar(); abrirSeletor() },
                )
                is EtapaLeitura.Erro -> Explicacao(
                    titulo = "Não deu para ler",
                    texto = etapa.mensagem,
                    principal = "Escolher outros prints" to { vm.recomecar(); abrirSeletor() },
                    secundario = "Lançar na mão" to { vm.lancarNaMao() },
                )
                EtapaLeitura.Revisao, EtapaLeitura.Salvando -> ListaRevisao(
                    vm = vm,
                    novosChegando = chegando.size,
                    onLerNovos = { vm.recomecar(); vm.ler(PrintsInbox.consumir()) },
                    onAmpliar = { ampliada = it },
                    onEscolherData = { dataDe = it },
                )
            }
        }
    }

    val idxAmpliada = ampliada
    val imgAmpliada = idxAmpliada?.let { vm.imagens.getOrNull(it) }
    if (idxAmpliada != null && imgAmpliada != null) {
        PrintAmpliado(imgAmpliada.uri, idxAmpliada + 1, onFechar = { ampliada = null })
    }

    dataDe?.let { item ->
        val estado = rememberDatePickerState(
            initialSelectedDateMillis = item.data.atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli(),
        )
        DatePickerDialog(
            onDismissRequest = { dataDe = null },
            confirmButton = {
                TextButton(onClick = {
                    estado.selectedDateMillis?.let { ms -> item.data = Instant.ofEpochMilli(ms).atZone(ZoneOffset.UTC).toLocalDate() }
                    dataDe = null
                }) { Text("OK") }
            },
            dismissButton = { TextButton(onClick = { dataDe = null }) { Text("Cancelar") } },
        ) {
            DatePicker(state = estado)
        }
    }
}

@Composable
private fun Explicacao(
    titulo: String,
    texto: String,
    principal: Pair<String, () -> Unit>,
    secundario: Pair<String, () -> Unit>? = null,
    extra: String? = null,
) {
    Column(
        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp, Alignment.CenterVertically),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(
            Icons.Outlined.Receipt,
            contentDescription = null,
            tint = MaterialTheme.colorScheme.primary,
            modifier = Modifier.size(56.dp),
        )
        Text(titulo, style = MaterialTheme.typography.titleLarge, textAlign = TextAlign.Center)
        Text(texto, style = MaterialTheme.typography.bodyMedium, textAlign = TextAlign.Center)
        extra?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error, textAlign = TextAlign.Center) }
        Button(onClick = principal.second, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
            Text(principal.first)
        }
        secundario?.let { (rotulo, acao) ->
            OutlinedButton(onClick = acao, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) { Text(rotulo) }
        }
    }
}

@Composable
private fun Lendo(etapa: EtapaLeitura.Lendo, onCancelar: () -> Unit) {
    Column(
        modifier = Modifier.fillMaxSize().padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp, Alignment.CenterVertically),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        val texto = if (etapa.total <= 1) "Lendo o print..." else "Lendo print ${etapa.atual} de ${etapa.total}..."
        Text(
            texto,
            style = MaterialTheme.typography.titleMedium,
            modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
        )
        if (etapa.total > 1) {
            LinearProgressIndicator(
                progress = { (etapa.atual - 1).coerceAtLeast(0).toFloat() / etapa.total },
                modifier = Modifier.fillMaxWidth(),
            )
        } else {
            LinearProgressIndicator(modifier = Modifier.fillMaxWidth())
        }
        Text(
            "Tudo acontece aqui no celular.",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        OutlinedButton(onClick = onCancelar, modifier = Modifier.heightIn(min = 48.dp)) { Text("Cancelar") }
    }
}

@Composable
private fun ListaRevisao(
    vm: LerPrintViewModel,
    novosChegando: Int,
    onLerNovos: () -> Unit,
    onAmpliar: (Int) -> Unit,
    onEscolherData: (ItemRevisao) -> Unit,
) {
    val grupos = vm.itens.groupBy { it.imagem }
    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 12.dp, vertical = 8.dp),
    ) {
        if (novosChegando > 0 && vm.etapa is EtapaLeitura.Revisao) {
            item(key = "novos") {
                Card(
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.secondaryContainer),
                    modifier = Modifier.fillMaxWidth().padding(bottom = 8.dp),
                ) {
                    Column(Modifier.padding(12.dp)) {
                        Text(
                            if (novosChegando == 1) "Chegou mais um print." else "Chegaram mais $novosChegando prints.",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        TextButton(onClick = onLerNovos) { Text("Ler agora (troca esta revisão)") }
                    }
                }
            }
        }
        item(key = "dica") {
            Text(
                "Marque o que quer salvar. \"Já lançado\" e \"Parecido com...\" vêm desmarcados para não contar duas vezes.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(horizontal = 4.dp, vertical = 4.dp),
            )
        }
        vm.imagens.forEachIndexed { i, img ->
            val doPrint = grupos[i].orEmpty()
            item(key = "img-$i") {
                CabecalhoPrint(numero = i + 1, imagem = img, quantos = doPrint.size, onAmpliar = { onAmpliar(i) })
            }
            items(doPrint, key = { it.id }) { item ->
                CartaoCandidato(item, onEscolherData = { onEscolherData(item) }, onDescartar = { vm.descartar(item) })
            }
            val puladas = vm.puladas.filter { it.imagem == i }
            if (puladas.isNotEmpty()) {
                item(key = "puladas-$i") {
                    Text(
                        "Linhas que pulei (saldo, limite, totais, agendados ou recusados). Se alguma for um lançamento, inclua:",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(horizontal = 4.dp, vertical = 4.dp),
                    )
                }
                items(puladas, key = { "p-" + it.id }) { p ->
                    LinhaPulada(p, onIncluir = { vm.incluir(p) })
                }
            }
        }
        val naMao = grupos[-1].orEmpty()
        if (naMao.isNotEmpty()) {
            item(key = "mao") {
                Text(
                    "Lançado na mão",
                    style = MaterialTheme.typography.titleSmall,
                    modifier = Modifier.padding(top = 12.dp, bottom = 4.dp),
                )
            }
            items(naMao, key = { it.id }) { item ->
                CartaoCandidato(item, onEscolherData = { onEscolherData(item) }, onDescartar = { vm.descartar(item) })
            }
        }
        item(key = "mais") {
            TextButton(
                onClick = { vm.lancarNaMao() },
                modifier = Modifier.padding(vertical = 8.dp).heightIn(min = 48.dp),
            ) {
                Icon(Icons.Outlined.Edit, contentDescription = null)
                Text("  Faltou algum? Lançar na mão")
            }
        }
    }
}

@Composable
private fun RodapeSalvar(vm: LerPrintViewModel, onConcluido: (Int, Int) -> Unit) {
    Surface(tonalElevation = 3.dp, shadowElevation = 6.dp) {
        Column(Modifier.fillMaxWidth().navigationBarsPadding().padding(horizontal = 16.dp, vertical = 8.dp)) {
            HorizontalDivider(Modifier.padding(bottom = 4.dp))
            vm.erroSalvar?.let {
                Text(
                    it,
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier.padding(bottom = 4.dp).semantics { liveRegion = LiveRegionMode.Polite },
                )
            }
            val n = vm.marcados
            val salvando = vm.etapa is EtapaLeitura.Salvando
            Button(
                onClick = { vm.salvar(onConcluido) },
                enabled = n > 0 && !salvando,
                modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
            ) {
                Text(
                    when {
                        salvando -> "Salvando..."
                        n == 0 -> "Marque o que quer salvar"
                        n == 1 -> "Salvar 1 lançamento"
                        else -> "Salvar $n lançamentos"
                    },
                )
            }
        }
    }
}

@Composable
private fun LinhaPulada(p: ItemPulado, onIncluir: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().padding(horizontal = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            p.candidato.descricao + " · " + br.casal.gastos.core.MoneyParser.formatBRL(p.candidato.valorCents),
            Modifier.weight(1f),
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            maxLines = 1,
            overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis,
        )
        TextButton(onClick = onIncluir, modifier = Modifier.heightIn(min = 48.dp)) { Text("Incluir") }
    }
}
