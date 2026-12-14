import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asSkiaBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.toComposeImageBitmap
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import br.casal.gastos.cenario.*
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.*
import org.jetbrains.skia.EncodedImageFormat
import org.jetbrains.skia.Image as SkImage
import java.awt.image.BufferedImage
import java.io.ByteArrayInputStream
import java.io.File
import javax.imageio.ImageIO

const val ASSETS = "/home/claude/controle-gastos/app/src/main/assets"
const val PX = 640
const val FPS = 20
val PASSO = (System.getenv("VIZ_PASSO") ?: "1").toInt()

fun bmp(path: String): ImageBitmap = SkImage.makeFromEncoded(File(path).readBytes()).toComposeImageBitmap()

class DiskPuppetFiles(val root: String) : PuppetFiles {
    override fun readText(path: String): String? = File("$root/$path").takeIf { it.exists() }?.readText()
    override fun loadImage(path: String): ImageBitmap? =
        File("$root/$path").takeIf { it.exists() }?.let { bmp(it.path) }
}

fun camadas(a: Ambiente): CenarioCamadas {
    val d = "$ASSETS/${CenarioCatalogo.def(a).pasta}"
    return CenarioCamadas(bmp("$d/bg.png"), bmp("$d/chao.png"), bmp("$d/meio.png"), bmp("$d/frente.png"))
}

fun render(w: Int, h: Int, bg: Color, draw: DrawScope.() -> Unit): BufferedImage {
    val bitmap = ImageBitmap(w, h)
    CanvasDrawScope().draw(Density(3f), LayoutDirection.Ltr, Canvas(bitmap), Size(w.toFloat(), h.toFloat())) {
        if (bg.alpha > 0f) drawRect(bg)
        draw()
    }
    val data = SkImage.makeFromBitmap(bitmap.asSkiaBitmap()).encodeToData(EncodedImageFormat.PNG)!!
    return ImageIO.read(ByteArrayInputStream(data.bytes))
}

/**
 * Simulação determinística do puppet + aura (a aura anda em passos de 1/20 s, como no app). O estado e o instante dele
 * vêm de [sched] (tempo local -> estado, t do clipe), igual ao MascotClipPlayer: loops dobram o tempo, one-shots voltam ao idle.
 */
class Sim(val sprite: PuppetSprite, val placement: PuppetPlacement, aura: MascotAura, val mood: MascotMood = MascotMood.HAPPY, val auraStep: Float = 1f / 20f) {
    val anim = PuppetAnimator(sprite.meta)
    val painter = PuppetPainter(sprite)
    val fx = AuraFx(aura, compact = false, reducedMotion = false, seed = 3).also { it.mood = mood }
    val mp = MascotPose()
    var absT = 0f
    private var auraAcc = 0f
    private val tam = sprite.meta.tam

    fun advance(to: Float, sched: (Float) -> Pair<String, Float>, t0: Float) {
        while (absT < to - 1e-4f) {
            val dt = minOf(1f / 60f, to - absT)
            absT += dt
            val (st, ts) = sched(absT - t0)
            anim.update(dt, st, ts)
            val g = PuppetLayout.fit(PX.toFloat(), PX.toFloat(), sprite.meta, placement)
            val liftPx = puppetLiftPx(anim.pose, mp, g.scale, tam)
            fx.setLift(liftPx)
            auraAcc += dt
            if (auraAcc >= auraStep - 1e-4f) { fx.update(auraAcc, liftPx); auraAcc = 0f }
        }
    }

    fun DrawScope.puppet(luz: LuzCena?) {
        drawPuppet(painter, anim.pose, anim.state, anim.stateTime, anim.clock, -1f, mp, fx, false, false, placement = placement, luz = luz)
    }
}

/** Estado e instante do clipe [name] no tempo local [tl] (s), como o player do app. */
fun sched(name: String): (Float) -> Pair<String, Float> {
    val d = PuppetStates.duration(name)
    return if (MascotClipNames.isLoop(name)) { tl -> name to (tl % d) }
    else { tl -> if (tl < d) name to tl else MascotClipNames.IDLE to (tl - d) }
}

/** Quadro completo no mesmo caminho do app: cenário (trás) -> puppet com luz -> cenário (frente). */
fun cena(sim: Sim, amb: Ambiente?, cam: CenarioCamadas?, per: PeriodoDia, t: Float, ciclo: Float, fundo: Color): BufferedImage =
    render(PX, PX, fundo) {
        val def = amb?.let { CenarioCatalogo.def(it) }
        if (def != null) drawCenario(def, cam, per, t, ciclo, Offset.Zero, frente = false)
        val luz = amb?.let { luzCena(it, per, t, ciclo) }
        with(sim) { puppet(luz) }
        if (def != null) drawCenario(def, cam, per, t, ciclo, Offset.Zero, frente = true)
    }

fun save(img: BufferedImage, f: File) { f.parentFile.mkdirs(); ImageIO.write(img, "png", f) }

fun mix(a: BufferedImage, b: BufferedImage, k: Float): BufferedImage {
    val o = BufferedImage(a.width, a.height, BufferedImage.TYPE_INT_RGB)
    val pa = a.getRGB(0, 0, a.width, a.height, null, 0, a.width)
    val pb = b.getRGB(0, 0, a.width, a.height, null, 0, a.width)
    val r = IntArray(pa.size)
    val ik = 1f - k
    for (i in pa.indices) {
        val x = pa[i]; val y = pb[i]
        val rr = (((x shr 16) and 255) * ik + ((y shr 16) and 255) * k).toInt()
        val gg = (((x shr 8) and 255) * ik + ((y shr 8) and 255) * k).toInt()
        val bb = ((x and 255) * ik + (y and 255) * k).toInt()
        r[i] = (rr shl 16) or (gg shl 8) or bb
    }
    o.setRGB(0, 0, a.width, a.height, r, 0, a.width)
    return o
}

/**
 * Gera [n] quadros de [estado] (opcionalmente num cenário), a 20 fps. Loops: ciclos que fecham (as [k] primeiras posições
 * são fundidas com a continuação do final, pois o relógio livre da respiração/cauda/aura não é periódico). Salva PNG em [dir].
 */
fun gerar(
    sprite: PuppetSprite, aura: MascotAura, dir: File, estado: String, n: Int,
    amb: Ambiente?, per: PeriodoDia, cam: CenarioCamadas?, ciclo: Float, fecha: Boolean,
) {
    val sim = Sim(sprite, CenarioGeom.PUPPET, aura)
    sim.advance(1.4f, sched("idle"), 0f)
    val t0 = sim.absT
    val sc = sched(estado)
    val fundo = if (amb == null) Color(0xFF0E0E12) else Color.Black
    val k = if (fecha) 8 else 0
    val extra = ArrayList<BufferedImage>()
    val ini = ArrayList<BufferedImage>()
    for (i in 0 until n + k) {
        val tl = i / FPS.toFloat()
        sim.advance(t0 + tl, sc, t0)
        if (i % PASSO != 0 && i < n && i >= k) continue
        val im = cena(sim, amb, cam, per, tl % ciclo, ciclo, fundo)
        if (i >= n) { extra.add(im); continue }
        if (i < k) ini.add(im)
        save(im, File(dir, "%03d.png".format(i)))
    }
    for (j in 0 until k) {
        if (j >= ini.size || j >= extra.size) break
        // quadro j = da continuação do final para o começo: sem salto ao voltar ao quadro 0
        save(mix(extra[j], ini[j], (j + 1f) / (k + 1f)), File(dir, "%03d.png".format(j)))
    }
}

// ---------------------------------------------------------------------------------------------------------------------
// Andar e voar: quadros a 30 fps, loop fechado, direita/esquerda, sem cenário e com o Lazer (tarde); clipes de virada.
// ---------------------------------------------------------------------------------------------------------------------
const val GFPS = 30

/** Piso rolante: marcas no chão (periódicas no ciclo) que passam na velocidade do pé de apoio/voo; mostra o pé parado no mundo. */
fun DrawScope.piso(g: PuppetGeometry, scrollArt: Float, periodArt: Float, espelha: Boolean, cenario: Boolean) {
    val w = size.width
    val s = g.scale
    // faixa de chão (sem cenário): degradê escuro do pé para baixo + linha do chão
    if (!cenario) {
        drawRect(Brush.verticalGradient(listOf(Color(0xFF1B1B27), Color(0xFF101018)), startY = g.feetY - 6f, endY = size.height), topLeft = Offset(0f, g.feetY - 6f))
        drawLine(Color(0xFF3A3A55), Offset(0f, g.feetY), Offset(w, g.feetY), strokeWidth = 1.5f)
    }
    val rows = floatArrayOf(0f, 20f, 46f, 80f)
    val fac = floatArrayOf(1f, 1.25f, 1.7f, 2.3f)
    for (r in rows.indices) {
        val f = fac[r]
        val y = g.feetY + rows[r] * (size.height / 640f) + (if (r == 0) 3f else 0f)
        val pitch = periodArt * f * s
        if (pitch < 4f) continue
        val off = -scrollArt * f * s
        val k0 = Math.floor(((0f - off) / pitch).toDouble()).toInt() - 1
        val k1 = Math.ceil(((w - off) / pitch).toDouble()).toInt() + 1
        for (k in k0..k1) {
            val x0 = off + k * pitch
            val x = if (espelha) w - x0 else x0
            val big = if (k % 3 == 0) 1.4f else 1f
            val rx = (6f + 5f * r) * big * (size.height / 640f)
            val ry = rx * 0.30f
            val base = if (cenario) Color(0xFF241420).copy(alpha = 0.62f) else Color(0xFF7F96C4).copy(alpha = 0.55f - 0.07f * r)
            val hi = if (cenario) Color(0xFFF4DDB0).copy(alpha = 0.55f) else Color(0xFFD5E0FF).copy(alpha = 0.55f - 0.08f * r)
            withTransform({ translate(x, y); scale(1f, ry / rx, Offset.Zero) }) { drawCircle(base, rx, Offset.Zero) }
            withTransform({ translate(x - rx * 0.12f, y - ry * 0.45f); scale(1f, 0.28f, Offset.Zero) }) { drawCircle(hi, rx * 0.62f, Offset.Zero) }
            if (r == 0 && k % 2 == 0) drawLine(if (cenario) Color(0xFFFFE9C0).copy(alpha = 0.8f) else Color(0xFFE2EAFF).copy(alpha = 0.85f), Offset(x, y - 7f), Offset(x, y + 8f), strokeWidth = 2.5f, cap = StrokeCap.Round)
        }
    }
}

class GaitSpec(val estado: String, val dir: Int, val amb: Ambiente?)

/** Sim do andar/voar + quadro. [tl] = tempo desde o início da gravação (ciclo no estado = tl mod T). */
class GaitRun(val spec: GaitSpec, sprite: PuppetSprite, aura: MascotAura) {
    val sim = Sim(sprite, CenarioGeom.PUPPET, aura, auraStep = 1f / GFPS)
    val T = PuppetStates.duration(spec.estado)
    val cam = spec.amb?.let { camadas(it) }
    var t0 = 0f
    var t1 = 0f
    val per = PeriodoDia.TARDE

    init {
        sim.anim.setFlip(spec.dir < 0)
        sim.advance(1.2f, sched("idle"), 0f)
        t0 = sim.absT
        // aquece: 3 ciclos no estado (as molas do corpo e a mistura decaem; o ciclo é periódico)
        val sc = sched(spec.estado)
        sim.advance(t0 + 3f * T, sc, t0)
        t1 = sim.absT
    }

    /** Avança até o instante tl (desde t1) e devolve o quadro. */
    fun frame(tl: Float, ciclo: Float): BufferedImage {
        sim.advance(t1 + tl, sched(spec.estado), t0)
        val g = PuppetLayout.fit(PX.toFloat(), PX.toFloat(), sim.sprite.meta, sim.placement)
        val st = sim.anim.stateTime
        val scroll = PuppetGait.scroll(spec.estado, st)
        val per0 = PuppetGait.floorPeriod(spec.estado)
        val amb = spec.amb
        val fundo = if (amb == null) Color(0xFF0E0E12) else Color.Black
        val def = amb?.let { CenarioCatalogo.def(it) }
        val tc = tl % ciclo
        return render(PX, PX, fundo) {
            if (def != null) drawCenario(def, cam, per, tc, ciclo, Offset.Zero, frente = false)
            piso(g, scroll, per0, sim.anim.pose.flipDisp < 0f, amb != null)
            val luz = amb?.let { luzCena(it, per, tc, ciclo) }
            with(sim) { puppet(luz) }
            if (def != null) drawCenario(def, cam, per, tc, ciclo, Offset.Zero, frente = true)
        }
    }

    /** Posição de tela dos 4 pés (pé de repouso deformado) neste instante; x,y por pata (TP, TL, DP, DL). */
    fun feetScreen(): FloatArray {
        val g = PuppetLayout.fit(PX.toFloat(), PX.toFloat(), sim.sprite.meta, sim.placement)
        val out = FloatArray(8)
        val tmp = FloatArray(2)
        g.flip = if (sim.anim.pose.flipDriven) sim.anim.pose.flipDisp else 1f
        g.gsx = sim.anim.pose.turn
        for (k in 0 until 4) {
            val (fx, fy) = sim.sprite.rig!!.footRest(k)
            sim.painter.rig.mapPoint(fx, fy, sim.anim.pose, g, tmp)
            out[k * 2] = tmp[0]; out[k * 2 + 1] = tmp[1]
        }
        return out
    }
}

/**
 * Gera o clipe de ciclo fechado de [spec]: [n] quadros (loop) com o fecho por mistura das [k] primeiras posições com a
 * continuação do final (a aura e o piscar são livres). Também grava os pés de cada quadro em feet.json.
 */
fun gerarGait(sprite: PuppetSprite, aura: MascotAura, dir: File, spec: GaitSpec, n: Int, ciclo: Float, fecha: Boolean) {
    val run = GaitRun(spec, sprite, aura)
    val k = if (fecha) 8 else 0
    val extra = ArrayList<BufferedImage>()
    val ini = ArrayList<BufferedImage>()
    val feet = StringBuilder("[")
    for (i in 0 until n + k) {
        val im = run.frame(i / GFPS.toFloat(), ciclo)
        if (i < n) feet.append(if (i > 0) "," else "").append(run.feetScreen().joinToString(",", "[", "]"))
        if (i >= n) { extra.add(im); continue }
        if (i < k) ini.add(im)
        save(im, File(dir, "%03d.png".format(i)))
    }
    for (j in 0 until k) {
        if (j >= ini.size || j >= extra.size) break
        save(mix(extra[j], ini[j], (j + 1f) / (k + 1f)), File(dir, "%03d.png".format(j)))
    }
    File(dir, "feet.json").writeText(feet.append("]").toString())
}

/**
 * Clipe de virada: a gravação começa no instante [start] (quadros desde o início do loop, ciclo do estado e do cenário em
 * fase) olhando para [spec].dir; em [start] manda virar. Grava [n] quadros (a partir do quadro [start] do loop do destino).
 */
fun gerarVirada(sprite: PuppetSprite, aura: MascotAura, dir: File, spec: GaitSpec, start: Int, n: Int, ciclo: Float) {
    val run = GaitRun(spec, sprite, aura)
    val tStart = start / GFPS.toFloat()
    run.sim.advance(run.t1 + tStart, sched(spec.estado), run.t0)
    run.sim.anim.setFlip(spec.dir > 0)       // vira para o lado oposto
    for (i in 0 until n) {
        val tl = tStart + i / GFPS.toFloat()
        val im = run.frame(tl, ciclo)
        save(im, File(dir, "%03d.png".format(i)))
    }
}

fun main(args: Array<String>) {
    val out = File(args[0]).also { it.mkdirs() }
    val modo = args.getOrElse(1) { "piloto" }
    val sprite = PuppetSprite.load(DiskPuppetFiles(ASSETS), "dragao", "negro") ?: error("puppet nao carregou")
    val aura = MascotAura.padraoPara("dragao", "negro")
    val so = System.getenv("VIZ_SO")?.split(",")
    val cams = Ambiente.entries.associateWith { camadas(it) }

    if (modo == "piloto") {
        // a) os 13 estados sem cenário (aura DRACONICA sobre fundo escuro)
        for (st in MascotClipNames.ALL) {
            if (so != null && "est:$st" !in so && "est" !in so) continue
            val d = PuppetStates.duration(st)
            val loop = MascotClipNames.isLoop(st)
            val n = when {
                st == MascotClipNames.SLEEP -> 100
                loop -> 80
                else -> minOf(80, ((d + 0.5f) * FPS).toInt())
            }
            gerar(sprite, aura, File(out, "estados/$st"), st, n, null, PeriodoDia.TARDE, null, 4f, loop)
            println("estado $st: $n quadros (loop=$loop)")
        }
        // b/c) cenários: idle (4 + lazer noite) e feliz (4), 4 s que fecham (ciclo do cenário = 4 s)
        val jobs = Ambiente.entries.map { Triple(it.name.lowercase(), it, PeriodoDia.TARDE) } + Triple("lazer_noite", Ambiente.LAZER, PeriodoDia.NOITE)
        for ((nome, amb, per) in jobs) {
            for (st in listOf("idle", "feliz")) {
                if (st == "feliz" && nome == "lazer_noite") continue
                if (so != null && "cen:$nome:$st" !in so && "cen" !in so) continue
                gerar(sprite, aura, File(out, "cenarios/${nome}_$st"), st, 80, amb, per, cams[amb], 4f, true)
                println("cenario $nome $st")
            }
        }
    }
    if (modo == "gait") {
        // VIZ_JOBS = lista "estado:dir:cen[:turn=start]" separada por vírgulas; dir d|e; cen sem|lazer
        val jobs = (System.getenv("VIZ_JOBS") ?: "").split(",").filter { it.isNotBlank() }
        for (job in jobs) {
            val p = job.split(":")
            val est = if (p[0] == "andar") MascotClipNames.WALK else MascotClipNames.FLY
            val dir = if (p[1] == "d") 1 else -1
            val amb = if (p[2] == "lazer") Ambiente.LAZER else null
            val T = PuppetStates.duration(est)
            val cicloFrames = Math.round(T * GFPS)
            // com cenário: o loop dura o ciclo do cenário (2 passos / 1 voo); sem cenário: 1 ciclo
            val nLoop = if (amb != null && est == MascotClipNames.WALK) cicloFrames * 2 else cicloFrames
            val ciclo = if (amb != null) nLoop / GFPS.toFloat() else (nLoop / GFPS.toFloat()).let { if (it < 1f) 4f else it }
            val spec = GaitSpec(est, dir, amb)
            val nome = "${p[0]}_${p[1]}_${p[2]}"
            if (p.size > 3 && p[3].startsWith("v")) {
                val start = p[3].substring(1).toInt()
                gerarVirada(sprite, aura, File(out, "virada/${nome}_v$start"), spec, start, 10, ciclo)
                println("virada $nome start=$start")
            } else {
                gerarGait(sprite, aura, File(out, "gait/$nome"), spec, nLoop, ciclo, true)
                println("gait $nome n=$nLoop ciclo=$ciclo")
            }
        }
    }
    println("ok")
}
