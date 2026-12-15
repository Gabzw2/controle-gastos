package br.casal.gastos.update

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
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch
import java.util.Locale

/** Ao abrir o app: verifica (no máximo a cada 6 h) e oferece a versão nova. Fica junto do AppNav na MainActivity. */
@Composable
fun AtualizacaoAutomatica() {
    val context = LocalContext.current
    var nova by remember { mutableStateOf<NovaVersao?>(null) }
    LaunchedEffect(Unit) {
        nova = try {
            Atualizador.verificarSeHora(context.applicationContext)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            null
        }
    }
    nova?.let { v ->
        DialogoAtualizacao(v, onFechar = { adiou ->
            if (adiou) Atualizador.adiar(context.applicationContext, v)
            nova = null
        })
    }
}

/** Conteúdo do cartão "Atualizações" dos Ajustes: versão instalada e botão para procurar agora. */
@Composable
fun SecaoAtualizacao() {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    val versaoAtual = remember { "${Atualizador.nomeVersaoInstalada(context)} (nº ${Atualizador.versaoInstalada(context)})" }
    var procurando by remember { mutableStateOf(false) }
    var aviso by remember { mutableStateOf<String?>(null) }
    var nova by remember { mutableStateOf<NovaVersao?>(null) }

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
                        is Verificacao.Disponivel -> nova = r.versao
                        Verificacao.EmDia -> aviso = "Você já está na versão mais nova."
                        Verificacao.SemConexao -> aviso = "Sem conexão. Tente de novo mais tarde."
                        Verificacao.Indisponivel -> aviso = "Ainda não há versão publicada para baixar."
                    }
                    procurando = false
                }
            },
        ) { Text(if (procurando) "Procurando..." else "Procurar atualização") }
        aviso?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
    }

    nova?.let { v -> DialogoAtualizacao(v, onFechar = { nova = null }) }
}

/**
 * Pergunta, baixa (com progresso) e abre o instalador do Android.
 * [onFechar] recebe true quando a pessoa escolheu "Depois".
 */
@Composable
fun DialogoAtualizacao(versao: NovaVersao, onFechar: (adiou: Boolean) -> Unit) {
    val context = LocalContext.current
    val escopo = rememberCoroutineScope()
    var progresso by remember { mutableStateOf<Float?>(null) } // null = ainda não começou; -1 = tamanho desconhecido
    var erro by remember { mutableStateOf<String?>(null) }
    var download by remember { mutableStateOf<Job?>(null) }
    var podeInstalar by remember { mutableStateOf(Atualizador.podeInstalar(context)) }
    // volta da tela "instalar apps desconhecidos" do Android
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { podeInstalar = Atualizador.podeInstalar(context) }

    val baixando = download?.isActive == true

    fun comecar() {
        erro = null
        progresso = 0f
        download = escopo.launch {
            try {
                val apk = Atualizador.baixar(context.applicationContext, versao) { p -> progresso = p }
                progresso = 1f
                Atualizador.instalar(context, apk)
                onFechar(false)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                erro = "Não deu para baixar. Confira a internet e tente de novo."
                progresso = null
            }
        }
    }

    AlertDialog(
        onDismissRequest = { if (!baixando) onFechar(true) },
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
                val p = progresso
                if (p != null) {
                    if (p < 0f) LinearProgressIndicator(Modifier.fillMaxWidth())
                    else LinearProgressIndicator(progress = { p }, modifier = Modifier.fillMaxWidth())
                    Text(if (p < 0f) "Baixando..." else "Baixando... ${(p * 100).toInt()}%", style = MaterialTheme.typography.bodySmall)
                }
                erro?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            }
        },
        confirmButton = {
            when {
                !podeInstalar -> TextButton(onClick = { Atualizador.abrirPermissaoInstalar(context) }) { Text("Permitir") }
                else -> TextButton(onClick = { comecar() }, enabled = !baixando) { Text("Atualizar") }
            }
        },
        dismissButton = {
            TextButton(onClick = {
                if (baixando) {
                    download?.cancel()
                    progresso = null
                } else {
                    onFechar(true)
                }
            }) { Text(if (baixando) "Cancelar" else "Depois") }
        },
    )
}
