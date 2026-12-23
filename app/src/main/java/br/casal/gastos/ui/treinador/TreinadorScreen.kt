package br.casal.gastos.ui.treinador

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.AcUnit
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.CreditCard
import androidx.compose.material.icons.filled.DonutLarge
import androidx.compose.material.icons.filled.EmojiEvents
import androidx.compose.material.icons.filled.Event
import androidx.compose.material.icons.filled.Insights
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material.icons.filled.LocalFireDepartment
import androidx.compose.material.icons.filled.Psychology
import androidx.compose.material.icons.filled.Savings
import androidx.compose.material.icons.filled.ShoppingCart
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.treinador.*
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.YearMonth

/** Nome gentil de cada faixa do índice. */
fun nomeFaixa(f: FaixaSaude): String = when (f.name) {
    "FLORESCENDO" -> "Florescendo"
    "EQUILIBRADO" -> "Equilibrado"
    "CUIDANDO" -> "Cuidando"
    else -> "Recomeçando"
}

@Composable
fun corFaixa(f: FaixaSaude): Color {
    val g = MaterialTheme.gastos
    return when (f.name) {
        "FLORESCENDO" -> g.income
        "EQUILIBRADO" -> MaterialTheme.colorScheme.primary
        "CUIDANDO" -> MaterialTheme.colorScheme.tertiary
        else -> g.chart[1] // recomeçando: azul-violeta calmo, nunca vermelho
    }
}

/** Aba "Planejar" (hub do treinador): pode gastar, os atalhos para cada parte e, abaixo, índice, sequência, previsão e gatilhos. */
@Composable
fun TreinadorScreen(
    vm: TreinadorViewModel,
    onAbrir: (String) -> Unit,
    onCheckin: () -> Unit,
) {
    val painel by vm.painel.collectAsStateWithLifecycle()
    val config by vm.config.collectAsStateWithLifecycle()
    val mes by vm.mesBruto.collectAsStateWithLifecycle()
    val checkins by vm.checkins.collectAsStateWithLifecycle()
    val dividas by vm.dividas.collectAsStateWithLifecycle()
    val desejos by vm.desejos.collectAsStateWithLifecycle()
    val contas by vm.contas.collectAsStateWithLifecycle()
    val repetidos by vm.repetidos.collectAsStateWithLifecycle()
    val conferirRepetidos by vm.conferirRepetidos.collectAsStateWithLifecycle()
    LaunchedEffect(Unit) { vm.atualizarConferirRepetidos() }
    var editarRenda by rememberSaveable { mutableStateOf(false) }

    TelaTreinador("Planejar", onBack = null) {
        val p = painel
        if (p == null) {
            item(key = "carregando") {
                VazioQueEnsina(
                    Icons.Filled.Insights, "Preparando seu plano",
                    "Assim que os números do mês chegarem, eu mostro quanto dá para gastar por dia.", null, {},
                )
            }
            return@TelaTreinador
        }
        if (conferirRepetidos && repetidos.isNotEmpty()) {
            item(key = "repetidos") {
                CartaoSecao("Confiram itens repetidos") {
                    Text(
                        "Ao juntar os dois celulares, apareceram itens com o mesmo nome e valor. " +
                            "Vejam se são o mesmo e apaguem um deles; eu não apago nada sozinho.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    repetidos.forEach { grupo ->
                        val tipo = when (grupo.first().tipo) {
                            "divida" -> "Dívida"
                            "conta" -> "Conta fixa"
                            else -> "Meta"
                        }
                        Text(
                            "$tipo: ${grupo.first().nome} · ${brl(grupo.first().valorCents)} (${grupo.size}x)",
                            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                        val tipos = repetidos.map { it.first().tipo }.toSet()
                        if ("divida" in tipos) TextButton(onClick = { onAbrir("dividas") }) { Text("Ver dívidas") }
                        if ("conta" in tipos) TextButton(onClick = { onAbrir("contas") }) { Text("Ver contas") }
                        if ("meta" in tipos) TextButton(onClick = { onAbrir("metas") }) { Text("Ver metas") }
                    }
                    TextButton(onClick = { vm.dispensarRepetidos() }) { Text("Já conferimos") }
                }
            }
        }
        item(key = "pode") {
            CartaoPodeGastar(
                p, rendaConfig = config.rendaMensalCents, ganhos = mes.ganhosCents, gastos = mes.gastosCents,
                onEditarRenda = { editarRenda = true },
            )
        }
        item(key = "atalhos") {
            Column(verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
                val fixas = contas.filter { it.ativa }
                val aPagar = fixas.filter { !ContaPaga.quitada(it.pagaMes, YearMonth.from(p.hoje)) }.sumOf { it.valorCents }
                Atalho(
                    Icons.Filled.Event, "Contas fixas",
                    when {
                        contas.isEmpty() -> "O que você paga todo mês: eu lembro antes"
                        fixas.isEmpty() -> "Todas pausadas"
                        aPagar > 0 -> "Falta pagar ${brl(aPagar)} neste mês"
                        else -> "Tudo pago neste mês ✓"
                    },
                ) { onAbrir("contas") }
                val ativas = p.dividas.filter { it.saldoAtualCents > 0 }
                Atalho(
                    Icons.Filled.CreditCard, "Sair do vermelho",
                    if (ativas.isEmpty()) "Cadastre uma dívida e eu monto o plano"
                    else "${ativas.size} ${if (ativas.size == 1) "dívida" else "dívidas"} · ${brl(ativas.sumOf { it.saldoAtualCents })}",
                ) { onAbrir(if (dividas.isEmpty()) "dividas" else "plano") }
                if (dividas.isNotEmpty()) {
                    Atalho(Icons.Filled.CreditCard, "Minhas dívidas", "Pagamentos, saldos e comemorações") { onAbrir("dividas") }
                }
                Atalho(
                    Icons.Filled.Savings, "Metas e cofrinho",
                    if (p.metas.isEmpty()) "Comece pela reserva de emergência" else p.metas.joinToString(" · ") { "${it.nome} ${it.pct}%" },
                ) { onAbrir("metas") }
                Atalho(
                    Icons.Filled.DonutLarge, "Limites por categoria",
                    if (p.envelopes.isEmpty()) "Combine um valor por categoria" else "${p.envelopes.count { it.pct < 100 }} de ${p.envelopes.size} dentro do limite",
                ) { onAbrir("limites") }
                Atalho(
                    Icons.Filled.ShoppingCart, "Quero comprar",
                    desejos.count { it.estado.name == "ESPERANDO" }.let { n -> if (n == 0) "Espere 24 h antes de decidir" else "$n na lista de espera" },
                ) { onAbrir("desejos") }
                Atalho(
                    Icons.Filled.EmojiEvents, "Conquistas",
                    "${p.conquistas.size} de ${Conquista.entries.size} medalhas",
                ) { onAbrir("conquistas") }
            }
        }
        item(key = "saude") { CartaoSaude(p.saude) }
        item(key = "sequencia") { CartaoSequencia(p.sequencia, p.hoje, checkins, onCheckin) }
        p.previsao?.let { prev -> item(key = "previsao") { CartaoPrevisao(prev) } }
        if (p.gatilhos.amostraSuficiente) item(key = "gatilhos") { CartaoGatilhos(p.gatilhos) }
    }

    if (editarRenda) {
        var texto by rememberSaveable { mutableStateOf(if (config.rendaMensalCents > 0) centsToInput(config.rendaMensalCents) else "") }
        DialogoForm(
            titulo = "Renda mensal da casa",
            podeSalvar = texto.isBlank() || parseAmountCents(texto) != null,
            onSalvar = {
                vm.salvarConfig(config.copy(rendaMensalCents = parseAmountCents(texto) ?: 0L))
                editarRenda = false
            },
            onFechar = { editarRenda = false },
        ) {
            Text(
                "Some o que entra todo mês (salários, bicos). Se os ganhos lançados forem maiores, eu uso eles.",
                style = MaterialTheme.typography.bodyMedium,
            )
            CampoDinheiro(texto, { texto = it }, "Renda mensal")
        }
    }
}

@Composable
private fun CartaoPodeGastar(p: Painel, rendaConfig: Long, ganhos: Long, gastos: Long, onEditarRenda: () -> Unit) {
    val pg = p.podeGastar
    var aberta by rememberSaveable { mutableStateOf(false) }
    AppCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            Text("Pode gastar hoje", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (pg.estado.name == "SEM_DADOS") {
                Text("Me conta sua renda e eu calculo quanto dá por dia", style = MaterialTheme.typography.titleMedium)
                Button(onClick = onEditarRenda, modifier = Modifier.fillMaxWidth().height(48.dp), shape = MaterialTheme.shapes.medium) {
                    Text("Informar a renda")
                }
                return@Column
            }
            Text(
                brl(pg.hojeCents), style = MaterialTheme.typography.displayMedium,
                color = MaterialTheme.colorScheme.onSurface, maxLines = 1,
            )
            Text(
                when (pg.estado.name) {
                    "ZERADO" -> if (pg.amanhaCents > 0) "Por hoje fechamos. Amanhã recomeça com ${brl(pg.amanhaCents)}"
                    else "Este mês está apertado, e tudo bem: o plano abaixo mostra o próximo passo"
                    "JUSTO" -> "Dá para ir com calma." + (if (pg.amanhaCents > 0) " Amanhã: ${brl(pg.amanhaCents)}" else "")
                    else -> "Com tranquilidade." + (if (pg.amanhaCents > 0) " Amanhã: ${brl(pg.amanhaCents)}" else "")
                },
                style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Row(
                Modifier.fillMaxWidth().heightIn(min = 48.dp).clip(MaterialTheme.shapes.small).clickable(
                    onClickLabel = if (aberta) "Fechar a conta" else "Ver a conta",
                ) { aberta = !aberta },
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text("Como cheguei nesse valor", Modifier.weight(1f), style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
                Icon(
                    if (aberta) Icons.Filled.KeyboardArrowUp else Icons.Filled.KeyboardArrowDown,
                    contentDescription = null, tint = MaterialTheme.colorScheme.primary,
                )
            }
            if (aberta) {
                val renda = maxOf(rendaConfig, ganhos)
                val reservado = (renda - gastos - pg.disponivelMesCents).coerceAtLeast(0)
                LinhaValor(if (ganhos > rendaConfig) "Ganhos do mês" else "Renda do mês", brl(renda))
                LinhaValor("Gastos do mês", "- " + brl(gastos))
                LinhaValor("Contas, dívidas e metas do mês", "- " + brl(reservado))
                LinhaValor("Sobra para o resto do mês", brl(pg.disponivelMesCents.coerceAtLeast(0)), destaque = true)
                LinhaValor("Dias até o fim do mês (com hoje)", pg.diasRestantes.toString())
                LinhaValor("Valor do dia", brl(pg.porDiaCents), destaque = true)
                TextButton(onClick = onEditarRenda, modifier = Modifier.heightIn(min = 48.dp)) { Text("Editar a renda mensal") }
            }
        }
    }
}

@Composable
private fun CartaoSaude(s: IndiceSaude) {
    val cor = corFaixa(s.faixa)
    AppCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.l)) {
                AnelSaude(s.valor, cor, Modifier.size(84.dp))
                Column(Modifier.weight(1f)) {
                    Text("Saúde financeira", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(nomeFaixa(s.faixa), style = MaterialTheme.typography.titleLarge, color = cor, maxLines = 1)
                    Text(
                        "Aparecer todo dia já sobe o índice",
                        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
            ParteSaude("Sobra do mês", s.fluxo, 30.0)
            ParteSaude("Dívidas", s.dividas, 25.0)
            ParteSaude("Reserva", s.reserva, 15.0)
            ParteSaude("Limites", s.envelopes, 10.0)
            ParteSaude("Hábito (check-ins)", s.habito, 20.0)
        }
    }
}

@Composable
fun AnelSaude(valor: Int, cor: Color, modifier: Modifier = Modifier) {
    val trilho = MaterialTheme.colorScheme.surfaceVariant
    Box(modifier.semantics { contentDescription = "Índice de saúde $valor de 100" }, contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            val esp = size.minDimension * 0.12f
            val d = size.minDimension - esp
            val topo = androidx.compose.ui.geometry.Offset((size.width - d) / 2f, (size.height - d) / 2f)
            val area = androidx.compose.ui.geometry.Size(d, d)
            drawArc(trilho, 0f, 360f, false, topo, area, style = Stroke(esp))
            drawArc(cor, -90f, 360f * valor.coerceIn(0, 100) / 100f, false, topo, area, style = Stroke(esp, cap = StrokeCap.Round))
        }
        Text(valor.toString(), style = MaterialTheme.typography.titleLarge, modifier = Modifier.clearAndSetSemantics { })
    }
}

@Composable
private fun ParteSaude(rotulo: String, valor: Double, max: Double) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(Modifier.fillMaxWidth()) {
            Text(rotulo, Modifier.weight(1f), style = MaterialTheme.typography.bodySmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
            Text(
                "${Math.round(valor)} de ${max.toInt()}", style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1,
            )
        }
        BarraProgresso((valor / max).toFloat(), MaterialTheme.colorScheme.primary, altura = 6.dp)
    }
}

/** Sequência: chama, recorde e os 7 dias da semana (segunda a domingo). */
@Composable
fun CartaoSequencia(seq: EstadoSequencia, hoje: LocalDate, checkins: Map<LocalDate, TipoDia>, onCheckin: () -> Unit) {
    val g = MaterialTheme.gastos
    AppCard(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                IconeCirculo(Icons.Filled.LocalFireDepartment, g.onWarn, g.warn, 44.dp)
                Column(Modifier.weight(1f)) {
                    Text(
                        if (seq.atual == 1) "1 dia seguido" else "${seq.atual} dias seguidos",
                        style = MaterialTheme.typography.titleMedium, maxLines = 1,
                    )
                    Text(
                        "Recorde: ${seq.recorde}" + if (seq.congelamentoDisponivel) " · 1 congelamento livre esta semana" else "",
                        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1, overflow = TextOverflow.Ellipsis,
                    )
                }
            }
            SemanaCheckins(hoje, checkins, seq.feitoHoje)
            if (!seq.feitoHoje) {
                Button(onClick = onCheckin, modifier = Modifier.fillMaxWidth().height(48.dp), shape = MaterialTheme.shapes.medium) {
                    Text("Fazer o check-in de hoje")
                }
            } else {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Filled.Check, contentDescription = null, tint = g.income, modifier = Modifier.size(18.dp))
                    Spacer(Modifier.width(Espaco.s))
                    Text("Check-in de hoje feito", style = MaterialTheme.typography.bodyMedium)
                }
            }
        }
    }
}

private val LETRAS = listOf("S", "T", "Q", "Q", "S", "S", "D")
private val NOMES_DIAS = listOf("segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo")

@Composable
private fun SemanaCheckins(hoje: LocalDate, checkins: Map<LocalDate, TipoDia>, feitoHoje: Boolean) {
    val segunda = hoje.with(DayOfWeek.MONDAY)
    val g = MaterialTheme.gastos
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        for (i in 0..6) {
            val dia = segunda.plusDays(i.toLong())
            val tipo = if (dia == hoje && feitoHoje) TipoDia.FEITO else checkins[dia]
            val futuro = dia.isAfter(hoje)
            val (fundo, tinta, estado) = when {
                tipo == TipoDia.FEITO -> Triple(g.warn, g.onWarn, "feito")
                tipo == TipoDia.CONGELADO -> Triple(MaterialTheme.colorScheme.primaryContainer, MaterialTheme.colorScheme.onPrimaryContainer, "congelado")
                futuro -> Triple(Color.Transparent, MaterialTheme.colorScheme.onSurfaceVariant, "ainda não chegou")
                else -> Triple(MaterialTheme.colorScheme.surfaceVariant, MaterialTheme.colorScheme.onSurfaceVariant, "sem check-in")
            }
            Column(
                horizontalAlignment = Alignment.CenterHorizontally,
                modifier = Modifier.clearAndSetSemantics { contentDescription = "${NOMES_DIAS[i]}: $estado" },
            ) {
                Box(
                    Modifier.size(34.dp).clip(CircleShape).background(fundo)
                        .then(if (dia == hoje) Modifier.border(2.dp, MaterialTheme.colorScheme.primary, CircleShape) else Modifier),
                    contentAlignment = Alignment.Center,
                ) {
                    when (tipo) {
                        TipoDia.FEITO -> Icon(Icons.Filled.LocalFireDepartment, null, tint = tinta, modifier = Modifier.size(18.dp))
                        TipoDia.CONGELADO -> Icon(Icons.Filled.AcUnit, null, tint = tinta, modifier = Modifier.size(18.dp))
                        else -> Text(LETRAS[i], style = MaterialTheme.typography.labelMedium, color = tinta)
                    }
                }
            }
        }
    }
}

@Composable
private fun CartaoPrevisao(prev: Previsao) {
    CartaoSecao("Previsão do mês") {
        val saldo = prev.saldoPrevistoCents
        Text(
            if (saldo >= 0) "No ritmo atual, o mês fecha com ${brl(saldo)} sobrando"
            else "No ritmo atual, faltariam ${brl(-saldo)} no fim do mês. Dá tempo de ajustar, um dia de cada vez",
            style = MaterialTheme.typography.bodyLarge,
        )
        LinhaValor("Ritmo de gastos do dia a dia", brl(prev.ritmoDiarioCents) + " por dia")
        LinhaValor("Gasto previsto no mês", brl(prev.gastoPrevistoCents))
    }
}

@Composable
private fun CartaoGatilhos(g: Gatilhos) {
    CartaoSecao("O que pesa no impulso") {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
            IconeCirculo(Icons.Filled.Psychology, MaterialTheme.colorScheme.onPrimaryContainer, MaterialTheme.colorScheme.primaryContainer)
            Text(
                "${g.pctImpulso}% do que vocês marcaram foi por impulso (${brl(g.impulsoCents)})",
                style = MaterialTheme.typography.bodyMedium, modifier = Modifier.weight(1f),
            )
        }
        g.principal?.let { pr ->
            Text(
                "${FalasDoPainel.gatilhoTexto(pr)} concentram a maior parte. Combinar um valor para esse momento ajuda.",
                style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

@Composable
private fun Atalho(icone: ImageVector, titulo: String, sub: String, onClick: () -> Unit) {
    AppCard(Modifier.fillMaxWidth(), onClick = onClick) {
        Row(
            Modifier.fillMaxWidth().heightIn(min = 64.dp).padding(horizontal = Espaco.l, vertical = Espaco.m),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(Espaco.m),
        ) {
            IconeCirculo(icone, MaterialTheme.colorScheme.onPrimaryContainer, MaterialTheme.colorScheme.primaryContainer)
            Column(Modifier.weight(1f)) {
                Text(titulo, style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text(
                    sub, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
            }
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}
