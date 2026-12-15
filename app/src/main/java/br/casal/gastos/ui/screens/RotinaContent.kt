package br.casal.gastos.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Bedtime
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Restaurant
import androidx.compose.material.icons.filled.SportsEsports
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material.icons.filled.Work
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarDuration
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.SnackbarResult
import androidx.compose.material3.minimumInteractiveComponentSize
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimePicker
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.rememberTimePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.Saver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.BlocoRotina
import br.casal.gastos.core.cenario.PresetRotina
import br.casal.gastos.core.cenario.ProblemaRotina
import br.casal.gastos.core.cenario.RotinaUsuario
import br.casal.gastos.ui.theme.Espaco
import kotlinx.coroutines.launch
import java.time.DayOfWeek
import java.time.LocalDateTime

private val DIAS_UTEIS = setOf(
    DayOfWeek.MONDAY, DayOfWeek.TUESDAY, DayOfWeek.WEDNESDAY, DayOfWeek.THURSDAY, DayOfWeek.FRIDAY,
)

private val ROTULO_DIA = mapOf(
    DayOfWeek.MONDAY to "Seg", DayOfWeek.TUESDAY to "Ter", DayOfWeek.WEDNESDAY to "Qua",
    DayOfWeek.THURSDAY to "Qui", DayOfWeek.FRIDAY to "Sex", DayOfWeek.SATURDAY to "Sáb", DayOfWeek.SUNDAY to "Dom",
)

/** Cor de cada ambiente na linha do tempo e nos cartões. */
fun Ambiente.corRotina(): Color = when (this) {
    Ambiente.TRABALHO -> Color(0xFF3F6FD8)
    Ambiente.LAZER -> Color(0xFF2FA06B)
    Ambiente.COMER -> Color(0xFFC46A12)
    Ambiente.CASA -> Color(0xFF6C5CB8)
}

/** Ícone do ambiente: maleta, controle, garfo e faca, casinha (lua para a noite em casa). */
fun Ambiente.iconeRotina(noite: Boolean = false): ImageVector = when (this) {
    Ambiente.TRABALHO -> Icons.Filled.Work
    Ambiente.LAZER -> Icons.Filled.SportsEsports
    Ambiente.COMER -> Icons.Filled.Restaurant
    Ambiente.CASA -> if (noite) Icons.Filled.Bedtime else Icons.Filled.Home
}

private fun hora(min: Int) = RotinaUsuario.formatar(if (min == 0) 0 else min)
private fun fimTexto(min: Int) = if (min == 0) "24:00" else RotinaUsuario.formatar(min)

private fun nomeDia(d: DayOfWeek) = ROTULO_DIA.getValue(d)

/** Letra do dia nos botões redondos (S T Q Q S S D) e o nome completo para o leitor de tela. */
private val LETRA_DIA = mapOf(
    DayOfWeek.MONDAY to "S", DayOfWeek.TUESDAY to "T", DayOfWeek.WEDNESDAY to "Q",
    DayOfWeek.THURSDAY to "Q", DayOfWeek.FRIDAY to "S", DayOfWeek.SATURDAY to "S", DayOfWeek.SUNDAY to "D",
)
private val NOME_DIA = mapOf(
    DayOfWeek.MONDAY to "Segunda-feira", DayOfWeek.TUESDAY to "Terça-feira", DayOfWeek.WEDNESDAY to "Quarta-feira",
    DayOfWeek.THURSDAY to "Quinta-feira", DayOfWeek.FRIDAY to "Sexta-feira", DayOfWeek.SATURDAY to "Sábado",
    DayOfWeek.SUNDAY to "Domingo",
)

/** Horário em edição sobrevive à rotação: índice ("-" = novo) + o bloco serializado no formato da rotina. */
private val EditorSaver = Saver<Pair<Int?, BlocoRotina>?, String>(
    save = { e -> e?.let { (i, b) -> (i?.toString() ?: "-") + "#" + RotinaUsuario(listOf(b)).serializar() } ?: "" },
    restore = { txt ->
        val partes = txt.split('#', limit = 2)
        if (partes.size != 2) null
        else RotinaUsuario.desserializar(partes[1])?.blocos?.firstOrNull()?.let { partes[0].toIntOrNull() to it }
    },
)

private val DiasSaver = Saver<Set<DayOfWeek>, String>(
    save = { dias -> DayOfWeek.entries.joinToString("") { if (it in dias) "1" else "0" } },
    restore = { m -> DayOfWeek.entries.filterIndexed { i, _ -> m.getOrNull(i) == '1' }.toSet() },
)

private fun resumoDias(dias: Set<DayOfWeek>): String = when {
    dias.size == 7 -> "Todos os dias"
    dias == DIAS_UTEIS -> "Seg–Sex"
    dias == setOf(DayOfWeek.SATURDAY, DayOfWeek.SUNDAY) -> "Sáb–Dom"
    else -> DayOfWeek.entries.filter { it in dias }.joinToString(" ") { nomeDia(it) }
}

private fun quando(t: LocalDateTime, agora: LocalDateTime): String {
    val hm = RotinaUsuario.formatar(t.hour * 60 + t.minute)
    return when (java.time.temporal.ChronoUnit.DAYS.between(agora.toLocalDate(), t.toLocalDate()).toInt()) {
        0 -> hm
        1 -> "amanhã $hm"
        else -> "${nomeDia(t.dayOfWeek).lowercase()} $hm"
    }
}

/**
 * Tela "Minha rotina" sem dependência de Android/prefs: o estado vem de fora (testável em preview).
 * [miniatura] desenha o cenário do ambiente (no app, o MascotBackgroundView); null = só o ícone.
 */
@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun RotinaContent(
    rotina: RotinaUsuario,
    onRotina: (RotinaUsuario) -> Unit,
    manual: Ambiente?,
    onManual: (Ambiente?) -> Unit,
    agora: LocalDateTime,
    onBack: () -> Unit,
    diaInicial: DayOfWeek = agora.dayOfWeek,
    editorInicial: Pair<Int?, BlocoRotina>? = null,
    miniatura: (@Composable (Ambiente, Modifier) -> Unit)? = null,
    presetInicial: PresetRotina? = null,
) {
    var dia by rememberSaveable { mutableStateOf(diaInicial) }
    var editor by rememberSaveable(stateSaver = EditorSaver) { mutableStateOf(editorInicial) }
    var presetPedido by rememberSaveable { mutableStateOf(presetInicial?.id) }
    val ambienteRotina = rotina.ambienteEm(agora)
    val ambienteAgora = manual ?: ambienteRotina
    val snackbar = remember { SnackbarHostState() }
    val escopo = rememberCoroutineScope()

    /** Muda a rotina e oferece "Desfazer" (volta à rotina de antes). */
    fun mudarComDesfazer(nova: RotinaUsuario, mensagem: String) {
        val anterior = rotina
        onRotina(nova)
        escopo.launch {
            snackbar.currentSnackbarData?.dismiss()
            val r = snackbar.showSnackbar(mensagem, actionLabel = "Desfazer", duration = SnackbarDuration.Long)
            if (r == SnackbarResult.ActionPerformed) onRotina(anterior)
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Minha rotina") },
                navigationIcon = {
                    IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Voltar") }
                },
            )
        },
        snackbarHost = { SnackbarHost(snackbar) },
    ) { padding ->
        Column(
            Modifier.padding(padding).verticalScroll(rememberScrollState()).padding(horizontal = Espaco.l, vertical = Espaco.m),
            verticalArrangement = Arrangement.spacedBy(Espaco.l),
        ) {
            Text(
                "O cenário do seu mascote muda sozinho conforme o horário.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            CartaoAgora(rotina, manual, ambienteAgora, agora, onManual, miniatura)
            SecaoPresets(rotina, onEscolher = { p -> if (rotina != p.rotina) presetPedido = p.id })

            AppCard(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
                    Text("Seu dia", style = MaterialTheme.typography.titleMedium)
                    SeletorDias(
                        selecionado = { it == dia },
                        onToque = { dia = it },
                        descricao = { d -> NOME_DIA.getValue(d) },
                    )
                    LinhaDoTempo(rotina, dia, if (dia == agora.dayOfWeek) agora.hour * 60 + agora.minute else null)
                    Legenda()
                    OutlinedButton(
                        onClick = { mudarComDesfazer(rotina.copiarDia(dia, DIAS_UTEIS), "Horários de ${nomeDia(dia)} copiados para os dias úteis") },
                    ) { Text("Copiar para dias úteis") }
                }
            }

            val doDia = rotina.blocos.withIndex().filter { dia in it.value.dias }.sortedBy { it.value.inicio }
            Column(verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        "Horários de ${nomeDia(dia)}",
                        style = MaterialTheme.typography.titleMedium,
                        modifier = Modifier.weight(1f),
                    )
                    Button(onClick = {
                        editor = null to BlocoRotina(setOf(dia), 9 * 60, 10 * 60, Ambiente.TRABALHO)
                    }) {
                        Icon(Icons.Filled.Add, contentDescription = null, Modifier.size(18.dp))
                        Spacer(Modifier.width(6.dp))
                        Text("Adicionar horário")
                    }
                }
                if (doDia.isEmpty()) {
                    Text(
                        "Nenhum horário começa neste dia: o mascote fica em casa. Adicione um horário para mudar o cenário.",
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                doDia.forEach { (i, b) -> CartaoBloco(b, onEdit = { editor = i to b }) }
            }

            val avisos = rotina.validar()
            if (avisos.isNotEmpty()) {
                Column(
                    Modifier
                        .fillMaxWidth()
                        .clip(MaterialTheme.shapes.large)
                        .background(MaterialTheme.colorScheme.tertiaryContainer)
                        .padding(Espaco.m),
                    verticalArrangement = Arrangement.spacedBy(Espaco.xs),
                ) {
                    val tinta = MaterialTheme.colorScheme.onTertiaryContainer
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                        Icon(Icons.Filled.Warning, contentDescription = null, Modifier.size(18.dp), tint = tinta)
                        Text("Confira sua rotina", style = MaterialTheme.typography.titleSmall, color = tinta)
                    }
                    avisos.forEach { Text(it.mensagem.replace("bloco", "horário"), style = MaterialTheme.typography.bodySmall, color = tinta) }
                    Text(
                        "Onde dois horários se cruzam vale o mais curto; fora deles o mascote fica em casa.",
                        style = MaterialTheme.typography.bodySmall,
                        color = tinta,
                    )
                }
            }
            Spacer(Modifier.height(Espaco.xl))
        }
    }

    presetPedido?.let { id ->
        val p = PresetRotina.TODOS.firstOrNull { it.id == id } ?: return@let
        AlertDialog(
            onDismissRequest = { presetPedido = null },
            title = { Text("Trocar sua rotina pelo modelo ${p.nome}?") },
            text = { Text("Seus horários atuais serão substituídos.") },
            confirmButton = { TextButton(onClick = { presetPedido = null; onRotina(p.rotina) }) { Text("Trocar") } },
            dismissButton = { TextButton(onClick = { presetPedido = null }) { Text("Cancelar") } },
        )
    }

    editor?.let { (indice, bloco) ->
        EditorBloco(
            inicial = bloco,
            editando = indice != null,
            onDismiss = { editor = null },
            onSalvar = { novo ->
                val lista = if (indice == null) rotina.blocos + novo
                else rotina.blocos.mapIndexed { k, b -> if (k == indice) novo else b }
                onRotina(RotinaUsuario(lista))
                editor = null
            },
            onRemover = if (indice == null) null else ({
                editor = null
                mudarComDesfazer(RotinaUsuario(rotina.blocos.filterIndexed { k, _ -> k != indice }), "Horário removido")
            }),
        )
    }
}

/**
 * Sete botões redondos de 40 dp (S T Q Q S S D) espalhados na largura, cada um com alvo de toque de 48 dp de altura e o
 * nome completo do dia para o leitor de tela.
 */
@Composable
private fun SeletorDias(
    selecionado: (DayOfWeek) -> Boolean,
    onToque: (DayOfWeek) -> Unit,
    descricao: (DayOfWeek) -> String,
    modifier: Modifier = Modifier,
) {
    // cada dia ocupa 1/7 da largura (alvo de toque da célula inteira, 48 dp de altura); o círculo tem 40 dp ou
    // encolhe para caber em telas/diálogos estreitos
    BoxWithConstraints(modifier.fillMaxWidth()) {
        val lado = minOf(40.dp, maxWidth / 7 - 2.dp)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            DayOfWeek.entries.forEach { d ->
                val sel = selecionado(d)
                val fundo = if (sel) MaterialTheme.colorScheme.primary else Color.Transparent
                val tinta = if (sel) MaterialTheme.colorScheme.onPrimary else MaterialTheme.colorScheme.onSurface
                Box(
                    Modifier
                        .weight(1f)
                        .heightIn(min = 48.dp)
                        .clickable { onToque(d) }
                        .clearAndSetSemantics {
                            contentDescription = descricao(d)
                            role = Role.Checkbox
                            selected = sel
                        },
                    contentAlignment = Alignment.Center,
                ) {
                    Box(
                        Modifier
                            .size(lado)
                            .clip(CircleShape)
                            .background(fundo)
                            .border(1.dp, if (sel) Color.Transparent else MaterialTheme.colorScheme.outlineVariant, CircleShape),
                        contentAlignment = Alignment.Center,
                    ) {
                        Text(LETRA_DIA.getValue(d), color = tinta, style = MaterialTheme.typography.labelLarge, textAlign = TextAlign.Center)
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun CartaoAgora(
    rotina: RotinaUsuario,
    manual: Ambiente?,
    ambiente: Ambiente,
    agora: LocalDateTime,
    onManual: (Ambiente?) -> Unit,
    miniatura: (@Composable (Ambiente, Modifier) -> Unit)?,
) {
    val cor = ambiente.corRotina()
    AppCard(Modifier.fillMaxWidth()) {
        Column(
            Modifier.background(cor.copy(alpha = 0.10f)).padding(Espaco.l),
            verticalArrangement = Arrangement.spacedBy(Espaco.m),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                if (miniatura != null) {
                    Box(Modifier.size(96.dp, 64.dp).clip(RoundedCornerShape(12.dp)).background(cor)) {
                        miniatura(ambiente, Modifier.fillMaxSize())
                        Box(
                            Modifier.align(Alignment.BottomStart).padding(Espaco.xs).size(24.dp).clip(CircleShape).background(cor),
                            contentAlignment = Alignment.Center,
                        ) {
                            Icon(ambiente.iconeRotina(noite = agora.hour >= 20 || agora.hour < 6), null, tint = Color.White, modifier = Modifier.size(14.dp))
                        }
                    }
                } else {
                    Box(Modifier.size(52.dp).clip(CircleShape).background(cor), contentAlignment = Alignment.Center) {
                        Icon(ambiente.iconeRotina(noite = agora.hour >= 20 || agora.hour < 6), null, tint = Color.White, modifier = Modifier.size(28.dp))
                    }
                }
                Column(Modifier.weight(1f)) {
                    if (manual != null) {
                        Text("Fixado: ${manual.rotulo}", style = MaterialTheme.typography.titleMedium)
                        Text(
                            "Toque em Automático para seguir a rotina de novo.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    } else {
                        val troca = rotina.proximaTroca(agora)
                        Text("Agora: ${ambiente.rotulo}", style = MaterialTheme.typography.titleMedium)
                        Text(
                            if (troca == null) "sem mudanças previstas"
                            else "até ${quando(troca, agora)} → depois ${rotina.ambienteEm(troca).rotulo}",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                }
            }
            FlowRow(horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                FilterChip(selected = manual == null, onClick = { onManual(null) }, label = { Text("Automático") })
                Ambiente.entries.forEach { a ->
                    FilterChip(
                        selected = manual == a,
                        onClick = { onManual(a) },
                        label = { Text(a.rotulo) },
                        leadingIcon = { Icon(a.iconeRotina(), null, Modifier.size(16.dp)) },
                    )
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun SecaoPresets(rotina: RotinaUsuario, onEscolher: (PresetRotina) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
        Text("Começar de um modelo", style = MaterialTheme.typography.titleMedium)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
            PresetRotina.TODOS.forEach { p ->
                FilterChip(selected = rotina == p.rotina, onClick = { onEscolher(p) }, label = { Text(p.nome) })
            }
        }
    }
}

/** "Trabalho 8h–12h, Comer 12h–13h, ..." para o leitor de tela (a barra inteira é UM elemento). */
private fun descricaoLinha(segmentos: List<br.casal.gastos.core.cenario.Segmento>): String =
    segmentos.joinToString(", ") { s -> "${s.ambiente.rotulo} ${horaCurta(s.inicio)}–${horaCurta(s.fim)}" }

private fun horaCurta(min: Int): String = if (min % 60 == 0) "${min / 60}h" else "${min / 60}h${"%02d".format(min % 60)}"

/** Barra de 24 h colorida por ambiente, com ícones, marcas de hora e (se [agoraMin] != null) o marcador de "agora". */
@Composable
fun LinhaDoTempo(rotina: RotinaUsuario, dia: DayOfWeek, agoraMin: Int?, modifier: Modifier = Modifier) {
    val segmentos = remember(rotina, dia) { rotina.segmentosDoDia(dia) }
    val descricao = remember(segmentos) { descricaoLinha(segmentos) }
    Column(modifier.fillMaxWidth()) {
        if (agoraMin != null) {
            // rótulo "Agora" acima do marcador
            Box(Modifier.fillMaxWidth().height(16.dp)) {
                val frac = (agoraMin / 1440f).coerceIn(0f, 1f)
                Row(Modifier.fillMaxWidth()) {
                    if (frac > 0.06f) Spacer(Modifier.weight(frac.coerceAtMost(0.88f)))
                    Text(
                        "Agora",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurface,
                        modifier = Modifier.clearAndSetSemantics { },
                    )
                    Spacer(Modifier.weight((1f - frac).coerceAtLeast(0.12f)))
                }
            }
        }
        Box(
            Modifier
                .fillMaxWidth()
                .height(60.dp)
                .clip(RoundedCornerShape(14.dp))
                .clearAndSetSemantics { contentDescription = descricao },
        ) {
            Row(Modifier.fillMaxWidth().fillMaxHeight()) {
                segmentos.forEach { s ->
                    val dur = s.fim - s.inicio
                    Box(
                        Modifier.weight(dur.toFloat()).fillMaxHeight().background(s.ambiente.corRotina()),
                        contentAlignment = Alignment.Center,
                    ) {
                        if (dur >= 75) {
                            Icon(
                                s.ambiente.iconeRotina(noite = s.inicio >= 20 * 60 || s.inicio < 5 * 60),
                                contentDescription = null,
                                tint = Color.White,
                                modifier = Modifier.size(if (dur >= 150) 26.dp else 20.dp),
                            )
                        }
                    }
                }
            }
            if (agoraMin != null) {
                Box(Modifier.fillMaxWidth((agoraMin / 1440f).coerceIn(0.002f, 1f)).fillMaxHeight()) {
                    Box(Modifier.align(Alignment.CenterEnd).width(3.dp).fillMaxHeight().background(Color.White))
                }
            }
        }
        Row(Modifier.fillMaxWidth().padding(top = Espaco.xs), horizontalArrangement = Arrangement.SpaceBetween) {
            listOf("0h", "6h", "12h", "18h", "24h").forEach {
                Text(it, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Legenda() {
    FlowRow(horizontalArrangement = Arrangement.spacedBy(Espaco.m), verticalArrangement = Arrangement.spacedBy(Espaco.xs)) {
        Ambiente.entries.forEach { a ->
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Box(Modifier.size(12.dp).clip(CircleShape).background(a.corRotina()))
                Text(
                    if (a == Ambiente.CASA) "Casa / dormir" else a.rotulo,
                    style = MaterialTheme.typography.labelMedium,
                )
            }
        }
    }
}

/** Cartão de um horário: tocar abre o editor (onde também dá para remover). */
@Composable
private fun CartaoBloco(b: BlocoRotina, onEdit: () -> Unit) {
    val cor = b.ambiente.corRotina()
    AppCard(Modifier.fillMaxWidth(), onClick = onEdit) {
        Row(Modifier.padding(horizontal = Espaco.m, vertical = Espaco.m), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(40.dp).clip(CircleShape).background(cor), contentAlignment = Alignment.Center) {
                Icon(b.ambiente.iconeRotina(), null, tint = Color.White, modifier = Modifier.size(22.dp))
            }
            Spacer(Modifier.width(Espaco.m))
            Column(Modifier.weight(1f)) {
                Text(b.ambiente.rotulo, style = MaterialTheme.typography.titleSmall)
                Text(
                    "${hora(b.inicio)} – ${fimTexto(b.fim)}" + if (b.fim in 1 until b.inicio) " (dia seguinte)" else "",
                    style = MaterialTheme.typography.bodyMedium,
                )
                Text(resumoDias(b.dias), style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
private fun EditorBloco(
    inicial: BlocoRotina,
    editando: Boolean,
    onDismiss: () -> Unit,
    onSalvar: (BlocoRotina) -> Unit,
    onRemover: (() -> Unit)?,
) {
    var ambiente by rememberSaveable { mutableStateOf(inicial.ambiente) }
    var dias by rememberSaveable(stateSaver = DiasSaver) { mutableStateOf(inicial.dias) }
    var inicio by rememberSaveable { mutableStateOf(inicial.inicio) }
    var fim by rememberSaveable { mutableStateOf(inicial.fim) }
    var escolhendo by rememberSaveable { mutableStateOf<Int?>(null) } // 0 = início, 1 = fim

    val bloco = BlocoRotina(dias, inicio, fim, ambiente)
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(if (editando) "Editar horário" else "Novo horário") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
                Text("O que você faz", style = MaterialTheme.typography.labelLarge)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                    Ambiente.entries.forEach { a ->
                        FilterChip(
                            selected = ambiente == a,
                            onClick = { ambiente = a },
                            label = { Text(a.rotulo) },
                            leadingIcon = { Icon(a.iconeRotina(), null, Modifier.size(16.dp)) },
                        )
                    }
                }
                Text("Horário", style = MaterialTheme.typography.labelLarge)
                Row(horizontalArrangement = Arrangement.spacedBy(Espaco.s), verticalAlignment = Alignment.CenterVertically) {
                    Text("Das")
                    OutlinedButton(onClick = { escolhendo = 0 }) { Text(hora(inicio)) }
                    Text("às")
                    OutlinedButton(onClick = { escolhendo = 1 }) { Text(fimTexto(fim)) }
                }
                if (bloco.atravessaMeiaNoite && fim != 0) {
                    Text("Termina no dia seguinte.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                if (inicio == fim) {
                    Text("Início e fim não podem ser iguais.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
                }
                Text("Dias", style = MaterialTheme.typography.labelLarge)
                SeletorDias(
                    selecionado = { it in dias },
                    onToque = { d -> dias = if (d in dias) dias - d else dias + d },
                    descricao = { d -> NOME_DIA.getValue(d) },
                )
                if (dias.isEmpty()) {
                    Text("Escolha ao menos um dia.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
                }
                if (onRemover != null) {
                    TextButton(
                        onClick = onRemover,
                        colors = androidx.compose.material3.ButtonDefaults.textButtonColors(contentColor = MaterialTheme.colorScheme.error),
                    ) {
                        Icon(Icons.Filled.Delete, contentDescription = null, Modifier.size(18.dp))
                        Spacer(Modifier.width(6.dp))
                        Text("Remover este horário")
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = { onSalvar(bloco) }, enabled = bloco.valido) { Text("Salvar") } },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancelar") } },
    )

    escolhendo?.let { qual ->
        val atual = if (qual == 0) inicio else fim % 1440
        val estado = rememberTimePickerState(initialHour = atual / 60, initialMinute = atual % 60, is24Hour = true)
        AlertDialog(
            onDismissRequest = { escolhendo = null },
            title = { Text(if (qual == 0) "Começa às" else "Termina às") },
            text = { TimePicker(state = estado) },
            confirmButton = {
                TextButton(onClick = {
                    val m = estado.hour * 60 + estado.minute
                    if (qual == 0) inicio = m else fim = m
                    escolhendo = null
                }) { Text("OK") }
            },
            dismissButton = { TextButton(onClick = { escolhendo = null }) { Text("Cancelar") } },
        )
    }
}
