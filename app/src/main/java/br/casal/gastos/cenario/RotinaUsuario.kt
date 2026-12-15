package br.casal.gastos.cenario

import android.content.SharedPreferences
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.State
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.RotinaCenario
import br.casal.gastos.core.cenario.RotinaUsuario
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.ui.rememberContainer
import java.time.Duration
import java.time.LocalDateTime
import kotlinx.coroutines.delay

/** Rotina salva do usuário; ausente ou ilegível = preset padrão. */
fun UserPrefs.rotinaUsuario(): RotinaUsuario =
    RotinaUsuario.desserializar(mascotRotina) ?: RotinaUsuario.PADRAO

/** Ambiente agora: o ambiente fixado manualmente, senão o da rotina do usuário. */
fun UserPrefs.ambienteAgora(agora: LocalDateTime = LocalDateTime.now()): Ambiente =
    RotinaCenario.decodificar(mascotAmbiente) ?: rotinaUsuario().ambienteEm(agora)

/**
 * Ambiente atual do cenário do mascote: o override manual (UserPrefs.mascotAmbiente) se o usuário fixou um,
 * senão o da rotina salva ("Minha rotina"). Reage a mudanças das preferências e se reavalia exatamente na
 * virada de cada bloco (um único delay até o próximo instante de troca; sem polling) e ao voltar para o app.
 */
@Composable
fun rememberAmbienteAtual(): State<Ambiente> {
    val prefs = rememberContainer().prefs
    val estado = remember(prefs) { mutableStateOf(prefs.ambienteAgora()) }
    var versao by remember { mutableIntStateOf(0) }

    val ouvinte = remember(prefs) {
        SharedPreferences.OnSharedPreferenceChangeListener { _, _ -> versao++ }
    }
    DisposableEffect(prefs, ouvinte) {
        prefs.registrarOuvinte(ouvinte)
        onDispose { prefs.removerOuvinte(ouvinte) }
    }
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { versao++ }

    LaunchedEffect(prefs, versao) {
        while (true) {
            val agora = LocalDateTime.now()
            estado.value = prefs.ambienteAgora(agora)
            if (RotinaCenario.decodificar(prefs.mascotAmbiente) != null) break // fixado: nada a agendar
            val troca = prefs.rotinaUsuario().proximaTroca(agora) ?: break
            // +500 ms de folga para cair depois da fronteira
            delay(Duration.between(agora, troca).toMillis().coerceAtLeast(0L) + 500L)
        }
    }
    return estado
}
