package br.casal.gastos.mascot

import kotlin.math.abs
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.hypot
import kotlin.math.sin

/*
 * Skinning 2D do puppet: ossos com pivô e hierarquia, mapa de pesos suaves por região e linear blend skinning.
 * Lógica PURA (sem Android e sem Compose), testada em PuppetSkinTest.
 *
 * O rig vem de <skin>_rig.json (ver tools/mascotes/sprites/ver_rig.py, que desenha as regiões e os pesos). O algoritmo
 * dos pesos tem um espelho em numpy (tools/mascotes/sprites/rig_pesos.py): mude os dois juntos.
 *  1. rótulo por célula da grade (4 px): as regiões, na ordem do json, sobrescrevem; o resto é do osso "base";
 *  2. peso bruto do osso = borrão gaussiano (sigma = pena da região) do rótulo;
 *  3. rampa: perto do pivô o osso entrega parte do peso ao pai (smoothstep entre r0 e r1);
 *  4. normaliza para somar 1.
 *
 * Um osso filho HERDA do pai só a rotação e a posição do pivô (passada pela matriz cheia do pai), nunca a escala: assim o
 * squash & stretch do tronco não deforma a cabeça nem os olhos, e a respiração (escala do osso "peito") não mexe neles.
 */
class PuppetSkin private constructor(
    val tam: Int,
    private val names: List<String>,
    private val parent: IntArray,
    private val pivX: FloatArray,
    private val pivY: FloatArray,
    /** Pé (efetuador do IK) dos ossos de canela/antebraço; NaN nos demais. */
    private val endX: FloatArray,
    private val endY: FloatArray,
    /** Lado do joelho (+1 / -1) por osso de canela; 0 nos demais. */
    private val bendSide: IntArray,
    private val grid: Int,
    private val n: Int,
    /** pesos[osso][celula], celula = r * n + c, centro da célula em ((c+.5)*grid, (r+.5)*grid). */
    private val w: Array<FloatArray>,
    /** Campos de perfil do json ("perfil", "voa", "andar") e a espécie (para a variante do andar do bípede). */
    perfilDecl: String? = null,
    voaDecl: Boolean? = null,
    estiloDecl: String? = null,
    especie: String? = null,
    private val ganho: FloatArray = FloatArray(names.size) { 1f },
    /** Osso rígido ("rigido": true): sem rampa e sem movimento próprio; acompanha o pai sem dobrar (acessórios). */
    private val rigido: BooleanArray = BooleanArray(names.size),
    amplitudeDecl: PuppetAmplitude = PuppetAmplitude.PADRAO,
) {
    val boneCount: Int get() = names.size
    fun boneName(i: Int) = names[i]
    fun index(name: String): Int = names.indexOf(name)
    fun pivot(i: Int): Pair<Float, Float> = pivX[i] to pivY[i]

    private val role = IntArray(names.size) { if (rigido[it]) -1 else roleOf(names[it]) }
    private val hasChest = names.contains("peito")
    private val ang = FloatArray(names.size)

    /**
     * Ossos de cada pata (0 traseira perto, 1 traseira longe, 2 dianteira perto, 3 dianteira longe): coxa/braço e canela/antebraço,
     * ou -1. Nos bípedes (coxaP/canelaP e coxaL/canelaL) só os slots 0 (perto) e 1 (longe) existem. Pode ter 0, 2 ou 4 patas.
     */
    private val legUp = IntArray(LEGS) { k -> legIdx(k, 0) }
    private val legLow = IntArray(LEGS) { k -> legIdx(k, 1) }
    private fun legIdx(k: Int, low: Int): Int {
        val a = names.indexOf(LEG_BONES[k * 2 + low])
        return if (a >= 0 || k >= 2) a else names.indexOf(LEG_BONES_B[k * 2 + low])
    }
    private val legLen1 = FloatArray(LEGS)
    private val legLen2 = FloatArray(LEGS)
    private val legRest1 = FloatArray(LEGS) // ângulo de repouso da coxa (hip -> joelho)
    private val legRest2 = FloatArray(LEGS) // ângulo de repouso da canela (joelho -> pé)
    private val footX0 = FloatArray(LEGS)
    private val footY0 = FloatArray(LEGS)
    private val tuckX = FloatArray(LEGS)
    private val tuckY = FloatArray(LEGS)
    private val legA2 = FloatArray(LEGS)
    private val legSide = IntArray(LEGS)

    init {
        for (k in 0 until LEGS) {
            val u = legUp[k]; val l = legLow[k]
            if (u < 0 || l < 0 || endX[l].isNaN()) { legUp[k] = -1; legLow[k] = -1; continue }
            legLen1[k] = hypot(pivX[l] - pivX[u], pivY[l] - pivY[u])
            legLen2[k] = hypot(endX[l] - pivX[l], endY[l] - pivY[l])
            legRest1[k] = atan2(pivY[l] - pivY[u], pivX[l] - pivX[u])
            legRest2[k] = atan2(endY[l] - pivY[l], endX[l] - pivX[l])
            // lado do joelho no repouso (a perna do IK tem de reproduzir a arte): do próprio desenho; o "dobra" do json só desempata
            val rest = sin(legRest1[k] - atan2(endY[l] - pivY[u], endX[l] - pivX[u]))
            legSide[k] = if (abs(rest) > 0.02f) (if (rest > 0f) 1 else -1) else (if (bendSide[l] != 0) bendSide[l] else 1)
            footX0[k] = endX[l]; footY0[k] = endY[l]
            // pata recolhida (voo): o vetor quadril->pé de repouso girado para trás (sentido horário na tela) e encurtado
            val vx = endX[l] - pivX[u]; val vy = endY[l] - pivY[u]
            val th = if (k < 2) TUCK_REAR else TUCK_FRONT
            val sc = if (k < 2) 0.86f else 0.72f
            tuckX[k] = (vx * cos(th) - vy * sin(th)) * sc
            tuckY[k] = (vx * sin(th) + vy * cos(th)) * sc
        }
    }

    /** A skin tem as 4 patas (ossos de coxa/canela com pé definido)? */
    val hasLegs: Boolean get() = legUp[0] >= 0 && legUp[1] >= 0 && legUp[2] >= 0 && legUp[3] >= 0

    /** Quantas patas com IK (0, 2 ou 4) e se a pata [leg] existe. */
    val legCount: Int get() = (0 until LEGS).count { legUp[it] >= 0 }
    fun hasLeg(leg: Int): Boolean = leg in 0 until LEGS && legUp[leg] >= 0

    /** Quantos ossos de cadeia (corpo1..N) a skin tem (serpente). */
    val segCount: Int = (1..PuppetPose.SEGS).count { names.contains("corpo$it") }

    /** Perfil de movimento (campo "perfil" do rig; padrão "quadrupede") e se voa (padrão: tem asaT/asaP). */
    val perfil: PuppetPerfil
    val voa: Boolean

    init {
        val temAsa = names.contains("asaT") || names.contains("asaP")
        voa = voaDecl ?: temAsa
        val id = if (perfilDecl in PuppetPerfil.IDS) perfilDecl else PuppetPerfil.QUADRUPEDE_ID
        val estilo = if (id == PuppetPerfil.BIPEDE_ID) (estiloDecl ?: PuppetPerfil.estiloBipede(especie)) else estiloDecl
        val k0 = if (legUp[0] >= 0) 0 else -1
        val rest = if (k0 >= 0) hypot(footX0[0] - pivX[legUp[0]], footY0[0] - pivY[legUp[0]]) else 0f
        perfil = PuppetPerfil.of(id, estilo, voa, if (k0 >= 0) legLen1[0] + legLen2[0] else 0f, rest, amplitudeDecl)
    }

    /** Posição de mundo (px de arte) do pé da pata [leg] com as matrizes [xf] já resolvidas por [solve]; out[0]=x, out[1]=y. */
    fun footWorld(leg: Int, xf: FloatArray, out: FloatArray) {
        val l = legLow[leg]
        val o = l * 6
        out[0] = xf[o] * endX[l] + xf[o + 1] * endY[l] + xf[o + 4]
        out[1] = xf[o + 2] * endX[l] + xf[o + 3] * endY[l] + xf[o + 5]
    }

    /** Pé de repouso (px de arte) da pata [leg] (0 TP, 1 TL, 2 DP, 3 DL) e comprimentos dos 2 segmentos. */
    fun footRest(leg: Int): Pair<Float, Float> = footX0[leg] to footY0[leg]
    fun legReach(leg: Int): Float = legLen1[leg] + legLen2[leg]

    /** Matrizes por osso (a,b,c,d,tx,ty): x' = a x + b y + tx; y' = c x + d y + ty. */
    fun newTransforms() = FloatArray(boneCount * 6)

    /** Soma dos pesos de um ponto (para testes). */
    fun weightAt(bone: Int, x: Float, y: Float): Float = sampleBone(bone, x, y)

    private fun sampleBone(b: Int, x: Float, y: Float): Float {
        val fx = (x / grid - 0.5f).coerceIn(0f, (n - 1).toFloat())
        val fy = (y / grid - 0.5f).coerceIn(0f, (n - 1).toFloat())
        val c0 = fx.toInt().coerceAtMost(n - 2)
        val r0 = fy.toInt().coerceAtMost(n - 2)
        val tx = fx - c0
        val ty = fy - r0
        val a = w[b]
        val i = r0 * n + c0
        return (a[i] * (1 - tx) + a[i + 1] * tx) * (1 - ty) + (a[i + n] * (1 - tx) + a[i + n + 1] * tx) * ty
    }

    /** Até 4 ossos de maior peso no ponto (renormalizados). [idx] e [wt] precisam de 4 posições a partir de [off]. */
    fun sampleTop4(x: Float, y: Float, idx: IntArray, wt: FloatArray, off: Int) {
        var i0 = -1; var i1 = -1; var i2 = -1; var i3 = -1
        var w0 = 0f; var w1 = 0f; var w2 = 0f; var w3 = 0f
        for (b in 0 until boneCount) {
            val v = sampleBone(b, x, y)
            if (v <= w3) continue
            if (v > w0) { i3 = i2; w3 = w2; i2 = i1; w2 = w1; i1 = i0; w1 = w0; i0 = b; w0 = v }
            else if (v > w1) { i3 = i2; w3 = w2; i2 = i1; w2 = w1; i1 = b; w1 = v }
            else if (v > w2) { i3 = i2; w3 = w2; i2 = b; w2 = v }
            else { i3 = b; w3 = v }
        }
        val s = (w0 + w1 + w2 + w3).let { if (it > 1e-6f) it else 1f }
        idx[off] = if (i0 < 0) 0 else i0; wt[off] = w0 / s
        idx[off + 1] = if (i1 < 0) 0 else i1; wt[off + 1] = w1 / s
        idx[off + 2] = if (i2 < 0) 0 else i2; wt[off + 2] = w2 / s
        idx[off + 3] = if (i3 < 0) 0 else i3; wt[off + 3] = w3 / s
    }

    /** Resolve as matrizes dos ossos para a pose [p]. [xf] tem boneCount * 6 floats. */
    fun solve(p: PuppetPose, xf: FloatArray) {
        for (i in 0 until boneCount) {
            val par = parent[i]
            var pa = 1f; var pb = 0f; var pc = 0f; var pd = 1f; var ptx = 0f; var pty = 0f; var pang = 0f
            if (par >= 0) {
                val o = par * 6
                pa = xf[o]; pb = xf[o + 1]; pc = xf[o + 2]; pd = xf[o + 3]; ptx = xf[o + 4]; pty = xf[o + 5]
                pang = ang[par]
            }
            val px = pivX[i]; val py = pivY[i]
            val wx = pa * px + pb * py + ptx
            val wy = pc * px + pd * py + pty
            var a = 0f; var sx = 1f; var sy = 1f; var tx = 0f; var ty = 0f
            when (role[i]) {
                R_RAIZ -> { tx = p.shiftX; ty = -p.lift + p.crouch }
                R_TORSO -> {
                    a = kotlin.math.atan(p.lean) + p.pitch
                    sy = 1f + p.stretch
                    sx = 1f / (1f + p.stretch)
                    tx = p.sway
                    if (!hasChest) { // sem osso de peito (slime, bípedes simples): a barriga e a respiração escalam o próprio tronco
                        sx *= 1f + p.breath * 0.9f + p.belly
                        sy *= 1f + p.breath * 0.55f + p.belly * 0.45f
                    }
                }
                R_PEITO -> {
                    sx = 1f + p.breath * 0.9f + p.belly
                    sy = 1f + p.breath * 0.55f + p.belly * 0.45f
                }
                R_PESCOCO -> { a = p.neck; tx = p.headDx * 0.4f; ty = p.headDy * 0.4f }
                R_CABECA -> { a = p.headAng; tx = p.headDx * 0.6f; ty = p.headDy * 0.6f }
                R_CRINA -> a = p.mane
                R_ASA_T -> {
                    a = p.wingA - 0.55f * p.wingFold
                    val k = 1f - 0.2f * p.wingFold
                    // comprimento da asa (encurta na subida): a escala é ao longo do eixo da asa; a largura acompanha um pouco
                    sx = k * p.wingLen; sy = k * (1f + (p.wingLen - 1f) * 0.35f)
                }
                R_ASA_T2 -> a = p.wingTip - 0.25f * p.wingFold
                R_ASA_F -> {
                    a = -p.wingF + 0.45f * p.wingFold
                    val k = 1f - 0.15f * p.wingFold
                    sx = k * p.wingFLen; sy = k * (1f + (p.wingFLen - 1f) * 0.35f)
                }
                R_CAUDA1 -> a = p.tail1
                R_ASA_P -> {
                    a = p.wingA
                    sx = p.wingLen; sy = 1f + (p.wingLen - 1f) * 0.35f
                }
                R_ASA_L -> {
                    a = p.wingF
                    sx = p.wingFLen; sy = 1f + (p.wingFLen - 1f) * 0.35f
                }
                R_BASE -> { sx = 1f + p.baseSpread; sy = 1f - 0.5f * p.baseSpread }
                R_BRACO_S -> a = p.wingF
                R_CAUDA2 -> a = p.tail2
                R_CAUDA3 -> a = p.tail3
                R_CAUDA4 -> a = p.tail4
                else -> if (role[i] >= R_SEG0) {
                    a = p.seg[role[i] - R_SEG0]
                } else if (role[i] in R_LEG0 until R_ASA_P) {
                    val k = (role[i] - R_LEG0) / 2
                    if (legUp[k] < 0) { /* sem as patas no rig: nada */ }
                    else if ((role[i] - R_LEG0) % 2 == 0) {
                        // coxa: IK de 2 ossos com o pé no alvo do mundo; devolve o ângulo da coxa e guarda o da canela
                        a = solveLeg(k, wx, wy, pang, p)
                    } else a = legA2[k]
                }
            }
            if (ganho[i] != 1f) { a *= ganho[i]; sx = 1f + (sx - 1f) * ganho[i]; sy = 1f + (sy - 1f) * ganho[i] }
            val wa = pang + a
            val cs = cos(wa); val sn = sin(wa)
            val ma = cs * sx; val mb = -sn * sy; val mc = sn * sx; val md = cs * sy
            val o = i * 6
            xf[o] = ma; xf[o + 1] = mb; xf[o + 2] = mc; xf[o + 3] = md
            xf[o + 4] = wx + tx - (ma * px + mb * py)
            xf[o + 5] = wy + ty - (mc * px + md * py)
            ang[i] = wa
        }
    }

    /**
     * IK analítico de 2 ossos da pata [k]: o quadril está em ([hx],[hy]) (mundo, já com o movimento do tronco). O alvo do pé
     * é o pé de repouso + (footX, -footY - lift): o pé FICA NO CHÃO enquanto o corpo balança, e sai do chão com o pulo/voo;
     * com tuck > 0 vai para a posição recolhida (patas dobradas para trás). Fora de alcance a pata estica (o pé não chega).
     * Devolve o ângulo LOCAL da coxa e guarda o da canela em [legA2].
     */
    private fun solveLeg(k: Int, hx: Float, hy: Float, parentAng: Float, p: PuppetPose): Float {
        var tx = footX0[k] + p.footX[k]
        var ty = footY0[k] - p.footY[k] - p.lift
        val tk = p.tuck
        if (tk > 0f) {
            tx += (hx + tuckX[k] - tx) * tk
            ty += (hy + tuckY[k] - ty) * tk
        }
        val l1 = legLen1[k]; val l2 = legLen2[k]
        var dx = tx - hx; var dy = ty - hy
        var d = hypot(dx, dy)
        val dMax = (l1 + l2) * 0.9995f
        val dMin = abs(l1 - l2) + 0.5f
        if (d < 1e-3f) { dx = 0f; dy = 1f; d = 1e-3f }
        val dc = d.coerceIn(dMin, dMax)
        val base = atan2(dy, dx)
        val cosA = ((l1 * l1 + dc * dc - l2 * l2) / (2f * l1 * dc)).coerceIn(-1f, 1f)
        val al = kotlin.math.acos(cosA)
        val side = legSide[k]
        val th1 = base + side * al
        val kx = hx + l1 * cos(th1); val ky = hy + l1 * sin(th1)
        val fx = hx + dc * cos(base); val fy = hy + dc * sin(base)
        val th2 = atan2(fy - ky, fx - kx)
        legA2[k] = (th2 - legRest2[k]) - (th1 - legRest1[k])
        return (th1 - legRest1[k]) - parentAng
    }

    companion object {
        const val LEGS = 4
        private const val TUCK_REAR = 1.05f
        private const val TUCK_FRONT = 0.55f
        private val LEG_BONES = listOf("coxaTP", "canelaTP", "coxaTL", "canelaTL", "bracoDP", "antebracoDP", "bracoDL", "antebracoDL")
        private val LEG_BONES_B = listOf("coxaP", "canelaP", "coxaL", "canelaL")
        private const val R_ASA_P = 21
        private const val R_ASA_L = 22
        private const val R_BASE = 23
        private const val R_BRACO_S = 24
        private const val R_SEG0 = 25
        private const val R_LEG0 = 13
        private const val R_RAIZ = 0
        private const val R_TORSO = 1
        private const val R_PEITO = 2
        private const val R_PESCOCO = 3
        private const val R_CABECA = 4
        private const val R_CRINA = 5
        private const val R_ASA_T = 6
        private const val R_ASA_T2 = 7
        private const val R_ASA_F = 8
        private const val R_CAUDA1 = 9
        private const val R_CAUDA2 = 10
        private const val R_CAUDA3 = 11
        private const val R_CAUDA4 = 12
        private val ROLES = listOf("raiz", "torso", "peito", "pescoco", "cabeca", "crina", "asaT", "asaT2", "asaF", "cauda1", "cauda2", "cauda3", "cauda4") + LEG_BONES

        /** Papel de um osso pelo nome (-1 = osso sem movimento próprio, ex.: acessórios). */
        private fun roleOf(name: String): Int {
            val i = ROLES.indexOf(name)
            if (i >= 0) return i
            val b = LEG_BONES_B.indexOf(name)
            if (b >= 0) return R_LEG0 + b
            when (name) {
                "asaP" -> return R_ASA_P
                "asaL" -> return R_ASA_L
                "base" -> return R_BASE
                "bracoD" -> return R_BRACO_S
                "cauda" -> return R_CAUDA1
            }
            if (name.startsWith("corpo")) {
                val n = name.substring(5).toIntOrNull()
                if (n != null && n in 1..PuppetPose.SEGS) return R_SEG0 + n - 1
            }
            return -1
        }

        /** Lê o <skin>_rig.json e calcula os pesos. Null se o json é inválido. */
        fun parse(json: String, especie: String? = null): PuppetSkin? = try {
            build(json, especie)
        } catch (e: Exception) {
            null
        }

        private fun num(v: Any?): Float = (v as Number).toFloat()
        private fun pt(v: Any?): Pair<Float, Float> { val l = v as List<*>; return num(l[0]) to num(l[1]) }

        private fun build(json: String, especie: String?): PuppetSkin? {
            val root = MiniJson.parse(json) as? Map<*, *> ?: return null
            val tam = (root["tam"] as? Number)?.toInt() ?: 320
            val grid = (root["grade"] as? Number)?.toInt() ?: 4
            if (tam < 16 || grid < 1 || tam % grid != 0) return null
            val n = tam / grid
            val bones = root["ossos"] as? List<*> ?: return null
            val names = bones.map { (it as Map<*, *>)["nome"] as String }
            if (names.isEmpty() || names.toSet().size != names.size) return null
            val parent = IntArray(names.size)
            val pivX = FloatArray(names.size)
            val pivY = FloatArray(names.size)
            val endX = FloatArray(names.size) { Float.NaN }
            val endY = FloatArray(names.size) { Float.NaN }
            val bend = IntArray(names.size)
            val ganho = FloatArray(names.size) { 1f }
            val rigido = BooleanArray(names.size)
            for ((i, b) in bones.withIndex()) {
                b as Map<*, *>
                val pn = b["pai"] as? String
                parent[i] = if (pn == null) -1 else names.indexOf(pn)
                if (parent[i] >= i) return null // pais antes dos filhos
                val (x, y) = pt(b["pivo"])
                pivX[i] = x; pivY[i] = y
                if (b["ponta"] != null) { val (ex, ey) = pt(b["ponta"]); endX[i] = ex; endY[i] = ey }
                ganho[i] = (b["ganho"] as? Number)?.toFloat()?.coerceIn(0f, 2f) ?: 1f
                rigido[i] = b["rigido"] == true
                bend[i] = (b["dobra"] as? Number)?.toInt()?.coerceIn(-1, 1) ?: 0
            }
            val base = names.indexOf((root["base"] as? String) ?: "torso").let { if (it < 0) 0 else it }
            val regs = root["regioes"] as? List<*> ?: return null

            val label = IntArray(n * n) { base }
            val feather = FloatArray(names.size) { 5f }
            for (rg in regs) {
                rg as Map<*, *>
                val b = names.indexOf(rg["osso"] as String)
                if (b < 0) return null
                feather[b] = (rg["pena"] as? Number)?.toFloat() ?: 5f
                val polys = (rg["poligonos"] as? List<*>)?.map { poly -> (poly as List<*>).map { pt(it) } } ?: emptyList()
                val axis = (rg["eixo"] as? List<*>)?.map { pt(it) }
                val radius = (rg["raio"] as? Number)?.toFloat() ?: 0f
                for (r in 0 until n) for (c in 0 until n) {
                    val x = (c + 0.5f) * grid
                    val y = (r + 0.5f) * grid
                    var inside = false
                    for (poly in polys) if (inPoly(x, y, poly)) { inside = true; break }
                    if (!inside && axis != null) {
                        for (k in 0 until axis.size - 1) if (distSeg(x, y, axis[k], axis[k + 1]) <= radius) { inside = true; break }
                    }
                    if (inside) label[r * n + c] = b
                }
            }
            val w = Array(names.size) { b ->
                val a = FloatArray(n * n)
                for (i in a.indices) if (label[i] == b) a[i] = 1f
                blur(a, n, feather[b] / grid)
            }
            for (rg in regs) {
                rg as Map<*, *>
                val ramp = rg["rampa"] as? List<*> ?: continue
                val b = names.indexOf(rg["osso"] as String)
                val par = parent[b]
                if (par < 0 || rigido[b]) continue
                val r0 = num(ramp[0]); val r1 = num(ramp[1])
                for (r in 0 until n) for (c in 0 until n) {
                    val d = hypot((c + 0.5f) * grid - pivX[b], (r + 0.5f) * grid - pivY[b])
                    val keep = smooth01((d - r0) / (r1 - r0))
                    val i = r * n + c
                    val moved = w[b][i] * (1f - keep)
                    w[b][i] -= moved
                    w[par][i] += moved
                }
            }
            for (i in 0 until n * n) {
                var s = 0f
                for (b in names.indices) s += w[b][i]
                if (s < 1e-9f) { w[base][i] = 1f; continue }
                for (b in names.indices) w[b][i] /= s
            }
            return PuppetSkin(
                tam, names, parent, pivX, pivY, endX, endY, bend, grid, n, w,
                perfilDecl = root["perfil"] as? String, voaDecl = root["voa"] as? Boolean,
                estiloDecl = root["andar"] as? String, especie = especie,
                ganho = ganho, rigido = rigido, amplitudeDecl = PuppetAmplitude.fromJson(root["amplitude"] as? Map<*, *>),
            )
        }

        private fun smooth01(x: Float): Float { val k = x.coerceIn(0f, 1f); return k * k * (3f - 2f * k) }

        private fun inPoly(x: Float, y: Float, poly: List<Pair<Float, Float>>): Boolean {
            var inside = false
            var j = poly.size - 1
            for (i in poly.indices) {
                val (xi, yi) = poly[i]
                val (xj, yj) = poly[j]
                if ((yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi + 1e-12f) + xi) inside = !inside
                j = i
            }
            return inside
        }

        private fun distSeg(x: Float, y: Float, a: Pair<Float, Float>, b: Pair<Float, Float>): Float {
            val dx = b.first - a.first; val dy = b.second - a.second
            val l2 = dx * dx + dy * dy
            val t = (((x - a.first) * dx + (y - a.second) * dy) / (l2 + 1e-12f)).coerceIn(0f, 1f)
            return hypot(x - (a.first + t * dx), y - (a.second + t * dy))
        }

        /** Borrão gaussiano separável (borda replicada), sigma em células. */
        private fun blur(a: FloatArray, n: Int, sig: Float): FloatArray {
            if (sig < 0.3f) return a
            val r = kotlin.math.ceil(3f * sig).toInt()
            val k = FloatArray(2 * r + 1)
            var s = 0f
            for (i in k.indices) { val d = (i - r) / sig; k[i] = exp(-0.5f * d * d); s += k[i] }
            for (i in k.indices) k[i] /= s
            val tmp = FloatArray(n * n)
            for (y in 0 until n) for (x in 0 until n) {
                var acc = 0f
                for (i in k.indices) acc += k[i] * a[y * n + (x + i - r).coerceIn(0, n - 1)]
                tmp[y * n + x] = acc
            }
            val out = FloatArray(n * n)
            for (y in 0 until n) for (x in 0 until n) {
                var acc = 0f
                for (i in k.indices) acc += k[i] * tmp[(y + i - r).coerceIn(0, n - 1) * n + x]
                out[y * n + x] = acc
            }
            return out
        }
    }
}
