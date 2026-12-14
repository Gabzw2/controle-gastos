package br.casal.gastos.cenario

import androidx.compose.ui.graphics.Color
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.PuppetPlacement

/*
 * Dados dos MUNDOS HD-2D por TEMA (sem Android: roda no harness JVM). Tema = "<especie>_<skin>" ([temaDe]); o piloto é
 * "dragao_negro" (escrito à mão aqui); os demais vêm de CenarioTemas.kt, GERADO por tools/cenarios2d/gerar_kotlin.py a partir
 * de tools/cenarios2d/meta/<tema>.json (luzes, fontes de luz, emissores e elementos vivos de cada ambiente).
 *
 * Cada ambiente é um mundo de [Mundo.LARGURA] x [Mundo.ALTURA] px de arte, em 5 camadas WebP (assets/cenarios2d/<tema>/<amb>/):
 * longe (512 px de largura, fator 0.25), fundo (768, 0.6), chao (1024, 1.0), meio (1024, 1.0), frente (1280, 1.35); todas com
 * altura 448. A câmera ([CameraCena]) mostra uma janela de [Mundo.JANELA] x [Mundo.JANELA] px; a camada de fator f é
 * desenhada deslocada de -camera.x * f na horizontal (longe também sobe 0.5 * camera.y; as outras, 1.0 * camera.y).
 * Os números das luzes/emissores do piloto estão em tools/cenarios2d/amb_*.py; os dos outros temas, nos temas/<tema>.py.
 * Ordem de desenho: longe -> [estação: fundo] -> fundo -> chao -> meio -> [mascote] -> [estação: frente] -> frente.
 */

/** Duração (s) do ciclo do cenário no app: tudo (balanço, nuvens, runas...) fecha em loop nesse tempo. */
const val CENARIO_CICLO_S = 24f

/** Geometria do mundo (px de arte). */
object Mundo {
    const val LARGURA = 1024f
    const val ALTURA = 448f
    /** Linha dos pés do dragão no chão. */
    const val Y_CHAO = 392f
    /** Faixa andável (x dos pés). */
    const val X_MIN = 96f
    const val X_MAX = 928f
    /** Teto de voo: os pés (com a elevação do voo) chegam até este y. */
    const val Y_VOO_MIN = 150f
    /** Lado (px) da janela quadrada da câmera. */
    const val JANELA = 320f
    /** Centro da faixa andável. */
    const val X_CENTRO = (X_MIN + X_MAX) / 2f
}

/** Geometria das camadas e do dragão no mundo. */
object CenarioGeom {
    const val ARTE = Mundo.JANELA

    /** Largura (px) de cada camada WebP (a altura é sempre [Mundo.ALTURA]). */
    const val W_LONGE = 512
    const val W_FUNDO = 768
    const val W_CHAO = 1024
    const val W_MEIO = 1024
    const val W_FRENTE = 1280

    /** Fatores de paralaxe horizontal por camada (x_tela = x_camada - camera.x * fator). */
    const val F_LONGE = 0.25f
    const val F_FUNDO = 0.6f
    const val F_CHAO = 1f
    const val F_MEIO = 1f
    const val F_FRENTE = 1.35f

    /** Fator vertical: longe sobe/desce devagar; as demais acompanham a câmera 1:1 (a frente nunca passa de 1). */
    fun fatorY(fx: Float): Float = if (fx < 0.5f) 0.5f else 1f

    /** Lado do quadrado do sprite 320x320 do mascote em px de arte do MUNDO: o dragão (303 x 266 px) fica com ~167 x 146. */
    const val LADO_SPRITE = 176f

    /** px de arte do mundo por px de arte do sprite. */
    const val ESCALA_SPRITE = LADO_SPRITE / 320f

    /** Tamanho sugerido do quadrado do sprite no ponto (pés) em um viewport w x h em px (modo "cobrir"). */
    fun escala(w: Float, h: Float): Float = maxOf(w, h) / ARTE

    /** Onde o puppet pisa na JANELA da câmera: pés em (pesX - camera.x, Y_CHAO - altitude... - camera.y). Aloca 1 objeto. */
    fun placement(camera: CameraCena, pesX: Float): PuppetPlacement =
        PuppetPlacement(ARTE, pesX - camera.x, Mundo.Y_CHAO - camera.y, LADO_SPRITE)

    /** Posição fixa (câmera parada no começo, dragão no meio da janela): para telas sem câmera. */
    val PUPPET = PuppetPlacement(ARTE, 160f, 280f, 230f)
}

enum class Plano(val fator: Float) { LONGE(CenarioGeom.F_LONGE), FUNDO(CenarioGeom.F_FUNDO), MEIO(CenarioGeom.F_MEIO) }

/** CHAMA_COR = como CHAMA, mas a língua de fogo usa a [LuzCenario.cor] (fogo azul, roxo, verde...). */
enum class TipoLuz { CHAMA, PULSO, BRASA, SOL, CHAMA_COR }

/** Luz fixa do cenário (coordenadas da CAMADA [plano]): brilho aditivo (e chama desenhada, se [tipo] = CHAMA) que pulsa/oscila. */
data class LuzCenario(
    val x: Float,
    val y: Float,
    val raio: Float,
    val cor: Color,
    val forca: Float,
    val tipo: TipoLuz,
    val plano: Plano = Plano.MEIO,
)

enum class TipoParticula { RUNA, BRILHO, NUVEM, VENTO, FOLHA, BRASA, FAISCA, VAGALUME, VAPOR }

/**
 * Emissor de partículas: [n] partículas numa região (x0..x1, y0..y1) em coordenadas da camada [plano] (padrão: o MUNDO,
 * já que MEIO tem fator 1). [frente] = desenha por cima do mascote. [periodo] = duração típica (s) de uma partícula.
 */
data class Emissor(
    val tipo: TipoParticula,
    val n: Int,
    val x0: Float,
    val y0: Float,
    val x1: Float,
    val y1: Float,
    val cor: Color,
    val cor2: Color = cor,
    val tam: Float = 1f,
    val periodo: Float = 6f,
    val frente: Boolean = false,
    val alfa: Float = 1f,
    val plano: Plano = Plano.MEIO,
)

/**
 * Fonte de luz que influencia o DRAGÃO conforme a posição dele (ver [luzCena]): [x],[y] na camada [plano]; [prof] = quão
 * atrás do palco ela está (px, para a direção da sombra: janela/lareira na parede ~ 70, braseiro no palco ~ 25);
 * [raio] = alcance (px do mundo) onde a influência cai a ~0; [forca] 0..1; [tremor] 0 = estável (janela, sol), 1 = fogo;
 * [solar] = some à noite (sol/lua) em vez de ficar (fogo/cristal).
 */
data class FonteLuz(
    val x: Float,
    val y: Float,
    val cor: Color,
    val forca: Float,
    val raio: Float,
    val prof: Float = 60f,
    val tremor: Float = 0.5f,
    val solar: Boolean = false,
    val plano: Plano = Plano.MEIO,
) {
    /** x no MUNDO dado o x da câmera (as camadas lentas deslizam sob a câmera). */
    fun xMundo(camX: Float): Float = x + (1f - plano.fator) * camX
}

/**
 * Elemento VIVO desenhado em código (ver CenarioVivoGenerico.kt), por tema. Coordenadas na camada de [plano]
 * (ou em px da JANELA 0..320 se [frente]). Significado de [a]/[b] por tipo:
 *  CHAMA: a = altura, b = largura (cor = fora, cor2 = miolo) | COLUNA: sobe de (x,y): a = altura, b = deriva (px), n bolhas
 *  CRISTAL (brilhos em estrela), ESTRELAS (pontos que piscam), NEVE (cai), SOBE (sobe: cinzas, bolhas, pólen): região x..x+a, y..y+b, n
 *  COMETA: risca de (x,y) a (x+a, y+b) a cada [periodo] s | NUVENS: bancos na faixa y..y+b, a = largura média, n nuvens
 *  PASSAROS: n aves na faixa y..y+b, a = tamanho | FEIXE: luz que desce de (x,y) por b px abrindo a px, n poeiras.
 */
enum class TipoVivo { CHAMA, COLUNA, CRISTAL, ESTRELAS, COMETA, NUVENS, PASSAROS, FEIXE, NEVE, SOBE }

data class Vivo(
    val tipo: TipoVivo,
    val plano: Plano,
    val x: Float,
    val y: Float,
    val a: Float,
    val b: Float,
    val cor: Color,
    val cor2: Color = cor,
    val n: Int = 1,
    val alfa: Float = 1f,
    val seed: Int = 1,
    val periodo: Float = 6f,
    /** true = coordenadas da JANELA (por cima do mascote), ignora [plano]. */
    val frente: Boolean = false,
    /** true = mistura aditiva (brilho) em vez de fumaça opaca. */
    val plus: Boolean = false,
)

/** Tema padrão = o piloto. */
const val TEMA_PADRAO = "dragao_negro"

/** Id do tema de uma skin: "<especie>_<skin>" (ex.: dragao + fogo = "dragao_fogo"). */
fun temaDe(especie: String, skin: String): String = "${especie}_$skin"

data class CenarioDef(
    val ambiente: Ambiente,
    /** Pasta em assets com longe/fundo/chao/meio/frente.webp (ou .png). */
    val pasta: String,
    /** Cor de reserva (céu, chão) quando o WebP não carregou. */
    val reservaTopo: Color,
    val reservaBase: Color,
    val luzes: List<LuzCenario>,
    val emissores: List<Emissor>,
    val fontes: List<FonteLuz>,
    /** Tema ("<especie>_<skin>") a que este cenário pertence. */
    val tema: String = TEMA_PADRAO,
    /** Elementos vivos genéricos do tema (o piloto usa ganchos próprios em CenarioVivo.kt e deixa vazio). */
    val vivos: List<Vivo> = emptyList(),
    /** Cor da luz principal do ambiente (para o rim/tinta do mascote) e cor da sombra projetada. */
    val corLuz: Color = Color.White,
    val corSombra: Color = Color(0xFF101830),
    /** Cores dominantes do tema (para UI/miniaturas). */
    val paleta: List<Color> = emptyList(),
)

/** Tom aplicado por período do dia (as artes são as mesmas): multiplica as camadas e reforça as luzes. */
data class TintaPeriodo(val multiplica: Color, val luzK: Float)

object CenarioCatalogo {
    private const val RAIZ = "cenarios2d"
    private const val PASTA_NEGRO = "$RAIZ/$TEMA_PADRAO"

    fun tinta(p: PeriodoDia): TintaPeriodo = when (p) {
        PeriodoDia.MANHA -> TintaPeriodo(Color(0xFFFFF4E0), 0.8f)
        PeriodoDia.TARDE -> TintaPeriodo(Color(0xFFFFE0B8), 1.0f)
        PeriodoDia.NOITE -> TintaPeriodo(Color(0xFF7F90D6), 1.55f)
    }

    /** Atalho da API antiga: o cenário do tema "dragao_negro". */
    fun def(a: Ambiente): CenarioDef = negro(a)

    /** Cenário do [tema] no [ambiente]; tema sem dados (ainda não gerado) cai no "dragao_negro". */
    fun def(tema: String, a: Ambiente): CenarioDef = if (tema == TEMA_PADRAO) negro(a) else CenarioTemas.def(tema, a) ?: negro(a)

    /** true se o tema tem cenário próprio (o piloto ou um gerado). */
    fun temaDisponivel(tema: String): Boolean = tema == TEMA_PADRAO || tema in CenarioTemas.ids

    /** O próprio [tema] se existir; senão [TEMA_PADRAO]. */
    fun resolverTema(tema: String): String = if (temaDisponivel(tema)) tema else TEMA_PADRAO

    /** Todos os temas com cenário próprio. */
    fun temas(): List<String> = listOf(TEMA_PADRAO) + CenarioTemas.ids.sorted()

    private fun negro(a: Ambiente): CenarioDef = when (a) {
        Ambiente.TRABALHO -> TRABALHO
        Ambiente.LAZER -> LAZER
        Ambiente.CASA -> CASA
        Ambiente.COMER -> COMER
    }

    private val CIANO = Color(0xFF6FE8FF)
    private val OURO = Color(0xFFFFD878)
    private val QUENTE = Color(0xFFFFA050)
    private val F = Plano.FUNDO

    // ------------------------------------------------------------------------------------------------ TRABALHO
    // fundo: 4 baias de 192 px (janela em x0+120..184, arandela em x0+107, lustres em 96 e 480); meio: props (x do mundo)
    private val TRABALHO = CenarioDef(
        ambiente = Ambiente.TRABALHO,
        pasta = "$PASTA_NEGRO/trabalho",
        reservaTopo = Color(0xFF10152E),
        reservaBase = Color(0xFF2C3158),
        luzes = buildList {
            for (k in 0 until 4) {
                add(LuzCenario(k * 192f + 107f, 188f, 36f, QUENTE, 0.55f, TipoLuz.CHAMA, F))
                add(LuzCenario(k * 192f + 152f, 268f, 40f, CIANO, 0.5f, TipoLuz.PULSO, F))
            }
            for (lx in floatArrayOf(96f, 480f)) for (d in floatArrayOf(-12f, 12f)) add(LuzCenario(lx + d, 30f, 20f, QUENTE, 0.45f, TipoLuz.CHAMA, F))
            for (d in floatArrayOf(-9f, 0f, 9f)) add(LuzCenario(46f + d, 266f, 24f, QUENTE, 0.5f, TipoLuz.CHAMA))
            for (d in floatArrayOf(-9f, 0f, 9f)) add(LuzCenario(960f + d, 106f, 24f, QUENTE, 0.5f, TipoLuz.CHAMA))
            add(LuzCenario(190f, 300f, 48f, CIANO, 0.55f, TipoLuz.PULSO))
            add(LuzCenario(340f, 316f, 46f, CIANO, 0.6f, TipoLuz.PULSO))
            add(LuzCenario(450f, 324f, 56f, CIANO, 0.75f, TipoLuz.PULSO))
            add(LuzCenario(620f, 304f, 44f, CIANO, 0.7f, TipoLuz.PULSO))
            add(LuzCenario(512f, 384f, 260f, CIANO, 0.10f, TipoLuz.PULSO))
        },
        emissores = listOf(
            Emissor(TipoParticula.RUNA, 30, 40f, 120f, 984f, 372f, CIANO, OURO, tam = 7f, periodo = 7f),
            Emissor(TipoParticula.BRILHO, 70, 0f, 40f, 1024f, 370f, Color(0xFFBFEFFF), tam = 1.4f, periodo = 5f),
            Emissor(TipoParticula.BRILHO, 16, 0f, 150f, 1024f, 448f, Color(0xFFFFC890), tam = 4f, periodo = 8f, frente = true, alfa = 0.45f),
        ),
        fontes = buildList {
            for (k in 0 until 4) add(FonteLuz(k * 192f + 152f, 160f, Color(0xFF9FC4FF), 0.55f, 330f, prof = 80f, tremor = 0.15f, solar = true, plano = F))
            for (k in 0 until 4) add(FonteLuz(k * 192f + 107f, 188f, QUENTE, 0.5f, 260f, prof = 70f, tremor = 0.7f, plano = F))
            add(FonteLuz(46f, 266f, QUENTE, 0.7f, 280f, prof = 30f, tremor = 0.8f))
            add(FonteLuz(450f, 324f, CIANO, 0.7f, 300f, prof = 30f, tremor = 0.3f))
            add(FonteLuz(620f, 304f, CIANO, 0.6f, 240f, prof = 25f, tremor = 0.3f))
        },
    )

    // ------------------------------------------------------------------------------------------------ LAZER
    // longe: sol em (300, 292); meio: braseiros 560/740, cristais ambar, monolito 668, ruína, mastros 70/954/512
    private val LAZER = CenarioDef(
        ambiente = Ambiente.LAZER,
        pasta = "$PASTA_NEGRO/lazer",
        reservaTopo = Color(0xFF44287A),
        reservaBase = Color(0xFFFFB060),
        luzes = listOf(
            LuzCenario(300f, 292f, 230f, Color(0xFFFFB060), 0.30f, TipoLuz.SOL, Plano.LONGE),
            LuzCenario(560f, 330f, 34f, Color(0xFFFFB040), 0.55f, TipoLuz.CHAMA),
            LuzCenario(740f, 330f, 34f, Color(0xFFFFB040), 0.55f, TipoLuz.CHAMA),
            LuzCenario(190f, 346f, 34f, Color(0xFFFFB040), 0.5f, TipoLuz.PULSO),
            LuzCenario(212f, 358f, 22f, Color(0xFFFF8A40), 0.45f, TipoLuz.PULSO),
            LuzCenario(820f, 350f, 34f, Color(0xFFFFB040), 0.5f, TipoLuz.PULSO),
            LuzCenario(668f, 315f, 44f, Color(0xFFFF9A40), 0.45f, TipoLuz.PULSO),
            LuzCenario(512f, 392f, 300f, Color(0xFFFFB050), 0.10f, TipoLuz.PULSO),
        ),
        emissores = listOf(
            Emissor(TipoParticula.FAISCA, 12, 548f, 300f, 572f, 334f, Color(0xFFFFC060), Color(0xFFFF8A40), tam = 1.2f, periodo = 4f),
            Emissor(TipoParticula.FAISCA, 12, 728f, 300f, 752f, 334f, Color(0xFFFFC060), Color(0xFFFF8A40), tam = 1.2f, periodo = 4f),
            Emissor(TipoParticula.BRILHO, 40, 0f, 120f, 1024f, 380f, Color(0xFFFFD890), tam = 1.2f, periodo = 6f),
            Emissor(TipoParticula.VENTO, 18, -20f, 40f, 1044f, 380f, Color(0xFFFFE0C0), tam = 1f, periodo = 3.2f, frente = true, alfa = 0.5f),
            Emissor(TipoParticula.FOLHA, 18, -10f, 150f, 1034f, 390f, Color(0xFFC88038), Color(0xFFA85A2C), tam = 1f, periodo = 7f, frente = true),
        ),
        fontes = listOf(
            FonteLuz(300f, 292f, Color(0xFFFFB060), 0.9f, 900f, prof = 120f, tremor = 0.05f, solar = true, plano = Plano.LONGE),
            FonteLuz(560f, 330f, Color(0xFFFFA040), 0.6f, 230f, prof = 20f, tremor = 0.7f),
            FonteLuz(740f, 330f, Color(0xFFFFA040), 0.6f, 230f, prof = 20f, tremor = 0.7f),
            FonteLuz(668f, 315f, Color(0xFFFF9A40), 0.4f, 180f, prof = 20f, tremor = 0.2f),
        ),
    )

    // ------------------------------------------------------------------------------------------------ CASA
    // fundo: cristais (60/250/540/735, y~290); meio: braseiro 700, baús 190/910, cristais 30/400/975, tripé 469, poções 610..666
    private val CASA = CenarioDef(
        ambiente = Ambiente.CASA,
        pasta = "$PASTA_NEGRO/casa",
        reservaTopo = Color(0xFF14222A),
        reservaBase = Color(0xFF38565A),
        luzes = buildList {
            for (x in floatArrayOf(60f, 250f, 540f, 735f)) add(LuzCenario(x, 280f, 70f, Color(0xFF3CE0D0), 0.5f, TipoLuz.PULSO, F))
            for (x in floatArrayOf(30f, 400f, 975f)) add(LuzCenario(x, 330f, 70f, Color(0xFF3CE0D0), 0.5f, TipoLuz.PULSO))
            add(LuzCenario(700f, 332f, 70f, Color(0xFFFF8A30), 0.7f, TipoLuz.BRASA))
            add(LuzCenario(469f, 330f, 36f, Color(0xFFFFC050), 0.4f, TipoLuz.PULSO))
            add(LuzCenario(190f, 342f, 44f, Color(0xFFFFD878), 0.35f, TipoLuz.PULSO))
            add(LuzCenario(910f, 342f, 44f, Color(0xFFFFD878), 0.35f, TipoLuz.PULSO))
            add(LuzCenario(90f, 350f, 70f, Color(0xFFFFC050), 0.25f, TipoLuz.PULSO))
            for (i in 0 until 5) add(LuzCenario(610f + i * 14f, 314f, 14f, Color(0xFF58F0D8), 0.3f, TipoLuz.PULSO))
        },
        emissores = listOf(
            Emissor(TipoParticula.BRASA, 18, 686f, 290f, 714f, 336f, Color(0xFFFFB050), Color(0xFFFF5A20), tam = 1.2f, periodo = 5f),
            Emissor(TipoParticula.VAGALUME, 24, 24f, 150f, 1000f, 380f, Color(0xFFB8FFA0), Color(0xFF8CF8E8), tam = 1.4f, periodo = 12f, frente = true),
            Emissor(TipoParticula.BRILHO, 60, 8f, 80f, 1016f, 380f, Color(0xFFB8FFF0), tam = 1.3f, periodo = 4f),
        ),
        fontes = listOf(
            FonteLuz(700f, 332f, Color(0xFFFF8A30), 0.9f, 380f, prof = 20f, tremor = 0.8f),
            FonteLuz(400f, 330f, Color(0xFF3CE0D0), 0.5f, 260f, prof = 40f, tremor = 0.2f),
            FonteLuz(975f, 330f, Color(0xFF3CE0D0), 0.5f, 260f, prof = 40f, tremor = 0.2f),
            FonteLuz(30f, 330f, Color(0xFF3CE0D0), 0.5f, 260f, prof = 40f, tremor = 0.2f),
            FonteLuz(540f, 280f, Color(0xFF3CE0D0), 0.45f, 340f, prof = 90f, tremor = 0.2f, plano = F),
        ),
    )

    // ------------------------------------------------------------------------------------------------ COMER
    // fundo: lareira em x=380 (boca 290..470, y 150..300), tochas 30/200/560/740 (y 176); meio: mesa 120..760 (velas), caldeirão 880
    private val COMER = CenarioDef(
        ambiente = Ambiente.COMER,
        pasta = "$PASTA_NEGRO/comer",
        reservaTopo = Color(0xFF1C120E),
        reservaBase = Color(0xFF7A4C2A),
        luzes = buildList {
            add(LuzCenario(380f, 230f, 170f, Color(0xFFFF8030), 0.5f, TipoLuz.BRASA, F))
            for (x in floatArrayOf(30f, 200f, 560f, 740f)) add(LuzCenario(x, 176f, 44f, QUENTE, 0.6f, TipoLuz.CHAMA, F))
            for (x in floatArrayOf(132f, 168f, 502f, 538f)) add(LuzCenario(x, 30f, 18f, QUENTE, 0.3f, TipoLuz.CHAMA, F))
            for (i in intArrayOf(3, 7, 11)) add(LuzCenario(144f + 46f * i, 314f, 26f, QUENTE, 0.45f, TipoLuz.CHAMA))
            add(LuzCenario(880f, 330f, 76f, Color(0xFF90E060), 0.4f, TipoLuz.PULSO))
            add(LuzCenario(880f, 368f, 50f, Color(0xFFFF8A30), 0.55f, TipoLuz.BRASA))
        },
        emissores = listOf(
            Emissor(TipoParticula.FAISCA, 22, 300f, 130f, 460f, 296f, Color(0xFFFFC060), Color(0xFFFF6A20), tam = 1.1f, periodo = 3.5f, plano = F),
            Emissor(TipoParticula.BRILHO, 40, 0f, 100f, 1024f, 380f, Color(0xFFFFC890), tam = 1.3f, periodo = 6f),
            Emissor(TipoParticula.BRILHO, 14, 0f, 150f, 1024f, 448f, Color(0xFFFFC890), tam = 4f, periodo = 8f, frente = true, alfa = 0.4f),
        ),
        fontes = buildList {
            add(FonteLuz(380f, 230f, Color(0xFFFF8030), 0.95f, 520f, prof = 85f, tremor = 1f, plano = F))
            for (x in floatArrayOf(30f, 200f, 560f, 740f)) add(FonteLuz(x, 176f, QUENTE, 0.5f, 260f, prof = 75f, tremor = 0.8f, plano = F))
            add(FonteLuz(880f, 330f, Color(0xFF90E060), 0.35f, 220f, prof = 15f, tremor = 0.3f))
            add(FonteLuz(880f, 368f, Color(0xFFFF8A30), 0.6f, 260f, prof = 15f, tremor = 0.9f))
        },
    )
}
