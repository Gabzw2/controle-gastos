package br.casal.gastos.ui.screens

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.AssistChip
import androidx.compose.material3.AssistChipDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimePicker
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberTimePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import br.casal.gastos.cenario.corArgb
import br.casal.gastos.cenario.emoji
import br.casal.gastos.cenario.nome
import br.casal.gastos.core.cenario.AgendaCenarios
import br.casal.gastos.core.cenario.AgendaDia
import br.casal.gastos.core.cenario.Bloco
import br.casal.gastos.core.cenario.Lugar
import br.casal.gastos.ui.rememberContainer
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime

private val NOMES_DIAS = listOf("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo")

/** Segunda-feira qualquer: a agenda só depende do dia da semana. */
private val SEGUNDA_REF: LocalDate = LocalDate.of(2024, 1, 1)

private fun Lugar.cor(): Color = Color(corArgb())

private fun hora(t: LocalTime): String = "%02d:%02d".format(t.hour, t.minute)

/** Bloco em edição: [original] null = novo bloco naquele dia. */
private class Edicao(val dia: DayOfWeek, val original: Bloco?)

/**
 * "Horários do mascote": onde o mascote fica (escritório, lazer ou casa) em cada horário da semana.
 * A agenda é guardada só neste aparelho ([br.casal.gastos.data.UserPrefs.agendaCenarios]).
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AgendaCenariosScreen(onBack: () -> Unit) {
    val prefs = rememberContainer().prefs
    var agenda by remember { mutableStateOf(prefs.agendaCenarios) }
    var edicao by remember { mutableStateOf<Edicao?>(null) }
    var modelo by remember { mutableStateOf<Pair<String, AgendaCenarios>?>(null) }

    fun salvar(nova: AgendaCenarios) {
        agenda = nova
        prefs.agendaCenarios = nova
    }

    fun blocosDe(dia: DayOfWeek): List<Bloco> = agenda.porDia[dia]?.normalizados.orEmpty()

    fun trocarDia(dia: DayOfWeek, blocos: List<Bloco>) {
        salvar(agenda.copy(porDia = agenda.porDia + (dia to AgendaDia(AgendaDia(blocos).normalizados))))
    }

    fun copiarPara(origem: DayOfWeek, destinos: List<DayOfWeek>) {
        val blocos = blocosDe(origem)
        salvar(agenda.copy(porDia = agenda.porDia + destinos.associateWith { AgendaDia(blocos) }))
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Horários do mascote") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Voltar")
                    }
                },
            )
        },
    ) { padding ->
        Column(
            modifier = Modifier
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Text(
                "Cada bloco vale do horário que você escolher até o início do próximo. Dia sem blocos continua " +
                    "onde o dia anterior terminou. Esta agenda fica só neste celular.",
                style = MaterialTheme.typography.bodyMedium,
            )
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Lugar.values().forEach { l ->
                    Text(
                        "${l.emoji()} ${l.nome()}",
                        style = MaterialTheme.typography.labelMedium,
                        color = l.cor(),
                        fontWeight = FontWeight.SemiBold,
                    )
                }
            }
            Row(
                modifier = Modifier.horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                AssistChip(
                    onClick = { modelo = "Padrão" to AgendaCenarios.PADRAO },
                    label = { Text("Modelo: Padrão") },
                )
                AssistChip(
                    onClick = { modelo = "Noturno" to AgendaCenarios.NOTURNO },
                    label = { Text("Modelo: Noturno") },
                )
            }

            DayOfWeek.values().forEach { dia ->
                DiaCard(
                    dia = dia,
                    agenda = agenda,
                    blocos = blocosDe(dia),
                    onEditar = { edicao = Edicao(dia, it) },
                    onCopiarUteis = {
                        copiarPara(dia, DayOfWeek.values().filter { it.value in 1..5 && it != dia })
                    },
                    onCopiarTodos = { copiarPara(dia, DayOfWeek.values().filter { it != dia }) },
                    onLimpar = { trocarDia(dia, emptyList()) },
                )
            }
        }
    }

    edicao?.let { ed ->
        BlocoDialog(
            titulo = NOMES_DIAS[ed.dia.value - 1] + if (ed.original == null) " · novo bloco" else " · editar bloco",
            inicial = ed.original,
            onSalvar = { novo ->
                val outros = blocosDe(ed.dia).filter { it != ed.original }
                // o último da lista vence em horários iguais
                trocarDia(ed.dia, outros + novo)
                edicao = null
            },
            onRemover = ed.original?.let { original ->
                {
                    trocarDia(ed.dia, blocosDe(ed.dia).filter { it != original })
                    edicao = null
                }
            },
            onDismiss = { edicao = null },
        )
    }

    modelo?.let { (nome, nova) ->
        AlertDialog(
            onDismissRequest = { modelo = null },
            title = { Text("Usar o modelo $nome?") },
            text = { Text("A agenda atual da semana inteira será substituída.") },
            confirmButton = {
                TextButton(onClick = { salvar(nova); modelo = null }) { Text("Substituir") }
            },
            dismissButton = { TextButton(onClick = { modelo = null }) { Text("Cancelar") } },
        )
    }
}

@Composable
private fun DiaCard(
    dia: DayOfWeek,
    agenda: AgendaCenarios,
    blocos: List<Bloco>,
    onEditar: (Bloco?) -> Unit,
    onCopiarUteis: () -> Unit,
    onCopiarTodos: () -> Unit,
    onLimpar: () -> Unit,
) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(
                NOMES_DIAS[dia.value - 1],
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.SemiBold,
            )
            LinhaDoDia(agenda, dia)
            Row(
                modifier = Modifier.horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                blocos.forEach { b ->
                    AssistChip(
                        onClick = { onEditar(b) },
                        label = { Text("${b.lugar.emoji()} ${hora(b.inicio)}") },
                        colors = AssistChipDefaults.assistChipColors(containerColor = b.lugar.cor().copy(alpha = 0.22f)),
                    )
                }
                AssistChip(onClick = { onEditar(null) }, label = { Text("＋ Bloco") })
            }
            Row(
                modifier = Modifier.horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(4.dp),
            ) {
                TextButton(onClick = onCopiarUteis) { Text("Copiar para dias úteis") }
                TextButton(onClick = onCopiarTodos) { Text("Copiar para todos") }
                TextButton(onClick = onLimpar, enabled = blocos.isNotEmpty()) { Text("Limpar") }
            }
        }
    }
}

/** Prévia do dia: linha do tempo de 24 h (96 faixas de 15 min) colorida pelo lugar de cada horário. */
@Composable
private fun LinhaDoDia(agenda: AgendaCenarios, dia: DayOfWeek) {
    val lugares = remember(agenda, dia) {
        val data = SEGUNDA_REF.plusDays((dia.value - 1).toLong())
        List(96) { i -> agenda.lugarEm(LocalDateTime.of(data, LocalTime.of(i / 4, (i % 4) * 15))) }
    }
    val cores = remember { Lugar.values().associateWith { Color(it.corArgb()) } }
    Column {
        Canvas(
            Modifier
                .fillMaxWidth()
                .height(16.dp)
                .clip(RoundedCornerShape(8.dp)),
        ) {
            val w = size.width / 96f
            lugares.forEachIndexed { i, l ->
                drawRect(cores.getValue(l), topLeft = Offset(i * w, 0f), size = Size(w + 1f, size.height))
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            listOf("0h", "6h", "12h", "18h", "24h").forEach {
                Text(it, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

/** Escolha do lugar + TimePicker do Material3; [onRemover] só existe ao editar um bloco já salvo. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun BlocoDialog(
    titulo: String,
    inicial: Bloco?,
    onSalvar: (Bloco) -> Unit,
    onRemover: (() -> Unit)?,
    onDismiss: () -> Unit,
) {
    val estado = rememberTimePickerState(
        initialHour = inicial?.inicio?.hour ?: 9,
        initialMinute = inicial?.inicio?.minute ?: 0,
        is24Hour = true,
    )
    var lugar by remember { mutableStateOf(inicial?.lugar ?: Lugar.ESCRITORIO) }
    Dialog(onDismissRequest = onDismiss, properties = DialogProperties(usePlatformDefaultWidth = false)) {
        Surface(
            shape = MaterialTheme.shapes.extraLarge,
            tonalElevation = 6.dp,
            modifier = Modifier.padding(16.dp).widthIn(max = 380.dp).fillMaxWidth(),
        ) {
            Column(
                modifier = Modifier.verticalScroll(rememberScrollState()).padding(20.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Text(titulo, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                Row(
                    modifier = Modifier.horizontalScroll(rememberScrollState()),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    Lugar.values().forEach { l ->
                        FilterChip(
                            selected = l == lugar,
                            onClick = { lugar = l },
                            label = { Text("${l.emoji()} ${l.nome()}") },
                        )
                    }
                }
                TimePicker(state = estado)
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    if (onRemover != null) TextButton(onClick = onRemover) { Text("Remover") }
                    Spacer(Modifier.weight(1f))
                    TextButton(onClick = onDismiss) { Text("Cancelar") }
                    TextButton(onClick = { onSalvar(Bloco(LocalTime.of(estado.hour, estado.minute), lugar)) }) {
                        Text("Salvar")
                    }
                }
            }
        }
    }
}
