package br.casal.gastos.update

import android.app.Application
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.withResumed
import java.io.File
import java.util.Locale
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch

/**
 * Oferta e download da versão nova. Fica num ViewModel para girar a tela não fechar o aviso (que só voltaria 6 h depois)
 * nem cancelar o download no meio.
 */
class AtualizacaoViewModel(private val app: Application) : AndroidViewModel(app) {
    var nova by mutableStateOf<NovaVersao?>(null)
        private set

    /** null = ainda não começou; -1 = tamanho desconhecido. */
    var progresso by mutableStateOf<Float?>(null)
        private set
    var erro by mutableStateOf<String?>(null)
        private set
    var baixando by mutableStateOf(false)
        private set

    /** APK pronto, esperando a tela estar aberta para chamar o instalador. */
    var pronto by mutableStateOf<File?>(null)
        private set
    private var download: Job? = null
    private var verificou = false

    fun verificarAoAbrir() {
        if (verificou) return
        verificou = true
        viewModelScope.launch {
            try {
                Atualizador.apagarApksInstalados(app)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                // limpeza é só para liberar espaço: se falhar, tenta na próxima abertura
            }
            try {
                Atualizador.verificarSeHora(app)?.let { nova = it }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                // sem verificação desta vez: tenta na próxima abertura
            }
        }
    }

    fun oferecer(versao: NovaVersao) { nova = versao }

    fun baixar() {
        val versao = nova ?: return
        if (baixando) return
        erro = null
        progresso = 0f
        baixando = true
        download = viewModelScope.launch {
            try {
                pronto = Atualizador.baixar(app, versao) { p -> progresso = p }
                progresso = 1f
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                falhou("Não deu para baixar. Confira a internet e tente de novo.")
            } finally {
                baixando = false
            }
        }
    }

    fun cancelar() {
        download?.cancel()
        progresso = null
    }

    fun falhou(mensagem: String) {
        erro = mensagem
        progresso = null
        pronto = null
    }

    fun fechar(adiou: Boolean = false) {
        if (adiou) nova?.let { Atualizador.adiar(app, it) }
        nova = null
        progresso = null
        erro = null
        pronto = null
    }
}

/** Ao abrir o app: verifica (no máximo a cada 6 h) e oferece a versão nova. Fica junto do AppNav na MainActivity. */
@Composable
fun AtualizacaoAutomatica(vm: AtualizacaoViewModel = viewModel()) {
    LaunchedEffect(vm) { vm.verificarAoAbrir() }
    if (vm.nova != null) DialogoAtualizacao(vm, onDepois = { vm.fechar(adiou = true) })
}

/** Conteúdo do cartão "Atualizações" dos Ajustes: versão instalada e botão para procurar agora. */
@Composable
fun SecaoAtualizacao(vm: AtualizacaoViewModel = viewModel()) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val versaoAtual = remember { "${Atualizador.nomeVersaoInstalada(context)} (nº ${Atualizador.versaoInstalada(context)})" }
    var procurando by remember { mutableStateOf(false) }
    var aviso by remember { mutableStateOf<String?>(null) }

    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Versão instalada: $versaoAtual")
        Text(
            "O app procura versões novas sozinho ao abrir e instala por cima, sem apagar seus dados.",
            style = MaterialTheme.typography.bodySmall,
        )
        OutlinedButton(
            enabled = !procurando,
            onClick = {
                procurando = true
                aviso = null
                escopo.launch {
                    when (val r = Atualizador.verificar(context.applicationContext)) {
                        is Verificacao.Disponivel -> vm.oferecer(r.versao)
                        Verificacao.EmDia -> aviso = "Você já está na versão mais nova."
                        Verificacao.SemConexao -> aviso = "Sem conexão. Tente de novo mais tarde."
                        Verificacao.Limitado -> aviso = "O GitHub limitou as consultas por agora. Tente de novo daqui a uma hora."
                        Verificacao.Indisponivel -> aviso = "Ainda não há versão publicada para baixar."
                    }
                    procurando = false
                }
            },
        ) { Text(if (procurando) "Procurando..." else "Procurar atualização") }
        aviso?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
    }

    if (vm.nova != null) DialogoAtualizacao(vm, onDepois = { vm.fechar() })
}

/**
 * Pergunta, baixa (com progresso) e abre o instalador do Android.
 * [onDepois]: a pessoa escolheu não atualizar agora.
 */
@Composable
fun DialogoAtualizacao(vm: AtualizacaoViewModel, onDepois: () -> Unit) {
    val versao = vm.nova ?: return
    val context = LocalContext.current
    val baixando = vm.baixando
    var podeInstalar by remember { mutableStateOf(Atualizador.podeInstalar(context)) }
    // volta da tela "instalar apps desconhecidos" do Android
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { podeInstalar = Atualizador.podeInstalar(context) }

    // o Android não deixa abrir o instalador com o app em segundo plano: se terminou de baixar lá, espera a volta
    val pronto = vm.pronto
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    LaunchedEffect(pronto, lifecycle) {
        if (pronto == null) return@LaunchedEffect
        lifecycle.withResumed {
            try {
                Atualizador.instalar(context, pronto)
                vm.fechar()
            } catch (e: Exception) {
                vm.falhou("Baixei, mas não consegui abrir o instalador. Tente de novo.")
            }
        }
    }

    AlertDialog(
        onDismissRequest = { if (!baixando) onDepois() },
        title = { Text("Nova versão do app") },
        text = {
            Column(
                Modifier.heightIn(max = 360.dp).verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                val mb = if (versao.tamanhoBytes > 0) String.format(Locale("pt", "BR"), " (%.1f MB)", versao.tamanhoBytes / 1_048_576.0) else ""
                Text("${versao.nome}$mb está disponível. Seus lançamentos continuam no celular.")
                if (versao.notas.isNotBlank()) {
                    Text(versao.notas, style = MaterialTheme.typography.bodySmall)
                }
                if (!podeInstalar) {
                    Text(
                        "Para atualizar, permita que o Gastos do Casal instale apps (só precisa fazer uma vez).",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.primary,
                    )
                }
                val p = vm.progresso
                if (p != null) {
                    if (p < 0f) LinearProgressIndicator(Modifier.fillMaxWidth())
                    else LinearProgressIndicator(progress = { p }, modifier = Modifier.fillMaxWidth())
                    Text(if (p < 0f) "Baixando..." else "Baixando... ${(p * 100).toInt()}%", style = MaterialTheme.typography.bodySmall)
                }
                vm.erro?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            }
        },
        confirmButton = {
            when {
                !podeInstalar -> TextButton(onClick = { Atualizador.abrirPermissaoInstalar(context) }) { Text("Permitir") }
                else -> TextButton(onClick = { vm.baixar() }, enabled = !baixando) { Text("Atualizar") }
            }
        },
        dismissButton = {
            TextButton(onClick = { if (baixando) vm.cancelar() else onDepois() }) { Text(if (baixando) "Cancelar" else "Depois") }
        },
    )
}
