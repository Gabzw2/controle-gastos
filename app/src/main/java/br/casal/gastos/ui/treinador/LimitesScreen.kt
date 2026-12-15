package br.casal.gastos.ui.treinador

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.DonutLarge
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import br.casal.gastos.core.CategoryGuesser
import br.casal.gastos.core.treinador.*
import br.casal.gastos.ui.centsToInput
import br.casal.gastos.ui.parseAmountCents
import br.casal.gastos.ui.screens.AppCard
import br.casal.gastos.ui.screens.categoriaIcone
import br.casal.gastos.ui.theme.Espaco

/** Barra dos envelopes vai até 120% do limite, para as marcas de 80% e 100% ficarem visíveis. */
private const val ESCALA = 1.2f

/** Limites por categoria (envelopes): barra com marcas em 80% e 100%, sugestão = média dos 3 últimos meses. */
@Composable
fun LimitesScreen(vm: TreinadorViewModel, onBack: () -> Unit) {
    val limites by vm.limites.collectAsStateWithLifecycle()
    val painel by vm.painel.collectAsStateWithLifecycle()
    val medias by vm.medias.collectAsStateWithLifecycle()
    var editando by rememberSaveable { mutableStateOf<String?>(null) }

    val comLimite = limites.filter { it.limiteCents > 0 }.map { it.categoria }.toSet()
    // categorias de gasto (sem "Dívidas", que é pagamento, e sem "Transferências") + as que já têm limite
    val categorias = (CategoryGuesser.expenseCategories.filter { it != "Transferências" && it != "Dívidas" } + comLimite).distinct()
    val ordenadas = categorias.sortedWith(compareBy<String> { it !in comLimite }.thenByDescending { medias.porCategoria[it] ?: 0L })

    TelaTreinador("Limites por categoria", onBack) {
        if (comLimite.isEmpty()) {
            item(key = "ensina") {
                VazioQueEnsina(
                    Icons.Filled.DonutLarge, "Um envelope para cada categoria",
                    "Escolha quanto pode ir para Mercado, Lazer, Delivery... Eu aviso com carinho em 80% e quando o envelope fechar. " +
                        "A sugestão é a média dos últimos 3 meses.",
                    null, {},
                )
            }
        }
        items(ordenadas.size, key = { ordenadas[it] }) { i ->
            val cat = ordenadas[i]
            val st = painel?.envelopes?.firstOrNull { it.categoria == cat }
            LinhaEnvelope(cat, st, limites.firstOrNull { it.categoria == cat }?.limiteCents ?: 0L, medias.porCategoria[cat] ?: 0L) {
                editando = cat
            }
        }
    }

    editando?.let { cat ->
        val atual = limites.firstOrNull { it.categoria == cat }?.limiteCents ?: 0L
        val media = medias.porCategoria[cat] ?: 0L
        var texto by rememberSaveable(cat) { mutableStateOf(if (atual > 0) centsToInput(atual) else if (media > 0) centsToInput(media) else "") }
        DialogoForm(
            "Limite de $cat", podeSalvar = texto.isBlank() || parseAmountCents(texto) != null,
            onSalvar = { vm.definirLimite(cat, parseAmountCents(texto) ?: 0L); editando = null },
            onFechar = { editando = null },
            extra = if (atual > 0) ({ TextButton(onClick = { vm.definirLimite(cat, 0L); editando = null }) { Text("Tirar limite") } }) else null,
        ) {
            Text(
                if (media > 0) "Nos últimos 3 meses a média foi ${brl(media)} por mês." else "Ainda não tenho média desta categoria.",
                style = MaterialTheme.typography.bodyMedium,
            )
            CampoDinheiro(texto, { texto = it }, "Limite por mês")
        }
    }
}

@Composable
private fun LinhaEnvelope(cat: String, st: EnvelopeStatus?, limite: Long, media: Long, onEditar: () -> Unit) {
    AppCard(Modifier.fillMaxWidth(), onClick = onEditar) {
        Column(Modifier.padding(Espaco.l), verticalArrangement = Arrangement.spacedBy(Espaco.s)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(Espaco.m)) {
                IconeCirculo(categoriaIcone(cat), MaterialTheme.colorScheme.onSurfaceVariant, MaterialTheme.colorScheme.surfaceVariant)
                Column(Modifier.weight(1f)) {
                    Text(cat, style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    Text(
                        when {
                            limite <= 0 -> if (media > 0) "Sem limite · média ${brl(media)}" else "Sem limite"
                            st == null -> "Limite ${brl(limite)}"
                            st.pct >= 100 -> "Envelope fechado este mês · ${brl(st.gastoCents)} de ${brl(limite)}"
                            else -> "${brl(st.gastoCents)} de ${brl(limite)} · ${brl(st.porDiaCents)} por dia"
                        },
                        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                        maxLines = 1, overflow = TextOverflow.Ellipsis,
                    )
                }
                Text(
                    if (limite > 0) pct(st?.pct ?: 0) else "Definir",
                    style = MaterialTheme.typography.labelLarge,
                    color = if (limite > 0) MaterialTheme.colorScheme.onSurface else MaterialTheme.colorScheme.primary,
                    modifier = Modifier.heightIn(min = 24.dp),
                )
            }
            if (limite > 0) {
                val p = st?.pct ?: 0
                BarraProgresso(
                    p / 100f / ESCALA, corNivel(p), marcas = listOf(0.8f / ESCALA, 1f / ESCALA),
                    descricao = "$cat: $p% do limite",
                )
            }
        }
    }
}
