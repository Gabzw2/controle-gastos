package br.casal.gastos.ui.treinador

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CreditCard
import androidx.compose.material.icons.filled.DonutLarge
import androidx.compose.material.icons.filled.EmojiEvents
import androidx.compose.material.icons.filled.Event
import androidx.compose.material.icons.filled.Insights
import androidx.compose.material.icons.filled.LocalFireDepartment
import androidx.compose.material.icons.filled.Savings
import androidx.compose.material.icons.filled.ShoppingCart
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.minimumInteractiveComponentSize
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.onClick
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import br.casal.gastos.core.treinador.*
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.TextoQueCabe
import br.casal.gastos.ui.theme.gastos

/**
 * Primeiro item da lista do Resumo: pode gastar, anel do índice com o nome da faixa, chama da sequência, "Check-in" e
 * atalhos para as seis partes do Planejar. Sem dados: o convite para contar a renda.
 */
@Composable
fun CartaoTreinador(
    p: Painel,
    onAbrir: (String) -> Unit,
    onCheckin: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val g = MaterialTheme.gastos
    val pg = p.podeGastar
    AppCard(modifier.fillMaxWidth()) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.m)) {
            if (pg.estado.name == "SEM_DADOS") {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                    IconeCirculo(Icons.Filled.Insights, MaterialTheme.colorScheme.onPrimaryContainer, MaterialTheme.colorScheme.primaryContainer, 44.dp)
                    Text(
                        "Me conta sua renda e eu calculo quanto dá por dia",
                        Modifier.weight(1f), style = MaterialTheme.typography.titleSmall,
                    )
                }
                Button(
                    onClick = { onAbrir("treinador") }, modifier = Modifier.fillMaxWidth().height(48.dp),
                    shape = MaterialTheme.shapes.medium,
                ) { Text("Começar com o treinador") }
            } else {
                Row(
                    Modifier.fillMaxWidth().clip(MaterialTheme.shapes.medium)
                        .clickable(onClickLabel = "Abrir o Planejar") { onAbrir("treinador") }
                        .padding(Espaco.xs), // o canto arredondado não corta as letras
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(Espaco.m),
                ) {
                    Column(Modifier.weight(1f)) {
                        Text("Pode gastar hoje", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        TextoQueCabe(brl(pg.hojeCents), style = MaterialTheme.typography.displaySmall)
                        Text(
                            when (pg.estado.name) {
                                "ZERADO" -> if (pg.amanhaCents > 0) "Amanhã recomeça com ${brl(pg.amanhaCents)}" else "Mês apertado: o plano mostra o próximo passo"
                                "JUSTO" -> "Com calma" + (if (pg.amanhaCents > 0) " · amanhã ${brl(pg.amanhaCents)}" else "")
                                else -> "Com tranquilidade" + (if (pg.amanhaCents > 0) " · amanhã ${brl(pg.amanhaCents)}" else "")
                            },
                            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                            maxLines = 1, overflow = TextOverflow.Ellipsis,
                        )
                        // a conta usa a renda cadastrada quando os ganhos lançados ainda são menores: diz isso, senão parece erro
                        if (p.rendaMesCents > p.ganhosMesCents) {
                            Text(
                                "Contando com a renda de ${brl(p.rendaMesCents)}",
                                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                    }
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        AnelSaude(p.saude.valor, corFaixa(p.saude.faixa), Modifier.size(64.dp))
                        Text(
                            nomeFaixa(p.saude.faixa), style = MaterialTheme.typography.labelMedium, color = corFaixa(p.saude.faixa),
                            maxLines = 1, softWrap = false,
                        )
                    }
                }
            }
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.s)) {
                Icon(Icons.Filled.LocalFireDepartment, contentDescription = null, tint = g.warn, modifier = Modifier.size(22.dp))
                Text(
                    if (p.sequencia.atual == 1) "1 dia seguido" else "${p.sequencia.atual} dias seguidos",
                    Modifier.weight(1f), style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis,
                )
                if (!p.sequencia.feitoHoje) {
                    OutlinedButton(onClick = onCheckin, modifier = Modifier.heightIn(min = 48.dp), shape = MaterialTheme.shapes.medium) {
                        Text("Check-in", maxLines = 1)
                    }
                } else {
                    Text("Check-in feito ✓", style = MaterialTheme.typography.labelLarge, color = g.income, maxLines = 1)
                }
            }
            Row(Modifier.fillMaxWidth()) {
                val m = Modifier.weight(1f)
                AtalhoMini(Icons.Filled.Event, "Contas fixas", m) { onAbrir("contas") }
                AtalhoMini(Icons.Filled.CreditCard, "Dívidas", m) { onAbrir(if (p.dividas.isEmpty()) "dividas" else "plano") }
                AtalhoMini(Icons.Filled.Savings, "Metas", m) { onAbrir("metas") }
            }
            Row(Modifier.fillMaxWidth()) {
                val m = Modifier.weight(1f)
                AtalhoMini(Icons.Filled.DonutLarge, "Limites", m) { onAbrir("limites") }
                AtalhoMini(Icons.Filled.ShoppingCart, "Quero comprar", m) { onAbrir("desejos") }
                AtalhoMini(Icons.Filled.EmojiEvents, "Conquistas", m, novidade = p.conquistasNovas.isNotEmpty()) { onAbrir("conquistas") }
            }
        }
    }
}

@Composable
private fun AtalhoMini(icone: ImageVector, rotulo: String, modifier: Modifier = Modifier, novidade: Boolean = false, onClick: () -> Unit) {
    Column(
        modifier
            .clip(MaterialTheme.shapes.medium)
            .clickable(role = Role.Button, onClickLabel = "Abrir $rotulo", onClick = onClick)
            .minimumInteractiveComponentSize()
            .padding(horizontal = Espaco.xs, vertical = Espaco.xs)
            .clearAndSetSemantics {
                contentDescription = if (novidade) "$rotulo, novidade" else rotulo
                role = Role.Button
                onClick { onClick(); true }
            },
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Box {
            IconeCirculo(icone, MaterialTheme.colorScheme.onPrimaryContainer, MaterialTheme.colorScheme.primaryContainer, 44.dp)
            if (novidade) {
                Box(
                    Modifier.align(Alignment.TopEnd).size(10.dp).clip(CircleShape).background(MaterialTheme.gastos.warn),
                )
            }
        }
        Spacer(Modifier.height(4.dp))
        Text(rotulo, style = MaterialTheme.typography.labelMedium, maxLines = 2, overflow = TextOverflow.Ellipsis, textAlign = TextAlign.Center)
    }
}

/** Pílula "Pode gastar hoje R$ 28,23" sobre o palco, logo acima do seletor de mês (só no mês corrente). */
@Composable
fun PilulaPodeGastar(p: Painel, onClick: () -> Unit, modifier: Modifier = Modifier) {
    val pg = p.podeGastar
    val texto = when (pg.estado.name) {
        "SEM_DADOS" -> "Quanto dá por dia? Toque aqui"
        "ZERADO" -> if (pg.amanhaCents > 0) "Amanhã: ${brl(pg.amanhaCents)}" else "Ver o plano do mês"
        else -> "Pode gastar hoje ${brl(pg.hojeCents)}"
    }
    Row(
        modifier
            .clip(CircleShape)
            .background(Color(0xB30B1514))
            .clickable(role = Role.Button, onClickLabel = "Abrir o treinador", onClick = onClick)
            .heightIn(min = 40.dp)
            .padding(horizontal = 14.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(Icons.Filled.Insights, contentDescription = null, tint = Color.White, modifier = Modifier.size(16.dp))
        Spacer(Modifier.width(6.dp))
        Text(texto, color = Color.White, style = MaterialTheme.typography.labelLarge, maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis)
    }
}
