package br.casal.gastos.ui.screens

import android.app.ActivityManager
import android.content.ComponentCallbacks2
import android.content.Context
import android.content.res.Configuration
import android.graphics.BitmapFactory
import android.util.LruCache
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.runtime.produceState
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import br.casal.gastos.mascot.PuppetPaths
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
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
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.foundation.clickable
import br.casal.gastos.cenario.MundoCena
import br.casal.gastos.cenario.MascotBackgroundView
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.RotinaCenario
import br.casal.gastos.core.cenario.RotinaUsuario
import br.casal.gastos.core.cenario.Estacao
import java.time.LocalDate
import java.time.LocalDateTime
import br.casal.gastos.mascot.AuraCor
import br.casal.gastos.mascot.AuraTipo
import br.casal.gastos.mascot.MascotAura
import br.casal.gastos.mascot.MascotCatalog
import br.casal.gastos.mascot.MascotClipNames
import br.casal.gastos.mascot.MascotController
import br.casal.gastos.mascot.MascotMonth
import br.casal.gastos.mascot.MascotMood
import br.casal.gastos.mascot.MascotSkin
import br.casal.gastos.mascot.MascotTips
import br.casal.gastos.mascot.MascotView
import br.casal.gastos.mascot.rememberReducedMotion
import br.casal.gastos.ui.rememberContainer

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MascotScreen(onBack: () -> Unit, onOpenRotina: () -> Unit = {}) {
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

    val controller = remember { MascotController() }
    val reduced = rememberReducedMotion()
    // "Falar": o mascote diz uma frase no tom da personalidade da skin (balão digitando + lip-sync)
    var speech by remember { mutableStateOf<String?>(null) }
    var speechCount by remember { mutableIntStateOf(0) }

    // aura: sem escolha salva, vale o padrão da skin (Dragão Negro = dracônica ciano); mexer no seletor fixa a escolha
    var auraTouched by remember { mutableStateOf(prefs.mascotAura != null) }
    var savedAura by remember { mutableStateOf(MascotCatalog.auraFor(catalog, savedFile, prefs.mascotAura)) }
    var touchedAura by remember { mutableStateOf(savedAura) }
    val previewAura = if (auraTouched) touchedAura else MascotCatalog.defaultAuraFor(catalog, previewFile)

    // cenário: null = Automático (rotina por horário); preferência salva em UserPrefs
    var ambienteManual by remember { mutableStateOf(RotinaCenario.decodificar(prefs.mascotAmbiente)) }
    val mundo = remember { MundoCena() }
    val agora = LocalDateTime.now()
    val rotinaUsuario = remember { RotinaUsuario.desserializar(prefs.mascotRotina) ?: RotinaUsuario.PADRAO }
    val ambiente = ambienteManual ?: rotinaUsuario.ambienteEm(agora)
    val periodoDia = RotinaCenario.periodo(agora)
    // estação: null = Automático (pela data, hemisfério sul; Festas 1/12-6/1); "Padrão" desliga a sazonalidade
    var estacaoManual by remember { mutableStateOf(Estacao.decodificar(prefs.mascotEstacao)) }
    val estacao = Estacao.efetiva(estacaoManual, LocalDate.now())

    val species = catalog.firstOrNull { it.id == speciesId }
    val previewSkin = MascotCatalog.findSkin(catalog, previewFile)
    // cada skin tem o seu cenário ("<especie>_<skin>"); trocar de skin troca o mundo, o ambiente e a estação continuam
    val tema = MascotCatalog.temaFor(catalog, previewFile)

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
                    Box(Modifier.fillMaxWidth().aspectRatio(1f).clip(MaterialTheme.shapes.medium)) {
                        MascotBackgroundView(ambiente, periodoDia, tema, Modifier.matchParentSize(), mundo = mundo, estacao = estacao)
                        MascotView(
                            file = previewFile,
                            fallbackEmoji = MascotCatalog.emojiFor(species?.id),
                            modifier = Modifier.fillMaxSize(),
                            mood = MascotMood.HAPPY,
                            aura = previewAura,
                            controller = controller,
                            ambiente = ambiente,
                            periodo = periodoDia,
                            tema = tema,
                            mundo = mundo,
                            estacao = estacao,
                        )
                        MascotBackgroundView(ambiente, periodoDia, tema, Modifier.matchParentSize(), frente = true, mundo = mundo, estacao = estacao)
                    }
                    Row(
                        modifier = Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        FilterChip(
                            selected = ambienteManual == null,
                            onClick = { ambienteManual = null; prefs.mascotAmbiente = RotinaCenario.codificar(null) },
                            label = { Text("Automático") },
                        )
                        Ambiente.entries.forEach { amb ->
                            FilterChip(
                                selected = ambienteManual == amb,
                                onClick = { ambienteManual = amb; prefs.mascotAmbiente = RotinaCenario.codificar(amb) },
                                label = { Text(amb.rotulo) },
                            )
                        }
                    }
                    androidx.compose.material3.TextButton(onClick = onOpenRotina) {
                        Text("Minha rotina — definir horários do cenário")
                    }
                    Row(
                        modifier = Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        FilterChip(
                            selected = estacaoManual == null,
                            onClick = { estacaoManual = null; prefs.mascotEstacao = Estacao.codificar(null) },
                            label = { Text("Automático") },
                        )
                        Estacao.entries.forEach { est ->
                            FilterChip(
                                selected = estacaoManual == est,
                                onClick = { estacaoManual = est; prefs.mascotEstacao = Estacao.codificar(est) },
                                label = { Text(if (est == Estacao.PADRAO) "Padrão (sem sazonalidade)" else est.rotulo) },
                            )
                        }
                    }
                    Text(
                        "Toque para animar · Andar${if (previewSkin?.voa == true) " e Voar" else ""} levam o mascote pelo mundo",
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

            AnimationTestSection(
                controller = controller,
                onSpeak = {
                    speechCount++
                    speech = MascotTips.tip(previewSkin?.personalidade, SAMPLE_MONTH, speechCount * 7 + 3)
                },
            )
            speech?.let { text ->
                SpeechBubble(
                    text = text,
                    reducedMotion = reduced,
                    onClick = {},
                    modifier = Modifier.fillMaxWidth(),
                    talk = controller.talk,
                    replayKey = speechCount,
                )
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

            AuraSection(
                aura = previewAura,
                savedAura = savedAura,
                onChange = { touchedAura = it; auraTouched = true },
            )

            val fileChanged = previewFile != null && previewFile != savedFile
            val canChoose = fileChanged || previewAura != savedAura
            Button(
                onClick = {
                    previewFile?.let {
                        prefs.mascotFile = it
                        savedFile = it
                    }
                    prefs.mascotAuraValue = previewAura
                    savedAura = previewAura
                },
                enabled = canChoose,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Text(if (canChoose || previewFile == null) "Escolher este mascote e aura" else "Este é o seu mascote")
            }
        }
    }
}

/** Números de exemplo para o mascote ter o que falar na tela de teste. */
private val SAMPLE_MONTH = MascotMonth(
    incomeCents = 520_000L,
    expenseCents = 318_500L,
    topCategory = "Mercado",
    topCategoryCents = 92_000L,
    pendingCount = 0,
)

/** "Testar animação": um chip por clipe do sprite (desativado se o mascote atual não tem o clipe) e o botão "Falar". */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun AnimationTestSection(controller: MascotController, onSpeak: () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
            Text("Testar animação", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            Button(onClick = onSpeak) { Text("Falar") }
        }
        if (controller.loaded && controller.clipNames.isEmpty()) {
            Text(
                "Este mascote ainda não tem animações.",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        Row(
            modifier = Modifier.horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            // só os estados da skin (sem Voar para quem não voa); enquanto carrega, todos desativados
            MascotClipNames.ALL_PUPPET.filter { !controller.loaded || it in controller.clipNames }.forEach { name ->
                FilterChip(
                    selected = false,
                    enabled = controller.loaded && name in controller.clipNames,
                    onClick = { controller.playClip(name) },
                    label = { Text(MascotClipNames.label(name)) },
                )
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
    Card(
        modifier = modifier.clickable(onClick = onClick),
        border = if (selected) BorderStroke(2.dp, MaterialTheme.colorScheme.primary) else null,
    ) {
        Column(
            Modifier.fillMaxWidth().padding(8.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(4.dp),
        ) {
            SkinThumb(skin)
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

/** Seção "Aura": tipos em chips (com emoji) e grade de bolinhas de cor; a pré-visualização do topo reflete na hora. */
@Composable
private fun AuraSection(
    aura: MascotAura,
    savedAura: MascotAura,
    onChange: (MascotAura) -> Unit,
) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Aura", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
        Text(
            if (aura.isNone) "Sem aura" else "${aura.tipo.rotulo} · ${aura.cor.rotulo}" +
                if (aura == savedAura) " (atual)" else "",
            style = MaterialTheme.typography.labelMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Row(
            modifier = Modifier.horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            AuraTipo.entries.forEach { tipo ->
                FilterChip(
                    selected = tipo == aura.tipo,
                    onClick = { onChange(aura.copy(tipo = tipo)) },
                    label = { Text("${tipo.emoji} ${tipo.rotulo}") },
                )
            }
        }
        val enabled = !aura.isNone
        AuraCor.entries.chunked(5).forEach { rowCores ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                rowCores.forEach { cor ->
                    Box(Modifier.weight(1f), contentAlignment = Alignment.Center) {
                        AuraSwatch(
                            cor = cor,
                            selected = enabled && cor == aura.cor,
                            enabled = enabled,
                            onClick = {
                                // escolher uma cor com "Nenhuma" ativa a aura padrão (Luz)
                                val tipo = if (aura.isNone) MascotAura.DEFAULT.tipo else aura.tipo
                                onChange(MascotAura(tipo, cor))
                            },
                        )
                    }
                }
                repeat(5 - rowCores.size) { Spacer(Modifier.weight(1f)) }
            }
        }
    }
}

/** Bolinha de cor da aura; o Arco-íris é um gradiente circular. */
@Composable
private fun AuraSwatch(cor: AuraCor, selected: Boolean, enabled: Boolean, onClick: () -> Unit) {
    val fill = if (cor.rainbow) {
        Brush.sweepGradient(AuraCor.SWATCH_RAINBOW.map { Color(it) })
    } else {
        Brush.linearGradient(listOf(Color(cor.glow), Color(cor.main)))
    }
    val outline = MaterialTheme.colorScheme.outlineVariant
    Box(
        modifier = Modifier
            .size(44.dp)
            .alpha(if (enabled) 1f else 0.45f)
            .clip(CircleShape)
            .background(fill, CircleShape)
            .border(
                width = if (selected) 3.dp else 1.dp,
                color = if (selected) MaterialTheme.colorScheme.primary else outline,
                shape = CircleShape,
            )
            .semantics { contentDescription = "Cor ${cor.rotulo}" }
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center,
    ) {
        if (selected) {
            Text(
                "✓",
                style = MaterialTheme.typography.titleMedium,
                fontWeight = FontWeight.Bold,
                color = if (cor == AuraCor.BRANCO || cor == AuraCor.PRATA || cor == AuraCor.AMARELO) Color(0xFF263238) else Color.White,
            )
        }
    }
}

/** Lado da miniatura da skin no seletor, em dp. */
private const val MINIATURA_DP = 64

/**
 * Cache LRU (por bytes) das miniaturas do seletor: rolar a lista não decodifica o PNG de novo. Pequeno (≈ 1/64 do
 * `memoryClass`, entre 2 e 6 MB) e esvaziado em onTrimMemory (app em segundo plano) / onLowMemory.
 */
private object MiniaturasSkin {
    private var lru: LruCache<String, ImageBitmap>? = null

    @Synchronized
    fun cache(app: Context): LruCache<String, ImageBitmap> {
        lru?.let { return it }
        val am = app.getSystemService(Context.ACTIVITY_SERVICE) as? ActivityManager
        val bytes = ((am?.memoryClass ?: 64) * 1024L * 1024L / 64L).coerceIn(2L * 1024 * 1024, 6L * 1024 * 1024).toInt()
        val c = object : LruCache<String, ImageBitmap>(bytes) {
            override fun sizeOf(key: String, value: ImageBitmap): Int = value.width * value.height * 4
        }
        app.registerComponentCallbacks(object : ComponentCallbacks2 {
            override fun onTrimMemory(level: Int) {
                if (level >= ComponentCallbacks2.TRIM_MEMORY_UI_HIDDEN) c.evictAll()
            }
            override fun onLowMemory() = c.evictAll()
            override fun onConfigurationChanged(newConfig: Configuration) {}
        })
        lru = c
        return c
    }

    /** Decodifica [caminho] já reduzido (potência de 2) para ficar com pelo menos [alvoPx] de lado; fora da thread principal. */
    fun carregar(app: Context, caminho: String, alvoPx: Int): ImageBitmap? {
        val c = cache(app)
        val chave = "$caminho@$alvoPx"
        c.get(chave)?.let { return it }
        val limites = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        app.assets.open(caminho).use { BitmapFactory.decodeStream(it, null, limites) }
        var amostra = 1
        val lado = minOf(limites.outWidth, limites.outHeight)
        while (lado > 0 && lado / (amostra * 2) >= alvoPx) amostra *= 2
        val opts = BitmapFactory.Options().apply { inSampleSize = amostra }
        val bmp = app.assets.open(caminho).use { BitmapFactory.decodeStream(it, null, opts) }?.asImageBitmap() ?: return null
        c.put(chave, bmp)
        return bmp
    }
}

/** Miniatura da skin: o PNG do puppet (mascotes/sprites/<especie>/<skin>.png), decodificado já no tamanho da miniatura, em segundo plano, com cache. */
@Composable
private fun SkinThumb(skin: MascotSkin) {
    val context = LocalContext.current
    val alvoPx = (MINIATURA_DP * LocalDensity.current.density).toInt().coerceAtLeast(1)
    val bmp by produceState<ImageBitmap?>(null, skin.sprites, alvoPx) {
        value = withContext(Dispatchers.IO) {
            runCatching {
                val ps = PuppetPaths.speciesAndSkin(skin.sprites) ?: return@runCatching null
                MiniaturasSkin.carregar(context.applicationContext, PuppetPaths.body(ps.first, ps.second), alvoPx)
            }.getOrNull()
        }
    }
    Box(Modifier.size(MINIATURA_DP.dp), contentAlignment = Alignment.Center) {
        val b = bmp
        if (b != null) {
            Image(b, contentDescription = skin.nome, modifier = Modifier.fillMaxSize(), filterQuality = FilterQuality.None)
        } else {
            Text(MascotCatalog.emojiFor(PuppetPaths.speciesAndSkin(skin.sprites)?.first), style = MaterialTheme.typography.headlineMedium)
        }
    }
}
