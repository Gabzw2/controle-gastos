package br.casal.gastos.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.foundation.clickable
import br.casal.gastos.mascot.MascotCatalog
import br.casal.gastos.mascot.MascotMood
import br.casal.gastos.mascot.MascotSkin
import br.casal.gastos.mascot.MascotView
import br.casal.gastos.ui.rememberContainer

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MascotScreen(onBack: () -> Unit) {
    val context = LocalContext.current
    val prefs = rememberContainer().prefs
    val catalog = remember { MascotCatalog.load(context) }

    var savedFile by remember { mutableStateOf(MascotCatalog.resolve(catalog, prefs.mascotFile)?.arquivo) }
    var previewFile by remember { mutableStateOf(savedFile) }
    var speciesId by remember {
        mutableStateOf(
            MascotCatalog.findSpecies(catalog, previewFile)?.id ?: catalog.firstOrNull()?.id,
        )
    }

    val species = catalog.firstOrNull { it.id == speciesId }
    val previewSkin = MascotCatalog.findSkin(catalog, previewFile)

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Mascote") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Voltar")
                    }
                },
            )
        },
    ) { padding ->
        if (catalog.isEmpty()) {
            Column(Modifier.padding(padding).padding(24.dp)) {
                Text("Nenhum mascote encontrado.", style = MaterialTheme.typography.bodyLarge)
            }
            return@Scaffold
        }
        Column(
            modifier = Modifier
                .padding(padding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Card(Modifier.fillMaxWidth()) {
                Column(
                    Modifier.fillMaxWidth().padding(16.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    MascotView(
                        file = previewFile,
                        fallbackEmoji = MascotCatalog.emojiFor(species?.id),
                        modifier = Modifier.fillMaxWidth().height(260.dp),
                        mood = MascotMood.HAPPY,
                    )
                    Text(
                        "Toque para pular · arraste para girar",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Text(
                        previewSkin?.nome ?: "Sem mascote",
                        style = MaterialTheme.typography.titleLarge,
                        fontWeight = FontWeight.Bold,
                    )
                    if (previewSkin != null) {
                        Text(
                            previewSkin.descricao,
                            style = MaterialTheme.typography.bodyMedium,
                            textAlign = TextAlign.Center,
                        )
                        Text(
                            "Personalidade: ${previewSkin.personalidade.ifBlank { "padrão" }}",
                            style = MaterialTheme.typography.labelMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }

            Row(
                modifier = Modifier.horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                catalog.forEach { sp ->
                    FilterChip(
                        selected = sp.id == speciesId,
                        onClick = { speciesId = sp.id },
                        label = { Text("${MascotCatalog.emojiFor(sp.id)} ${sp.nome}") },
                    )
                }
            }

            species?.skins?.chunked(3)?.forEach { rowSkins ->
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    rowSkins.forEach { skin ->
                        SkinCell(
                            skin = skin,
                            selected = skin.arquivo == previewFile,
                            current = skin.arquivo == savedFile,
                            onClick = { previewFile = skin.arquivo },
                            modifier = Modifier.weight(1f),
                        )
                    }
                    repeat(3 - rowSkins.size) { Spacer(Modifier.weight(1f)) }
                }
            }

            val canChoose = previewFile != null && previewFile != savedFile
            Button(
                onClick = {
                    previewFile?.let {
                        prefs.mascotFile = it
                        savedFile = it
                    }
                },
                enabled = canChoose,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text(if (canChoose || previewFile == null) "Escolher este mascote" else "Este é o seu mascote")
            }
        }
    }
}

@Composable
private fun SkinCell(
    skin: MascotSkin,
    selected: Boolean,
    current: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
) {
    val hue = ((skin.id.hashCode() and 0x7fffffff) % 360).toFloat()
    val color = Color.hsv(hue, 0.45f, 0.85f)
    Card(
        modifier = modifier.clickable(onClick = onClick),
        border = if (selected) BorderStroke(2.dp, MaterialTheme.colorScheme.primary) else null,
    ) {
        Column(
            Modifier.fillMaxWidth().padding(8.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            Box(
                modifier = Modifier.size(48.dp).clip(CircleShape).background(color),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    skin.nome.take(1).uppercase(),
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = Color.White,
                )
            }
            Text(
                skin.nome,
                style = MaterialTheme.typography.labelMedium,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                textAlign = TextAlign.Center,
            )
            if (current) {
                Text("atual", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.primary)
            }
        }
    }
}
