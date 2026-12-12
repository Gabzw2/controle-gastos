package br.casal.gastos.cenario

import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.boundsInWindow
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import br.casal.gastos.core.cenario.AgendaCenarios
import br.casal.gastos.core.cenario.ArquivosCenario
import br.casal.gastos.core.cenario.CalendarioSazonal
import br.casal.gastos.core.cenario.Fixacao
import br.casal.gastos.core.cenario.Lugar
import br.casal.gastos.core.cenario.Periodo
import br.casal.gastos.core.cenario.lugarEfetivo
import br.casal.gastos.data.UserPrefs
import br.casal.gastos.mascot.MascotAura
import br.casal.gastos.mascot.MascotController
import br.casal.gastos.mascot.MascotMood
import br.casal.gastos.mascot.MascotView
import kotlinx.coroutines.delay
import java.time.LocalDateTime

/**
 * O mascote em casa, no trabalho ou no lazer: [CenarioView] ao fundo (escolhido pela agenda do usuário, pelo período
 * do dia e pelo evento sazonal) e o [MascotView] por cima, com os pés na origem do cenário e na escala certa
 * ([CenarioStage.alinharMascote]). O MascotView é um quadrado menor, centralizado: o resto do cenário recebe o toque.
 *
 * - [modifier] precisa ter altura definida (ex.: `height(280.dp)`): o enquadramento é calculado a partir dela.
 * - Rótulo no canto ("No escritório · até 18:00"), que se atualiza sozinho a cada minuto e ao voltar ao app.
 * - Toque longo em qualquer ponto abre "Levar para: Escritório / Lazer / Casa (até a próxima troca)",
 *   que grava uma [Fixacao] em [UserPrefs.fixacaoCenario].
 * - Partículas sazonais ([ParticulasSazonais]) entre o cenário e o mascote.
 */
@Composable
fun MascotHabitat(
    file: String?,
    prefs: UserPrefs,
    modifier: Modifier = Modifier,
    fallbackEmoji: String = "🐾",
    mood: MascotMood = MascotMood.NEUTRAL,
    aura: MascotAura? = null,
    controller: MascotController? = null,
) {
    val context = LocalContext.current

    var agenda by remember { mutableStateOf(prefs.agendaCenarios) }
    var fixacao by remember { mutableStateOf(prefs.fixacaoCenario) }
    var agora by remember { mutableStateOf(LocalDateTime.now()) }

    // a agenda pode ter sido editada em outra tela: relê ao voltar
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        agenda = prefs.agendaCenarios
        fixacao = prefs.fixacaoCenario
        agora = LocalDateTime.now()
    }
    // lugar e período se atualizam sozinhos: acorda na virada de cada minuto
    LaunchedEffect(Unit) {
        while (true) {
            val n = LocalDateTime.now()
            agora = n
            delay((60 - n.second) * 1000L - n.nano / 1_000_000 + 50L)
        }
    }

    val lugar = lugarEfetivo(agenda, fixacao, agora)
    val periodo = Periodo.de(agora.toLocalTime())
    val evento = CalendarioSazonal.eventoEm(agora.toLocalDate())
    val ids = remember(file) { file?.let { ArquivosCenario.idsDoArquivoMascote(it) } }
    val arquivoCenario = remember(lugar, ids) {
        ArquivosCenario.arquivo(lugar, ids?.first, ids?.second) { assetExiste(context, it) }
    }
    val fixacaoAtiva = fixacao?.takeIf { it.vigente(agora) }
    val ate = remember(agenda, fixacaoAtiva, agora) { fixacaoAtiva?.ate ?: agenda.proximaTroca(agora) }

    var menuAberto by remember { mutableStateOf(false) }
    var visivel by remember { mutableStateOf(true) }
    val alturaTela = context.resources.displayMetrics.heightPixels
    val alinhamento = remember { CenarioStage.alinharMascote() }

    BoxWithConstraints(
        modifier = modifier
            .onGloballyPositioned { c ->
                val b = c.boundsInWindow()
                visivel = c.isAttached && b.bottom > 0f && b.top < alturaTela && b.width > 0f
            }
            // observa o toque na passada Initial (sem consumir): o MascotView/Scene continua recebendo tudo
            .pointerInput(Unit) {
                awaitEachGesture {
                    val down = awaitFirstDown(requireUnconsumed = false, pass = PointerEventPass.Initial)
                    val limite = viewConfiguration.touchSlop
                    val resultado = withTimeoutOrNull(viewConfiguration.longPressTimeoutMillis) {
                        var segurando = true
                        while (segurando) {
                            val ev = awaitPointerEvent(PointerEventPass.Initial)
                            val ch = ev.changes.firstOrNull { it.id == down.id }
                            segurando = ch != null && ch.pressed && (ch.position - down.position).getDistance() <= limite
                        }
                    }
                    if (resultado == null) menuAberto = true
                }
            },
    ) {
        val alturaCenario: Dp = if (maxHeight == Dp.Infinity) 280.dp else maxHeight

        CenarioView(
            arquivo = arquivoCenario,
            periodo = periodo,
            arquivoSazonal = evento?.arquivo,
            modifier = Modifier.fillMaxSize(),
        )

        ParticulasSazonais(evento = evento, modifier = Modifier.fillMaxSize(), ativo = visivel)

        MascotView(
            file = file,
            fallbackEmoji = fallbackEmoji,
            mood = mood,
            aura = aura,
            controller = controller,
            modifier = Modifier
                .align(Alignment.TopCenter)
                .offset(y = alturaCenario * alinhamento.topoFracao)
                .size(alturaCenario * alinhamento.alturaFracao),
        )

        Box(Modifier.align(Alignment.TopStart).padding(8.dp)) {
            val texto = rotulo(lugar, ate, agora, fixacaoAtiva != null)
            Text(
                text = "${lugar.emoji()} $texto",
                color = Color.White,
                fontSize = 11.sp,
                modifier = Modifier
                    .background(Color.Black.copy(alpha = 0.45f), RoundedCornerShape(10.dp))
                    .padding(horizontal = 8.dp, vertical = 3.dp)
                    .semantics { contentDescription = texto },
            )
            DropdownMenu(expanded = menuAberto, onDismissRequest = { menuAberto = false }) {
                DropdownMenuItem(
                    text = { Text("Levar para (até a próxima troca)", style = MaterialTheme.typography.labelMedium) },
                    onClick = {},
                    enabled = false,
                )
                Lugar.values().forEach { destino ->
                    DropdownMenuItem(
                        text = { Text("${destino.emoji()} ${destino.nome()}") },
                        onClick = {
                            val f = Fixacao(destino, fixarAte(agenda, agora))
                            prefs.fixacaoCenario = f
                            fixacao = f
                            menuAberto = false
                        },
                    )
                }
                if (fixacaoAtiva != null) {
                    DropdownMenuItem(
                        text = { Text("↩ Voltar à agenda") },
                        onClick = {
                            prefs.fixacaoCenario = null
                            fixacao = null
                            menuAberto = false
                        },
                    )
                }
            }
        }
    }
}

/** A fixação vale até a próxima troca da AGENDA (sem agenda que troque, 6 h). */
internal fun fixarAte(agenda: AgendaCenarios, agora: LocalDateTime): LocalDateTime =
    agenda.proximaTroca(agora) ?: agora.plusHours(6)

private val DIAS_CURTOS = listOf("seg", "ter", "qua", "qui", "sex", "sáb", "dom")

/** "No escritório · até 18:00" (com dia da semana quando não é hoje; "Fixado: " quando veio do toque longo). */
internal fun rotulo(lugar: Lugar, ate: LocalDateTime?, agora: LocalDateTime, fixado: Boolean): String {
    val base = (if (fixado) "Fixado: " else "") + lugar.frase()
    if (ate == null) return base
    val hora = "%02d:%02d".format(ate.hour, ate.minute)
    val quando = if (ate.toLocalDate() == agora.toLocalDate()) hora else "${DIAS_CURTOS[ate.dayOfWeek.value - 1]} $hora"
    return "$base · até $quando"
}
