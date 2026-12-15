package br.casal.gastos.ui.treinador

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.EmojiEvents
import androidx.compose.material.icons.outlined.EmojiEvents as TrofeuVazio
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.treinador.*
import br.casal.gastos.ui.formatBR
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.theme.Espaco
import br.casal.gastos.ui.theme.gastos
import java.time.Instant
import java.time.ZoneId

/**
 * Conquistas: grade com as ganhas (data) e as que faltam ("como ganhar"). Decisão do produto: medalha NÃO trava nada que
 * já é livre (skins e estações seguem liberadas); a conquista dá a comemoração e a medalha.
 */
@Composable
fun ConquistasScreen(vm: TreinadorViewModel, onBack: () -> Unit) {
    val painel by vm.painel.collectAsStateWithLifecycle()
    val db by vm.conquistasDb.collectAsStateWithLifecycle()
    LaunchedEffect(Unit) { vm.marcarConquistasVistas() }

    val ganhas = (painel?.conquistas ?: emptySet()) + db.map { it.codigo }
    val quando = db.associate { it.codigo to it.desbloqueadaEmMillis }
    val todas = Conquista.entries.sortedBy { if (it.name in ganhas) 0 else 1 }

    TelaTreinador("Conquistas", onBack) {
        item(key = "resumo") {
            CartaoSecao(null) {
                Text(
                    "${todas.count { it.name in ganhas }} de ${todas.size} medalhas",
                    style = MaterialTheme.typography.titleMedium,
                )
                BarraProgresso(
                    if (todas.isEmpty()) 0f else todas.count { it.name in ganhas }.toFloat() / todas.size,
                    MaterialTheme.gastos.warn,
                )
                Text(
                    "Cada passo conta: aparecer, esperar 24 h, pagar uma parcela. Nenhuma medalha trava nada do app.",
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        val linhas = todas.chunked(2)
        items(linhas.size, key = { "l-" + linhas[it].first().name }) { i ->
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                linhas[i].forEach { c ->
                    Medalha(c, ganha = c.name in ganhas, quando = quando[c.name], modifier = Modifier.weight(1f))
                }
                if (linhas[i].size == 1) Spacer(Modifier.weight(1f))
            }
        }
    }
}

@Composable
private fun Medalha(c: Conquista, ganha: Boolean, quando: Long?, modifier: Modifier = Modifier) {
    val g = MaterialTheme.gastos
    val data = quando?.let { Instant.ofEpochMilli(it).atZone(ZoneId.systemDefault()).toLocalDate().formatBR() }
    AppCard(modifier.clearAndSetSemantics {
        contentDescription = if (ganha) "${c.titulo}: conquistada" + (data?.let { " em $it" } ?: "") else "${c.titulo}: ${c.comoGanhar}"
    }) {
        Column(
            Modifier.fillMaxWidth().heightIn(min = 150.dp).padding(Espaco.m),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(Espaco.s),
        ) {
            if (ganha) IconeCirculo(Icons.Filled.EmojiEvents, g.onWarn, g.warn, 48.dp)
            else IconeCirculo(Icons.Outlined.TrofeuVazio, MaterialTheme.colorScheme.onSurfaceVariant, MaterialTheme.colorScheme.surfaceVariant, 48.dp)
            Text(
                c.titulo, style = MaterialTheme.typography.titleSmall, textAlign = TextAlign.Center,
                maxLines = 2, overflow = TextOverflow.Ellipsis,
            )
            Text(
                if (ganha) (data?.let { "Conquistada em $it" } ?: "Conquistada") else c.comoGanhar,
                style = MaterialTheme.typography.bodySmall, textAlign = TextAlign.Center,
                color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 3, overflow = TextOverflow.Ellipsis,
            )
        }
    }
}
