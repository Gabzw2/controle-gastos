package br.casal.gastos.ui.treinador

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.selectable
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.CreditCard
import androidx.compose.material.icons.filled.Remove
import androidx.compose.material3.FilledTonalIconButton
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.treinador.*
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import java.time.YearMonth
import kotlinx.coroutines.delay

/** Passo do controle de extra mensal (R$ 50). */
private const val PASSO_EXTRA = 5_000L

/**
 * Plano para sair do vermelho: bola de neve x avalanche lado a lado (data e juros de cada), extra mensal que recalcula na
 * hora (o simulador "e se eu pagar R$ 50 a mais"), cronograma mês a mês e a data prevista em destaque.
 */
@Composable
fun PlanoScreen(vm: TreinadorViewModel, onBack: () -> Unit, onAbrirDividas: () -> Unit) {
    val dividas by vm.dividas.collectAsStateWithLifecycle()
    val painel by vm.painel.collectAsStateWithLifecycle()
    val movimentos by vm.movimentos.collectAsStateWithLifecycle()
    val config by vm.config.collectAsStateWithLifecycle()

    var extra by rememberSaveable { mutableLongStateOf(-1L) }
    val extraAtual = if (extra < 0) config.extraDividasCents else extra
    // grava o extra depois que o usuário para de mexer (o cálculo na tela já é imediato)
    LaunchedEffect(extra) {
        if (extra < 0 || extra == config.extraDividasCents) return@LaunchedEffect
        delay(800)
        vm.salvarConfig(config.copy(extraDividasCents = extra))
    }
    // saiu da tela antes dos 800 ms: grava agora, senão o valor escolhido se perderia
    val gravarPendente by rememberUpdatedState(newValue = {
        if (extra >= 0 && extra != config.extraDividasCents) vm.salvarConfig(config.copy(extraDividasCents = extra))
    })
    DisposableEffect(Unit) { onDispose { gravarPendente() } }

    val lista = dividasParaPlano(dividas, painel, movimentos)
    val inicio = remember { YearMonth.now() }
    val (neve, avalanche) = remember(lista, extraAtual) { Plano.comparar(lista, extraAtual, inicio) }
    val escolhida = if (config.estrategia.name == "AVALANCHE") avalanche else neve
    val nomes = lista.associate { it.id to it.nome }

    TelaTreinador("Plano para quitar", onBack) {
        if (lista.isEmpty()) {
            item(key = "vazio") {
                VazioQueEnsina(
                    Icons.Filled.CreditCard,
                    if (dividas.isEmpty()) "Sem dívidas cadastradas" else "Nenhuma dívida em aberto 🎉",
                    if (dividas.isEmpty()) "Cadastre as dívidas e eu mostro a melhor ordem para pagar e quando vocês ficam livres."
                    else "Tudo quitado. Se aparecer outra, é só cadastrar.",
                    "Ver dívidas", onAbrirDividas,
                )
            }
            return@TelaTreinador
        }
        item(key = "destaque") {
            CartaoSecao(null) {
                if (escolhida.viavel && escolhida.quitacaoTotal != null) {
                    Text("Livres das dívidas em", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    Text(
                        mesAnoLongo(escolhida.quitacaoTotal!!), style = MaterialTheme.typography.displaySmall,
                        color = MaterialTheme.colorScheme.primary,
                        modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite },
                    )
                    if (lista.any { it.jurosCentesimosPctMes <= 0 }) AvisoSemJuros()
                    Text(
                        "${escolhida.meses.size} meses · ${brl(escolhida.totalJurosCents)} de juros · ${brl(escolhida.totalPagoCents)} no total",
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                } else if (escolhida.semOrcamento) {
                    Text(
                        "Defina uma parcela ou um valor extra para montar o plano",
                        style = MaterialTheme.typography.titleMedium,
                    )
                    Text(
                        "Sem parcela mínima nem extra por mês, não dá para prever quando a dívida acaba. " +
                            "Edite a dívida com a parcela ou use o campo de extra logo abaixo.",
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                } else {
                    val travada = escolhida.travada?.let { nomes[it] } ?: "uma das dívidas"
                    Text(
                        "A parcela ainda não cobre os juros de $travada. Vale renegociar: quer um roteiro?",
                        style = MaterialTheme.typography.titleMedium,
                    )
                    Text(
                        "1. Ligue para o banco e peça a proposta de renegociação por escrito. " +
                            "2. Compare a nova parcela com o \"pode gastar\". 3. Só feche se a parcela couber no mês. " +
                            "Enquanto isso, um pouco de extra por mês já ajuda.",
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            }
        }
        item(key = "estrategias") {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                CartaoEstrategia(
                    "Bola de neve", "Menor saldo primeiro: vitórias rápidas", neve,
                    selecionada = config.estrategia.name != "AVALANCHE", modifier = Modifier.weight(1f),
                ) { vm.salvarConfig(config.copy(estrategia = Estrategia.BOLA_DE_NEVE)) }
                CartaoEstrategia(
                    "Avalanche", "Maior juro primeiro: menos juros", avalanche,
                    selecionada = config.estrategia.name == "AVALANCHE", modifier = Modifier.weight(1f),
                ) { vm.salvarConfig(config.copy(estrategia = Estrategia.AVALANCHE)) }
            }
        }
        item(key = "extra") {
            CartaoSecao("Extra por mês para as dívidas") {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                    FilledTonalIconButton(
                        onClick = { extra = (extraAtual - PASSO_EXTRA).coerceAtLeast(0) },
                        enabled = extraAtual > 0, modifier = Modifier.size(48.dp),
                    ) { Icon(Icons.Filled.Remove, contentDescription = "Menos R$ 50") }
                    Text(
                        brl(extraAtual), style = MaterialTheme.typography.headlineSmall, modifier = Modifier.weight(1f)
                            .semantics { liveRegion = LiveRegionMode.Polite },
                        maxLines = 1,
                    )
                    FilledTonalIconButton(
                        onClick = { extra = extraAtual + PASSO_EXTRA }, modifier = Modifier.size(48.dp),
                    ) { Icon(Icons.Filled.Add, contentDescription = "Mais R$ 50") }
                }
                Text(
                    "Além das parcelas mínimas. O valor vai todo para a dívida em foco e, quando ela acaba, rola para a próxima.",
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        if (escolhida.ordem.isNotEmpty()) {
            item(key = "ordem") {
                CartaoSecao("Ordem de pagamento") {
                    escolhida.ordem.forEachIndexed { i, id ->
                        val q = escolhida.quitacaoPorDivida[id]
                        LinhaValor("${i + 1}. ${nomes[id] ?: "Dívida"}", q?.let { "quita em ${mesAnoLongo(it)}" } ?: "-")
                    }
                }
            }
        }
        if (escolhida.meses.isNotEmpty()) {
            item(key = "crono-titulo") {
                Text("Mês a mês", style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(horizontal = Espaco.xs))
            }
            val meses = escolhida.meses.take(120)
            items(meses.size, key = { "m-" + meses[it].mes }) { i -> LinhaMes(meses[i], nomes) }
        }
    }
}

@Composable
private fun CartaoEstrategia(
    titulo: String,
    sub: String,
    plano: PlanoDividas,
    selecionada: Boolean,
    modifier: Modifier = Modifier,
    onClick: () -> Unit,
) {
    val cor = if (selecionada) MaterialTheme.colorScheme.primary else MaterialTheme.gastos.hairline
    Surface(
        modifier = modifier.selectable(selected = selecionada, role = Role.RadioButton, onClick = onClick),
        shape = MaterialTheme.shapes.large,
        color = if (selecionada) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surface,
        border = BorderStroke(if (selecionada) 2.dp else 1.dp, cor),
        shadowElevation = 2.dp,
    ) {
        Column(Modifier.padding(Espaco.m).heightIn(min = 120.dp), verticalArrangement = Arrangement.spacedBy(Espaco.xs)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(titulo, Modifier.weight(1f), style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                if (selecionada) Icon(Icons.Filled.CheckCircle, contentDescription = "Escolhida", tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(18.dp))
            }
            Text(sub, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 2)
            Text(
                if (plano.viavel) plano.quitacaoTotal?.let { mesAnoLongo(it) } ?: "-" else if (plano.semOrcamento) "Falta a parcela" else "Precisa renegociar",
                style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold, maxLines = 1,
            )
            if (plano.viavel) Text("Juros: ${brl(plano.totalJurosCents)}", style = MaterialTheme.typography.bodySmall, maxLines = 1)
        }
    }
}

@Composable
private fun LinhaMes(m: MesPlano, nomes: Map<String, String>) {
    val g = MaterialTheme.gastos
    val pagamentos = m.pagamentos.entries.filter { it.value > 0 }
    CartaoSecao(null) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(mesAnoLongo(m.mes), Modifier.weight(1f), style = MaterialTheme.typography.titleSmall)
            Text("Falta ${brl(m.saldoTotalCents)}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        pagamentos.forEach { (id, v) -> LinhaValor(nomes[id] ?: "Dívida", brl(v)) }
        if (m.jurosCents > 0) LinhaValor("Juros do mês", brl(m.jurosCents))
        m.quitadas.forEach { id ->
            Text(
                "🎉 ${nomes[id] ?: "Uma dívida"} quitada", style = MaterialTheme.typography.labelLarge, color = g.income,
                modifier = Modifier.semantics { contentDescription = "${nomes[id] ?: "Uma dívida"} quitada neste mês" },
            )
        }
    }
}
