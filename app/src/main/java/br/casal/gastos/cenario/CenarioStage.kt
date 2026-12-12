package br.casal.gastos.cenario

import br.casal.gastos.core.cenario.Lugar
import br.casal.gastos.core.cenario.Periodo
import br.casal.gastos.mascot.MascotStage
import kotlin.math.sqrt

/**
 * Enquadramento dos cenários (glbs em assets/cenarios/, veja tools/cenarios/LEIAME.md e kit.CAMERA).
 * Coordenadas da cena: chão em y = 0, mascote (altura 1) em pé na origem, frente para +Z.
 * O glb não tem câmera: ela é montada aqui. Lente de 28 mm com sensor de 24 mm na VERTICAL (igual ao [MascotStage]),
 * então a altura visível não depende da proporção da tela.
 */
object CenarioStage {
    const val FOCAL_MM = 28.0
    const val SENSOR_HEIGHT_MM = 24.0
    const val CAMERA_Y = 1.30f
    const val CAMERA_Z = 3.20f
    const val TARGET_Y = 0.80f

    /** Altura do mascote no cenário (unidades do mundo). */
    const val MASCOT_HEIGHT = 1f

    /** Distância focal -> altura visível numa profundidade [z] medida ao longo do eixo da câmera. */
    fun alturaVisivelEm(profundidade: Double): Double = profundidade * SENSOR_HEIGHT_MM / FOCAL_MM

    /** Posição vertical (0 = topo, 1 = base) da tela em que aparece o ponto (0, [y], [z]) do cenário. */
    fun fracaoVertical(y: Double, z: Double): Double = fracaoVertical(CAMERA_Y.toDouble(), CAMERA_Z.toDouble(), TARGET_Y.toDouble(), y, z)

    /** Onde fica o chão sob o mascote (origem) na tela: 0 = topo, 1 = base. */
    fun chaoFracaoTela(): Float = fracaoVertical(0.0, 0.0).toFloat()

    /**
     * Quanto do enquadramento o [MascotView][br.casal.gastos.mascot.MascotView] deve ocupar e onde, para os pés do
     * mascote caírem na origem do cenário com a escala certa. Tudo em FRAÇÃO da altura do cenário.
     *
     * O mascote tem altura 1 nos dois enquadramentos; como cada câmera tem sua própria distância, a altura do
     * MascotView (que mostra sempre a mesma altura visível na distância dele) é a razão das profundidades.
     */
    fun alinharMascote(): AlinhamentoMascote {
        val meio = MASCOT_HEIGHT / 2.0
        val zCenario = profundidade(CAMERA_Y.toDouble(), CAMERA_Z.toDouble(), TARGET_Y.toDouble(), meio, 0.0)
        val zMascote = profundidade(
            MascotStage.cameraY.toDouble(), MascotStage.cameraZ.toDouble(), MascotStage.TARGET_Y.toDouble(),
            MascotStage.GROUND_Y + MascotStage.MODEL_SIZE / 2.0, 0.0,
        )
        val altura = (zMascote / zCenario).toFloat()
        val topo = chaoFracaoTela() - altura * MascotStage.groundScreenFraction()
        return AlinhamentoMascote(alturaFracao = altura, topoFracao = topo)
    }

    /** Tinta (r, g, b) multiplicada na cor dos materiais "toon" (nunca em "toon_luz") conforme o período. */
    fun tinta(periodo: Periodo): FloatArray = when (periodo) {
        Periodo.DIA -> floatArrayOf(1f, 1f, 1f)
        Periodo.TARDE -> floatArrayOf(1f, 0.86f, 0.74f)
        Periodo.NOITE -> floatArrayOf(0.46f, 0.50f, 0.74f)
    }

    private fun fracaoVertical(camY: Double, camZ: Double, alvoY: Double, y: Double, z: Double): Double {
        var fy = alvoY - camY
        var fz = -camZ
        val len = sqrt(fy * fy + fz * fz)
        fy /= len; fz /= len
        val uy = -fz
        val uz = fy
        val vy = y - camY
        val vz = z - camZ
        val zc = vy * fy + vz * fz
        val yc = vy * uy + vz * uz
        val ndc = yc / (zc * (SENSOR_HEIGHT_MM / 2.0) / FOCAL_MM)
        return 0.5 - ndc / 2.0
    }

    /** Distância do ponto (0, y, z) ao plano da câmera, ao longo do eixo de visão. */
    private fun profundidade(camY: Double, camZ: Double, alvoY: Double, y: Double, z: Double): Double {
        var fy = alvoY - camY
        var fz = -camZ
        val len = sqrt(fy * fy + fz * fz)
        fy /= len; fz /= len
        return (y - camY) * fy + (z - camZ) * fz
    }
}

/** [alturaFracao]: lado (quadrado) do MascotView / altura do cenário. [topoFracao]: topo do MascotView / altura do cenário. */
data class AlinhamentoMascote(val alturaFracao: Float, val topoFracao: Float)

/** Textos e cores de cada [Lugar] na interface. */
fun Lugar.emoji(): String = when (this) {
    Lugar.ESCRITORIO -> "💼"
    Lugar.LAZER -> "🎮"
    Lugar.CASA -> "🏠"
}

fun Lugar.nome(): String = when (this) {
    Lugar.ESCRITORIO -> "Escritório"
    Lugar.LAZER -> "Lazer"
    Lugar.CASA -> "Casa"
}

/** "No escritório", "Na área de lazer", "Em casa". */
fun Lugar.frase(): String = when (this) {
    Lugar.ESCRITORIO -> "No escritório"
    Lugar.LAZER -> "Na área de lazer"
    Lugar.CASA -> "Em casa"
}

/** Cor ARGB do lugar (chips e linha do tempo). */
fun Lugar.corArgb(): Long = when (this) {
    Lugar.ESCRITORIO -> 0xFF1E88E5
    Lugar.LAZER -> 0xFFFB8C00
    Lugar.CASA -> 0xFF7E57C2
}
