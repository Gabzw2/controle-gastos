package br.casal.gastos.mascot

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
    private val grid: Int,
    private val n: Int,
    /** pesos[osso][celula], celula = r * n + c, centro da célula em ((c+.5)*grid, (r+.5)*grid). */
    private val w: Array<FloatArray>,
) {
    val boneCount: Int get() = names.size
    fun boneName(i: Int) = names[i]
    fun index(name: String): Int = names.indexOf(name)
    fun pivot(i: Int): Pair<Float, Float> = pivX[i] to pivY[i]

    private val role = IntArray(names.size) { ROLES.indexOf(names[it]) }
    private val ang = FloatArray(names.size)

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
                R_RAIZ -> ty = -p.lift
                R_TORSO -> {
                    a = kotlin.math.atan(p.lean)
                    sy = 1f + p.stretch
                    sx = 1f / (1f + p.stretch)
                    tx = p.sway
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
                    sx = k; sy = k
                }
                R_ASA_T2 -> a = p.wingTip - 0.25f * p.wingFold
                R_ASA_F -> {
                    a = -p.wingF + 0.45f * p.wingFold
                    val k = 1f - 0.15f * p.wingFold
                    sx = k; sy = k
                }
                R_CAUDA1 -> a = p.tail1
                R_CAUDA2 -> a = p.tail2
                R_CAUDA3 -> a = p.tail3
                R_CAUDA4 -> a = p.tail4
            }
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

    companion object {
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
        private val ROLES = listOf("raiz", "torso", "peito", "pescoco", "cabeca", "crina", "asaT", "asaT2", "asaF", "cauda1", "cauda2", "cauda3", "cauda4")

        /** Lê o <skin>_rig.json e calcula os pesos. Null se o json é inválido. */
        fun parse(json: String): PuppetSkin? = try {
            build(json)
        } catch (e: Exception) {
            null
        }

        private fun num(v: Any?): Float = (v as Number).toFloat()
        private fun pt(v: Any?): Pair<Float, Float> { val l = v as List<*>; return num(l[0]) to num(l[1]) }

        private fun build(json: String): PuppetSkin? {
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
            for ((i, b) in bones.withIndex()) {
                b as Map<*, *>
                val pn = b["pai"] as? String
                parent[i] = if (pn == null) -1 else names.indexOf(pn)
                if (parent[i] >= i) return null // pais antes dos filhos
                val (x, y) = pt(b["pivo"])
                pivX[i] = x; pivY[i] = y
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
                if (par < 0) continue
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
            return PuppetSkin(tam, names, parent, pivX, pivY, grid, n, w)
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
