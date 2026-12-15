package br.casal.gastos.ui.screens

import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.produceState
import androidx.compose.ui.platform.LocalContext
import br.casal.gastos.cenario.MascotBackgroundView
import br.casal.gastos.cenario.rotinaUsuario
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.mascot.MascotCatalog
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import br.casal.gastos.core.cenario.RotinaCenario
import br.casal.gastos.ui.rememberContainer
import java.time.LocalDateTime
import kotlinx.coroutines.delay

/** "Minha rotina": edita a rotina salva em UserPrefs.mascotRotina e fixa/solta o ambiente manual. */
@Composable
fun RotinaScreen(onBack: () -> Unit) {
    val prefs = rememberContainer().prefs
    var rotina by remember { mutableStateOf(prefs.rotinaUsuario()) }
    var manual by remember { mutableStateOf(RotinaCenario.decodificar(prefs.mascotAmbiente)) }
    var agora by remember { mutableStateOf(LocalDateTime.now()) }
    val context = LocalContext.current
    val catalogo by produceState(MascotCatalog.emCache() ?: emptyList()) {
        if (value.isEmpty()) value = withContext(Dispatchers.IO) { runCatching { MascotCatalog.load(context) }.getOrDefault(emptyList()) }
    }
    val tema = MascotCatalog.temaFor(catalogo, prefs.mascotFile)
    // o cartão "Agora" se atualiza a cada minuto (a tela é de edição; não é o loop do cenário)
    androidx.compose.runtime.LaunchedEffect(Unit) {
        while (true) {
            delay(60_000L - (System.currentTimeMillis() % 60_000L) + 200L)
            agora = LocalDateTime.now()
        }
    }
    RotinaContent(
        rotina = rotina,
        onRotina = { rotina = it; prefs.mascotRotina = it.serializar() },
        manual = manual,
        onManual = { manual = it; prefs.mascotAmbiente = RotinaCenario.codificar(it) },
        agora = agora,
        onBack = onBack,
        miniatura = { ambiente, mod ->
            // miniatura parada do cenário do mascote atual no ambiente mostrado
            MascotBackgroundView(
                ambiente, RotinaCenario.periodo(agora), tema, mod,
                estacao = Estacao.efetiva(Estacao.decodificar(prefs.mascotEstacao), agora.toLocalDate()),
                reduzirMovimento = true,
            )
        },
    )
}
