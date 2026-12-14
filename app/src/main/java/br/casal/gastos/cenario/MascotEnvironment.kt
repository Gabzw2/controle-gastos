package br.casal.gastos.cenario

import androidx.compose.ui.graphics.Color
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.PuppetPlacement

/*
 * Dados dos cenários HD-2D do tema Dragão Negro (sem Android: roda no harness JVM).
 *
 * Todas as coordenadas estão no espaço da ARTE: 320x320 (as camadas PNG em assets/cenarios2d/dragao/<ambiente>/).
 * Os mesmos números estão em tools/cenarios2d/amb_*.py (posição das luzes/emissores assados na arte).
 * Ordem de desenho: bg -> chao -> meio -> [mascote] -> frente.
 */

/** Duração (s) do ciclo do cenário no app: tudo (balanço, nuvens, runas...) fecha em loop nesse tempo. */
const val CENARIO_CICLO_S = 24f

/** Tamanho da arte (px) e onde o dragão pisa. */
object CenarioGeom {
    const val ARTE = 320f
    /** Pés do mascote na arte: centro, 280 de 320 (87,5%). */
    const val PES_X = 160f
    const val PES_Y = 280f
    /** Lado do quadrado do sprite 320x320 do mascote, em px de arte (o corpo "caixa" do dragão cabe nele), sugerido. */
    const val LADO_SPRITE = 230f

    /** Deslocamento máximo (px de arte) de uma camada com fator 1 quando o parallax vai a 1,0. */
    const val PARALLAX_MAX = 7f

    // Fatores de parallax: fundo quase parado, frente se mexe mais. chao e meio juntos (os adereços pisam no chão).
    const val F_BG = 0.2f
    const val F_CHAO = 0.55f
    const val F_MEIO = 0.55f
    const val F_FRENTE = 1.5f

    /** Tamanho sugerido do quadrado do sprite no ponto (pés) em um viewport w x h em px (modo "cobrir"). */
    fun escala(w: Float, h: Float): Float = maxOf(w, h) / ARTE

    /** Onde o puppet pisa no cenário (use com MascotView/drawPuppet; a área do cenário deve ser quadrada para não cortar). */
    val PUPPET = PuppetPlacement(ARTE, PES_X, PES_Y, LADO_SPRITE)
}

enum class TipoLuz { CHAMA, PULSO, BRASA, SOL }

/** Luz fixa do cenário: brilho aditivo (e chama desenhada, se [tipo] = CHAMA) que pulsa/oscila. */
data class LuzCenario(
    val x: Float,
    val y: Float,
    val raio: Float,
    val cor: Color,
    val forca: Float,
    val tipo: TipoLuz,
)

enum class TipoParticula { RUNA, BRILHO, NUVEM, VENTO, FOLHA, BRASA, FAISCA, VAGALUME, VAPOR }

/**
 * Emissor de partículas: [n] partículas numa região (x0..x1, y0..y1 da arte). [frente] = desenha por cima do
 * mascote. [periodo] = duração típica (s) de uma partícula (ajustada para dividir o ciclo do cenário).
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
)

data class CenarioDef(
    val ambiente: Ambiente,
    /** Pasta em assets com bg.png, chao.png, meio.png, frente.png. */
    val pasta: String,
    /** Cor de reserva (céu, chão) quando o PNG não carregou. */
    val reservaTopo: Color,
    val reservaBase: Color,
    val luzes: List<LuzCenario>,
    val emissores: List<Emissor>,
)

/** Tom aplicado por período do dia (as artes são as mesmas): multiplica as camadas e reforça as luzes. */
data class TintaPeriodo(val multiplica: Color, val luzK: Float)

object CenarioCatalogo {
    private const val RAIZ = "cenarios2d/dragao"

    fun tinta(p: PeriodoDia): TintaPeriodo = when (p) {
        PeriodoDia.MANHA -> TintaPeriodo(Color(0xFFFFF4E0), 0.8f)
        PeriodoDia.TARDE -> TintaPeriodo(Color(0xFFFFE0B8), 1.0f)
        PeriodoDia.NOITE -> TintaPeriodo(Color(0xFF7F90D6), 1.55f)
    }

    fun def(a: Ambiente): CenarioDef = when (a) {
        Ambiente.TRABALHO -> TRABALHO
        Ambiente.LAZER -> LAZER
        Ambiente.CASA -> CASA
        Ambiente.COMER -> COMER
    }

    private val CIANO = Color(0xFF6FE8FF)
    private val OURO = Color(0xFFFFD878)
    private val QUENTE = Color(0xFFFFA050)

    private val TRABALHO = CenarioDef(
        ambiente = Ambiente.TRABALHO,
        pasta = "$RAIZ/trabalho",
        reservaTopo = Color(0xFF10152E),
        reservaBase = Color(0xFF2C3158),
        luzes = listOf(
            LuzCenario(96f, 110f, 30f, QUENTE, 0.55f, TipoLuz.CHAMA),
            LuzCenario(224f, 110f, 30f, QUENTE, 0.55f, TipoLuz.CHAMA),
            LuzCenario(43f, 16f, 22f, QUENTE, 0.4f, TipoLuz.CHAMA),
            LuzCenario(50f, 16f, 22f, QUENTE, 0.4f, TipoLuz.CHAMA),
            LuzCenario(57f, 16f, 22f, QUENTE, 0.4f, TipoLuz.CHAMA),
            LuzCenario(263f, 16f, 22f, QUENTE, 0.4f, TipoLuz.CHAMA),
            LuzCenario(270f, 16f, 22f, QUENTE, 0.4f, TipoLuz.CHAMA),
            LuzCenario(277f, 16f, 22f, QUENTE, 0.4f, TipoLuz.CHAMA),
            LuzCenario(5f, 197f, 24f, QUENTE, 0.5f, TipoLuz.CHAMA),
            LuzCenario(14f, 193f, 24f, QUENTE, 0.5f, TipoLuz.CHAMA),
            LuzCenario(23f, 197f, 24f, QUENTE, 0.5f, TipoLuz.CHAMA),
            LuzCenario(268f, 218f, 34f, CIANO, 0.7f, TipoLuz.PULSO),
            LuzCenario(230f, 224f, 26f, CIANO, 0.6f, TipoLuz.PULSO),
            LuzCenario(50f, 182f, 34f, Color(0xFF9FEFFF), 0.5f, TipoLuz.PULSO),
            LuzCenario(160f, 268f, 100f, CIANO, 0.16f, TipoLuz.PULSO),
        ),
        emissores = listOf(
            Emissor(TipoParticula.RUNA, 13, 20f, 70f, 300f, 252f, CIANO, OURO, tam = 7f, periodo = 7f),
            Emissor(TipoParticula.BRILHO, 28, 96f, 30f, 224f, 205f, Color(0xFFBFEFFF), tam = 1.4f, periodo = 5f),
            Emissor(TipoParticula.BRILHO, 8, 0f, 120f, 320f, 320f, Color(0xFFFFC890), tam = 4f, periodo = 8f, frente = true, alfa = 0.45f),
        ),
    )

    private val LAZER = CenarioDef(
        ambiente = Ambiente.LAZER,
        pasta = "$RAIZ/lazer",
        reservaTopo = Color(0xFF44287A),
        reservaBase = Color(0xFFFFB060),
        luzes = listOf(
            LuzCenario(170f, 150f, 110f, Color(0xFFFFB060), 0.3f, TipoLuz.SOL),
            LuzCenario(62f, 190f, 30f, Color(0xFFFFB040), 0.5f, TipoLuz.PULSO),
            LuzCenario(264f, 186f, 30f, Color(0xFFFFB040), 0.5f, TipoLuz.PULSO),
            LuzCenario(160f, 268f, 110f, Color(0xFFFFB050), 0.12f, TipoLuz.PULSO),
        ),
        emissores = listOf(
            Emissor(TipoParticula.NUVEM, 5, -50f, 16f, 370f, 96f, Color(0xFFFFB6A0), Color(0xFFFF9AA8), tam = 1f, periodo = 40f, alfa = 0.34f),
            Emissor(TipoParticula.FAISCA, 16, 62f, 196f, 258f, 282f, Color(0xFFFFC060), Color(0xFFFF8A40), tam = 1.2f, periodo = 4f),
            Emissor(TipoParticula.VENTO, 6, -20f, 90f, 340f, 250f, Color(0xFFFFE0C0), tam = 1f, periodo = 3.2f, frente = true, alfa = 0.5f),
            Emissor(TipoParticula.FOLHA, 6, -10f, 150f, 330f, 270f, Color(0xFFC88038), Color(0xFFA85A2C), tam = 1f, periodo = 7f, frente = true),
        ),
    )

    private val CASA = CenarioDef(
        ambiente = Ambiente.CASA,
        pasta = "$RAIZ/casa",
        reservaTopo = Color(0xFF14222A),
        reservaBase = Color(0xFF38565A),
        luzes = listOf(
            LuzCenario(36f, 165f, 50f, Color(0xFF3CE0D0), 0.45f, TipoLuz.PULSO),
            LuzCenario(288f, 165f, 50f, Color(0xFF3CE0D0), 0.45f, TipoLuz.PULSO),
            LuzCenario(116f, 100f, 26f, Color(0xFF58F0D8), 0.4f, TipoLuz.PULSO),
            LuzCenario(206f, 96f, 26f, Color(0xFF58F0D8), 0.4f, TipoLuz.PULSO),
            LuzCenario(284f, 240f, 60f, Color(0xFFFF8A30), 0.7f, TipoLuz.BRASA),
            LuzCenario(103f, 240f, 30f, Color(0xFFFFC050), 0.3f, TipoLuz.PULSO),
            LuzCenario(152f, 36f, 60f, Color(0xFFAACCFF), 0.25f, TipoLuz.PULSO),
        ),
        emissores = listOf(
            Emissor(TipoParticula.BRASA, 16, 274f, 120f, 296f, 238f, Color(0xFFFFB050), Color(0xFFFF5A20), tam = 1.2f, periodo = 5f),
            Emissor(TipoParticula.VAGALUME, 9, 24f, 90f, 296f, 250f, Color(0xFFB8FFA0), Color(0xFF8CF8E8), tam = 1.4f, periodo = 12f, frente = true),
            Emissor(TipoParticula.BRILHO, 20, 8f, 100f, 312f, 200f, Color(0xFFB8FFF0), tam = 1.3f, periodo = 4f),
        ),
    )

    private val COMER = CenarioDef(
        ambiente = Ambiente.COMER,
        pasta = "$RAIZ/comer",
        reservaTopo = Color(0xFF1C120E),
        reservaBase = Color(0xFF7A4C2A),
        luzes = listOf(
            LuzCenario(160f, 176f, 110f, Color(0xFFFF8030), 0.45f, TipoLuz.BRASA),
            LuzCenario(66f, 116f, 40f, QUENTE, 0.6f, TipoLuz.CHAMA),
            LuzCenario(254f, 116f, 40f, QUENTE, 0.6f, TipoLuz.CHAMA),
            LuzCenario(6f, 219f, 28f, QUENTE, 0.5f, TipoLuz.CHAMA),
            LuzCenario(136f, 20f, 18f, QUENTE, 0.3f, TipoLuz.CHAMA),
            LuzCenario(152f, 20f, 18f, QUENTE, 0.3f, TipoLuz.CHAMA),
            LuzCenario(168f, 20f, 18f, QUENTE, 0.3f, TipoLuz.CHAMA),
            LuzCenario(184f, 20f, 18f, QUENTE, 0.3f, TipoLuz.CHAMA),
            LuzCenario(270f, 229f, 40f, Color(0xFF90E060), 0.3f, TipoLuz.PULSO),
            LuzCenario(270f, 266f, 44f, Color(0xFFFF8A30), 0.5f, TipoLuz.BRASA),
        ),
        emissores = listOf(
            Emissor(TipoParticula.VAPOR, 6, 38f, 150f, 66f, 222f, Color(0xFFFFF4E4), tam = 1f, periodo = 4.5f, alfa = 0.9f),
            Emissor(TipoParticula.VAPOR, 7, 256f, 140f, 284f, 226f, Color(0xFFEAFFD8), tam = 1.2f, periodo = 4f, alfa = 0.9f),
            Emissor(TipoParticula.VAPOR, 3, 8f, 190f, 30f, 236f, Color(0xFFFFF4E4), tam = 0.7f, periodo = 4f, alfa = 0.8f),
            Emissor(TipoParticula.FAISCA, 14, 130f, 80f, 190f, 192f, Color(0xFFFFC060), Color(0xFFFF6A20), tam = 1.1f, periodo = 3.5f),
            Emissor(TipoParticula.BRILHO, 9, 0f, 130f, 320f, 320f, Color(0xFFFFC890), tam = 4f, periodo = 8f, frente = true, alfa = 0.4f),
        ),
    )
}
