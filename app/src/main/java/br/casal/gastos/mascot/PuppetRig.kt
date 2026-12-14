package br.casal.gastos.mascot

import kotlin.math.abs
import kotlin.math.exp
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin

/*
 * Malha e deformação do "2.5D Sprite Puppet". Lógica PURA (sem Android e sem Compose), testada na JVM em PuppetRigTest.
 *
 * A ilustração é uma grade de [COLS] x [ROWS] células sobre a caixa opaca. Cada vértice é deslocado em função da ALTURA
 * h acima dos pés (peY):
 *  - base ancorada: em h = 0 nada se mexe (pés não deslizam), o efeito cresce com a altura;
 *  - tronco (h <= altura do tronco): squash & stretch com área preservada (largura = 1 / altura), respiração;
 *  - cabeça/topo (acima de cabecaY): acompanha o tronco e ganha deslocamento próprio (follow-through, que vem da mola
 *    do [PuppetAnimator]) e inclinação própria;
 *  - lean = cisalhamento horizontal proporcional à altura (nenhuma rotação);
 *  - bordas laterais (asas, ponta da cauda) ondulam levemente.
 */

/** Parâmetros de pose (px de arte, exceto os adimensionais). Objeto mutável reaproveitado. */
class PuppetPose {
    /** Pés acima do chão (px de arte): pulos. */
    var lift = 0f

    /** Alongamento do tronco: +0.05 = 5% mais alto (e mais fino); -0.1 = achatado (e mais largo). */
    var stretch = 0f

    /** Cisalhamento: deslocamento horizontal por px de altura (0.05 = 5 px a cada 100 px de altura; + = para a frente/direita). */
    var lean = 0f

    /** Balanço lateral do corpo (px), com os pés plantados. */
    var sway = 0f

    /** Deslocamento extra da cabeça/topo (px): follow-through + pose. */
    var headDx = 0f
    var headDy = 0f

    /** Cisalhamento extra da cabeça (px por px acima do pescoço). */
    var headLean = 0f

    /** Alongamento vertical da cabeça (boca abrindo, susto). */
    var headStretch = 0f

    /** Barriga: alargamento local do tronco (respiração, bravo). */
    var belly = 0f

    /** Amplitude (px) da ondulação das bordas laterais e fase dela (rad). */
    var wing = 0f
    var wingPhase = 0f

    /** Olhos: 0 aberto .. 1 fechado; 0..1 arregalado; 0..1 brilho extra (pulsante). */
    var eyeClosed = 0f
    var eyeWide = 0f
    var eyeGlow = 0f

    // --- ossos do rig (PuppetSkin); rad, positivo = sentido horário na tela. Preenchidos pelo PuppetAnimator. ---
    /** Respiração do peito: 0.03 = +3% (escala local do osso do peito). */
    var breath = 0f
    /** Pescoço e cabeça (positivo = cabeça para baixo, focinho desce) e crina/chifre de trás (atrasado). */
    var neck = 0f
    var headAng = 0f
    var mane = 0f
    /** Asa de trás (positivo = sobe), ondulação da ponta, asa da frente (positivo = sobe) e recolhimento 0..1. */
    var wingA = 0f
    var wingTip = 0f
    var wingF = 0f
    var wingFold = 0f
    /** Segmentos da cauda (local, cada um relativo ao anterior; positivo = ponta sobe). */
    var tail1 = 0f
    var tail2 = 0f
    var tail3 = 0f
    var tail4 = 0f
    /** Largura relativa durante a virada (flip limpo) e sentido exibido (+1 direita, -1 esquerda), se o animator comanda. */
    var turn = 1f
    var flipDisp = 1f
    var flipDriven = false

    // --- andar e voar (patas com IK, asas com escala) ---
    /** Agachar do tronco (px de arte, + = desce): dobra os joelhos ao andar sem tirar os pés do chão. */
    var crouch = 0f
    /** Arfagem do tronco (rad, + = sentido horário na tela: focinho desce). */
    var pitch = 0f
    /** Patas recolhidas para trás (voo), 0..1. */
    var tuck = 0f
    /** Comprimento relativo da asa de trás e da da frente (1 = normal; < 1 encurta na subida). */
    var wingLen = 1f
    var wingFLen = 1f
    /** Alvo de cada pé em relação ao pé de repouso (px de arte): footX + para a frente, footY + para cima. Ordem: TP, TL, DP, DL. */
    val footX = FloatArray(4)
    val footY = FloatArray(4)

    // --- perfis novos (bípede, slime, serpente, pulinhos) ---
    /** Deslocamento horizontal do corpo inteiro (px de arte, + = para a frente) em relação à posição da Locomocao (pulinhos: o corpo só avança no ar). */
    var shiftX = 0f
    /** Alargamento da base do slime (+ = espalha no chão ao achatar; - = afina no ar). */
    var baseSpread = 0f
    /** Cadeia do corpo da serpente (corpo1..corpo[SEGS]): rad, local, cada um relativo ao anterior. */
    val seg = FloatArray(SEGS)

    fun reset() {
        lift = 0f; stretch = 0f; lean = 0f; sway = 0f; headDx = 0f; headDy = 0f; headLean = 0f; headStretch = 0f
        belly = 0f; wing = 0f; wingPhase = 0f; eyeClosed = 0f; eyeWide = 0f; eyeGlow = 0f
        breath = 0f; neck = 0f; headAng = 0f; mane = 0f; wingA = 0f; wingTip = 0f; wingF = 0f; wingFold = 0f
        tail1 = 0f; tail2 = 0f; tail3 = 0f; tail4 = 0f; turn = 1f
        crouch = 0f; pitch = 0f; tuck = 0f; wingLen = 1f; wingFLen = 1f
        for (i in 0 until 4) { footX[i] = 0f; footY[i] = 0f }
        shiftX = 0f; baseSpread = 0f
        for (i in 0 until SEGS) seg[i] = 0f
    }

    fun set(o: PuppetPose) {
        lift = o.lift; stretch = o.stretch; lean = o.lean; sway = o.sway; headDx = o.headDx; headDy = o.headDy
        headLean = o.headLean; headStretch = o.headStretch; belly = o.belly; wing = o.wing; wingPhase = o.wingPhase
        eyeClosed = o.eyeClosed; eyeWide = o.eyeWide; eyeGlow = o.eyeGlow
        breath = o.breath; neck = o.neck; headAng = o.headAng; mane = o.mane; wingA = o.wingA; wingTip = o.wingTip
        wingF = o.wingF; wingFold = o.wingFold; tail1 = o.tail1; tail2 = o.tail2; tail3 = o.tail3; tail4 = o.tail4
        turn = o.turn; flipDisp = o.flipDisp; flipDriven = o.flipDriven
        crouch = o.crouch; pitch = o.pitch; tuck = o.tuck; wingLen = o.wingLen; wingFLen = o.wingFLen
        for (i in 0 until 4) { footX[i] = o.footX[i]; footY[i] = o.footY[i] }
        shiftX = o.shiftX; baseSpread = o.baseSpread
        for (i in 0 until SEGS) seg[i] = o.seg[i]
    }

    /** this = a + (b - a) * t. */
    fun lerp(a: PuppetPose, b: PuppetPose, t: Float) {
        lift = m(a.lift, b.lift, t); stretch = m(a.stretch, b.stretch, t); lean = m(a.lean, b.lean, t)
        sway = m(a.sway, b.sway, t); headDx = m(a.headDx, b.headDx, t); headDy = m(a.headDy, b.headDy, t)
        headLean = m(a.headLean, b.headLean, t); headStretch = m(a.headStretch, b.headStretch, t)
        belly = m(a.belly, b.belly, t); wing = m(a.wing, b.wing, t); wingPhase = m(a.wingPhase, b.wingPhase, t)
        eyeClosed = m(a.eyeClosed, b.eyeClosed, t); eyeWide = m(a.eyeWide, b.eyeWide, t)
        eyeGlow = m(a.eyeGlow, b.eyeGlow, t)
        breath = m(a.breath, b.breath, t); neck = m(a.neck, b.neck, t); headAng = m(a.headAng, b.headAng, t); mane = m(a.mane, b.mane, t)
        wingA = m(a.wingA, b.wingA, t); wingTip = m(a.wingTip, b.wingTip, t); wingF = m(a.wingF, b.wingF, t); wingFold = m(a.wingFold, b.wingFold, t)
        tail1 = m(a.tail1, b.tail1, t); tail2 = m(a.tail2, b.tail2, t); tail3 = m(a.tail3, b.tail3, t); tail4 = m(a.tail4, b.tail4, t)
        crouch = m(a.crouch, b.crouch, t); pitch = m(a.pitch, b.pitch, t); tuck = m(a.tuck, b.tuck, t)
        wingLen = m(a.wingLen, b.wingLen, t); wingFLen = m(a.wingFLen, b.wingFLen, t)
        for (i in 0 until 4) { footX[i] = m(a.footX[i], b.footX[i], t); footY[i] = m(a.footY[i], b.footY[i], t) }
        shiftX = m(a.shiftX, b.shiftX, t); baseSpread = m(a.baseSpread, b.baseSpread, t)
        for (i in 0 until SEGS) seg[i] = m(a.seg[i], b.seg[i], t)
    }

    companion object {
        /** Máximo de ossos da cadeia da serpente. */
        const val SEGS = 8
    }

    private fun m(a: Float, b: Float, t: Float) = a + (b - a) * t
}

/**
 * Onde o personagem cai na tela: [scale] px de tela por px de arte, pés (centro da caixa, linha peY) em
 * ([feetX], [feetY]). [flip] = -1 espelha (olha para a esquerda); [gsx]/[gsy]/[gdy] = escala global em torno dos pés
 * e subida em px de tela (pop de entrada/saída e squash do toque do [MascotAnimator]).
 */
class PuppetGeometry(val meta: PuppetMeta, val scale: Float, val feetX: Float, val feetY: Float) {
    var flip = 1f
    var gsx = 1f
    var gsy = 1f
    var gdy = 0f

    /** Altura do personagem na tela (px). */
    val bodyPx: Float get() = meta.altura * scale

    fun screenX(ax: Float): Float = feetX + flip * (ax - meta.centroX) * scale * gsx
    fun screenY(ay: Float): Float = feetY + (ay - meta.peY) * scale * gsy + gdy
}

/**
 * Posição do personagem numa cena em "modo cobrir" (cenário): a arte da cena ([arte] px, quadrada) cobre a área; os pés
 * ficam em ([pesX], [pesY]) dessa arte e o quadro do sprite (tam x tam) ocupa [lado] px de arte. É o mesmo cálculo de
 * `CenarioGeom` (cenário), para o dragão pisar no chão do cenário.
 */
class PuppetPlacement(val arte: Float, val pesX: Float, val pesY: Float, val lado: Float)

object PuppetLayout {
    /** Folga lateral, em cima (para pulos, ! e balões) e embaixo (sombra), como fração da altura/largura do personagem. */
    const val SIDE = 1.30f
    const val TOP = 0.20f
    const val BOTTOM = 0.07f

    /** Encaixa o personagem na área ([areaW] x [areaH] px): escala contínua (é ilustração), pés centrados em x. */
    fun fit(areaW: Float, areaH: Float, meta: PuppetMeta, place: PuppetPlacement? = null): PuppetGeometry {
        if (place != null) {
            val s = max(0.01f, max(areaW, areaH) / place.arte)
            val ox = (areaW - place.arte * s) / 2f
            val oy = (areaH - place.arte * s) / 2f
            return PuppetGeometry(meta, place.lado * s / meta.tam, ox + place.pesX * s, oy + place.pesY * s)
        }
        val h = meta.altura.toFloat()
        val bw = meta.caixa.width * SIDE
        val bh = h * (1f + TOP + BOTTOM)
        val scale = max(0.01f, min(areaW / bw, areaH / bh))
        val topMargin = (areaH - bh * scale) / 2f
        val feetY = topMargin + h * (1f + TOP) * scale
        return PuppetGeometry(meta, scale, areaW / 2f, feetY)
    }
}

class PuppetRig(val meta: PuppetMeta, val skin: PuppetSkin? = null) {

    /** Resolução da malha: densa com skinning, a antiga (12 x 16, deformação por altura) sem rig. */
    val cols: Int = if (skin != null) SKIN_COLS else COLS
    val rows: Int = if (skin != null) SKIN_ROWS else ROWS

    /** Vértices: (cols + 1) x (rows + 1). */
    val vertexCount: Int = (cols + 1) * (rows + 1)

    /** Domínio da malha em px de arte (a caixa com folga; limitado ao quadro). */
    val x0: Float = max(0, meta.caixa.x0 - PAD).toFloat()
    val y0: Float = max(0, meta.caixa.y0 - PAD).toFloat()
    val x1: Float = min(meta.tam, meta.caixa.x1 + PAD).toFloat()
    val y1: Float = min(meta.tam, meta.caixa.y1 + PAD).toFloat()

    /** Coordenadas de textura (px de arte) de cada vértice: x0,y0,x1,y1,... (não mudam). */
    val tex: FloatArray = FloatArray(vertexCount * 2).also { t ->
        var k = 0
        for (r in 0..rows) for (c in 0..cols) {
            t[k++] = x0 + (x1 - x0) * c / cols
            t[k++] = y0 + (y1 - y0) * r / rows
        }
    }

    /** Triângulos (2 por célula). */
    val indices: IntArray = IntArray(cols * rows * 6).also { ix ->
        var k = 0
        for (r in 0 until rows) for (c in 0 until cols) {
            val a = r * (cols + 1) + c
            val b = a + 1
            val d = a + (cols + 1)
            val e = d + 1
            ix[k++] = a; ix[k++] = b; ix[k++] = d
            ix[k++] = b; ix[k++] = e; ix[k++] = d
        }
    }

    private val tmp = FloatArray(2)

    /** Deforma o ponto de arte ([x],[y]) segundo [p]; resultado (px de arte) em out[0], out[1]. */
    fun deform(x: Float, y: Float, p: PuppetPose, out: FloatArray) {
        if (skin != null) {
            skin.solve(p, xf)
            skinPoint(x, y, out)
            return
        }
        deformLegacy(x, y, p, out)
    }

    private val xf: FloatArray = skin?.newTransforms() ?: FloatArray(0)
    private val sIdx = IntArray(4)
    private val sWt = FloatArray(4)

    /** Linear blend skinning de um ponto qualquer com as matrizes já resolvidas em [xf]. */
    private fun skinPoint(x: Float, y: Float, out: FloatArray) {
        skin!!.sampleTop4(x, y, sIdx, sWt, 0)
        lbs(x, y, sIdx, sWt, 0, out)
    }

    private fun lbs(x: Float, y: Float, idx: IntArray, wt: FloatArray, off: Int, out: FloatArray) {
        var ox = 0f
        var oy = 0f
        for (k in 0 until 4) {
            val wk = wt[off + k]
            if (wk <= 0f) continue
            val o = idx[off + k] * 6
            ox += wk * (xf[o] * x + xf[o + 1] * y + xf[o + 4])
            oy += wk * (xf[o + 2] * x + xf[o + 3] * y + xf[o + 5])
        }
        out[0] = ox
        out[1] = oy
    }

    /** Pesos e ossos (4 por vértice) da malha do corpo e dos olhos, fixos. */
    private val vIdx = IntArray(if (skin != null) vertexCount * 4 else 0)
    private val vWt = FloatArray(vIdx.size)
    init {
        if (skin != null) for (v in 0 until vertexCount) skin.sampleTop4(tex[v * 2], tex[v * 2 + 1], vIdx, vWt, v * 4)
    }

    private fun deformLegacy(x: Float, y: Float, p: PuppetPose, out: FloatArray) {
        val m = meta
        val hTot = m.altura.toFloat()
        val hc = m.alturaTronco.toFloat()
        val cx = m.centroX
        val h = m.peY - y
        val hp = if (h > 0f) h else 0f

        // tronco cresce com a altura e satura no pescoço (suave): a cabeça é carregada como um bloco
        val tr = smoothMin(hp, hc, 0.14f * hTot)
        // peso da cabeça (0 no tronco, 1 bem acima do pescoço) e dos pés plantados (0 nos pés, 1 acima de ~22% do tronco)
        val wH = smooth01((h - (hc - 0.08f * hTot)) / (0.16f * hTot))
        val wx = smooth01(hp / (0.22f * hc))

        val s = p.stretch
        var dy = -s * tr + wH * (p.headDy - p.headStretch * (hp - hc)) - p.lift

        // largura: área preservada no tronco (1 / (1 + s)); a cabeça deforma menos
        val sxT = 1f / (1f + s)
        val sxH = 1f + (sxT - 1f) * 0.35f
        val sxBody = 1f + ((sxT + (sxH - sxT) * wH) - 1f) * wx
        val bt = (hp / hTot - 0.28f) / 0.20f
        val belly = p.belly * exp(-bt * bt) * wx
        val dxRel = x - cx
        var nx = cx + dxRel * (sxBody + belly)
        nx += wx * p.sway + p.lean * min(hp, hTot * 1.2f) + wH * (p.headDx + p.headLean * (hp - hc))

        // bordas laterais (asas, ponta da cauda) ondulam; mais no alto, quase nada junto aos pés
        if (p.wing != 0f) {
            val half = 0.5f * m.caixa.width
            val edge = smooth01((abs(dxRel) / half - 0.45f) / 0.5f)
            val vert = smooth01(hp / (0.15f * hTot)) * (0.3f + 0.7f * smooth01(hp / (0.7f * hTot)))
            val amp = p.wing * edge * vert
            dy += amp * sin(p.wingPhase + x * 0.045f + y * 0.02f)
            nx += amp * 0.45f * sin(p.wingPhase * 0.9f + y * 0.06f + 1.3f)
        }
        out[0] = nx
        out[1] = y + dy
    }

    /**
     * Posições de tela (x,y intercalados) de todos os vértices da malha do corpo para a pose [p] e a geometria [g].
     * [out] precisa ter vertexCount * 2 floats.
     */
    fun buildPositions(p: PuppetPose, g: PuppetGeometry, out: FloatArray) {
        val t = tmp
        if (skin != null) {
            skin.solve(p, xf)
            var v = 0
            var k = 0
            while (k < out.size) {
                lbs(tex[k], tex[k + 1], vIdx, vWt, v * 4, t)
                out[k] = g.screenX(t[0])
                out[k + 1] = g.screenY(t[1])
                k += 2; v++
            }
            return
        }
        var k = 0
        while (k < out.size) {
            deform(tex[k], tex[k + 1], p, t)
            out[k] = g.screenX(t[0])
            out[k + 1] = g.screenY(t[1])
            k += 2
        }
    }

    /** Ponto de arte -> tela, já deformado (para ancorar efeitos: topo da cabeça, olho, pés...). */
    fun mapPoint(ax: Float, ay: Float, p: PuppetPose, g: PuppetGeometry, out: FloatArray) {
        deform(ax, ay, p, out)
        val x = g.screenX(out[0])
        val y = g.screenY(out[1])
        out[0] = x
        out[1] = y
    }

    /** Malha pequena (EYE_COLS x EYE_ROWS) sobre a caixa dos olhos, para o piscar e o brilho. */
    val eyeVertexCount: Int = (EYE_COLS + 1) * (EYE_ROWS + 1)

    private val eyeBox: FloatArray? = meta.olhos?.let {
        floatArrayOf(
            max(0, it.x0 - EYE_PAD).toFloat(), max(0, it.y0 - EYE_PAD).toFloat(),
            min(meta.tam, it.x1 + EYE_PAD).toFloat(), min(meta.tam, it.y1 + EYE_PAD).toFloat(),
        )
    }

    val hasEyes: Boolean get() = eyeBox != null

    val eyeTex: FloatArray = FloatArray(eyeVertexCount * 2).also { t ->
        val b = eyeBox ?: return@also
        var k = 0
        for (r in 0..EYE_ROWS) for (c in 0..EYE_COLS) {
            t[k++] = b[0] + (b[2] - b[0]) * c / EYE_COLS
            t[k++] = b[1] + (b[3] - b[1]) * r / EYE_ROWS
        }
    }

    val eyeIndices: IntArray = IntArray(EYE_COLS * EYE_ROWS * 6).also { ix ->
        var k = 0
        for (r in 0 until EYE_ROWS) for (c in 0 until EYE_COLS) {
            val a = r * (EYE_COLS + 1) + c
            val b = a + 1
            val d = a + (EYE_COLS + 1)
            val e = d + 1
            ix[k++] = a; ix[k++] = b; ix[k++] = d
            ix[k++] = b; ix[k++] = e; ix[k++] = d
        }
    }

    /**
     * Posições de tela da malha dos olhos. [squashY] (0..1) encolhe o recorte em Y ancorado na base do olho (a pálpebra
     * descendo: 0 = aberto, ~1 = linha fina); [grow] (>= 0) aumenta o recorte em torno do centro (olhos arregalados).
     */
    fun buildEyePositions(p: PuppetPose, g: PuppetGeometry, squashY: Float, grow: Float, out: FloatArray) {
        val b = eyeBox ?: return
        val t = tmp
        val cxE = (b[0] + b[2]) / 2f
        val cyE = (b[1] + b[3]) / 2f
        val keep = 1f - squashY.coerceIn(0f, 0.97f)
        skin?.solve(p, xf)
        var k = 0
        while (k < out.size) {
            var ax = eyeTex[k]
            var ay = eyeTex[k + 1]
            ax = cxE + (ax - cxE) * (1f + grow)
            ay = cyE + (ay - cyE) * (1f + grow)
            val base = cyE + (b[3] - cyE) * (1f + grow)
            ay = base - (base - ay) * keep
            if (skin != null) skinPoint(ax, ay, t) else deformLegacy(ax, ay, p, t)
            out[k] = g.screenX(t[0])
            out[k + 1] = g.screenY(t[1])
            k += 2
        }
    }

    /** Centro dos olhos em px de arte (ou null). */
    fun eyeCenter(): Pair<Float, Float>? = meta.olhos?.let { (it.x0 + it.x1) / 2f to (it.y0 + it.y1) / 2f }

    companion object {
        const val COLS = 12
        const val ROWS = 16
        const val SKIN_COLS = 48
        const val SKIN_ROWS = 44
        const val PAD = 10
        const val EYE_COLS = 6
        const val EYE_ROWS = 4
        const val EYE_PAD = 2

        fun smooth01(x: Float): Float {
            val k = if (x < 0f) 0f else if (x > 1f) 1f else x
            return k * k * (3f - 2f * k)
        }

        /** Mínimo suave (polinomial): igual a min(a,b) longe de a == b. */
        fun smoothMin(a: Float, b: Float, k: Float): Float {
            val h = max(k - abs(a - b), 0f) / k
            return min(a, b) - h * h * k * 0.25f
        }
    }
}
