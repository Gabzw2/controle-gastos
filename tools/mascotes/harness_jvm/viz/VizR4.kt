import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.asSkiaBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.toComposeImageBitmap
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import br.casal.gastos.cenario.*
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.*
import org.jetbrains.skia.EncodedImageFormat
import org.jetbrains.skia.Image as SkImage
import java.awt.image.BufferedImage
import java.io.ByteArrayInputStream
import java.io.File
import javax.imageio.ImageIO

/*
 * Harness da rodada 4 (JVM headless, código REAL do app): simula locomoção + câmera + puppet + aura + estações e gera
 *  - clipes webm da prévia (pagina/piloto): estados parados no lugar (laço fechado), Andar/Voar com o percurso completo
 *    (ida e volta, laço fechado), e "sem cenário" (aura sobre fundo escuro, piso rolante);
 *  - as provas (ver Provas.kt).
 * Uso: java -cp "$(cat vizcp.txt)" VizR4Kt <saida> clipes   (variáveis VIZ_CEN, VIZ_EST, VIZ_ESTADOS, VIZ_PX, VIZ_FPS, VIZ_CRF)
 */
const val ASSETS = "/home/claude/controle-gastos/app/src/main/assets"
const val CICLO = 24f

fun bmp(path: String): ImageBitmap = SkImage.makeFromEncoded(File(path).readBytes()).toComposeImageBitmap()

class DiskPuppetFiles(val root: String) : PuppetFiles {
    override fun readText(path: String): String? = File("$root/$path").takeIf { it.exists() }?.readText()
    override fun loadImage(path: String): ImageBitmap? = File("$root/$path").takeIf { it.exists() }?.let { bmp(it.path) }
}

private val CAMADAS = HashMap<Ambiente, CenarioCamadas>()
fun camadas(a: Ambiente): CenarioCamadas = CAMADAS.getOrPut(a) {
    val d = "$ASSETS/${CenarioCatalogo.def(a).pasta}"
    CenarioCamadas(bmp("$d/longe.png"), bmp("$d/fundo.png"), bmp("$d/chao.png"), bmp("$d/meio.png"), bmp("$d/frente.png"))
}

fun render(w: Int, h: Int, bg: Color, draw: DrawScope.() -> Unit): BufferedImage {
    val bitmap = ImageBitmap(w, h)
    CanvasDrawScope().draw(Density(3f), LayoutDirection.Ltr, Canvas(bitmap), Size(w.toFloat(), h.toFloat())) {
        if (bg.alpha > 0f) drawRect(bg)
        draw()
    }
    // leitura direta dos pixels (a codificação PNG do skia custava ~600 ms por quadro)
    val sk = bitmap.asSkiaBitmap()
    val info = org.jetbrains.skia.ImageInfo(w, h, org.jetbrains.skia.ColorType.BGRA_8888, org.jetbrains.skia.ColorAlphaType.PREMUL)
    val bytes = sk.readPixels(info, w * 4, 0, 0) ?: error("readPixels")
    val img = BufferedImage(w, h, BufferedImage.TYPE_INT_RGB)
    val px = IntArray(w * h)
    var j = 0
    for (i in px.indices) {
        px[i] = ((bytes[j + 2].toInt() and 255) shl 16) or ((bytes[j + 1].toInt() and 255) shl 8) or (bytes[j].toInt() and 255)
        j += 4
    }
    img.setRGB(0, 0, w, h, px, 0, w)
    return img
}

/** PPM cru (rápido de gravar; o ffmpeg lê direto). */
fun salvarPPM(img: BufferedImage, f: File) {
    f.parentFile.mkdirs()
    val w = img.width; val h = img.height
    val px = img.getRGB(0, 0, w, h, null, 0, w)
    val buf = ByteArray(w * h * 3)
    for (i in px.indices) { buf[i * 3] = (px[i] shr 16).toByte(); buf[i * 3 + 1] = (px[i] shr 8).toByte(); buf[i * 3 + 2] = px[i].toByte() }
    f.outputStream().buffered().use { it.write("P6\n$w $h\n255\n".toByteArray()); it.write(buf) }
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

/** Estado e instante do clipe [name] no tempo local [tl] (s), como o player do app: loops dobram, one-shots voltam ao idle. */
fun sched(name: String): (Float) -> Pair<String, Float> {
    val d = PuppetStates.duration(name)
    return if (MascotClipNames.isLoop(name)) { tl -> name to (tl % d) }
    else { tl -> if (tl < d) name to tl else MascotClipNames.IDLE to (tl - d) }
}

/** Simulação do dragão no mundo: locomoção + câmera + puppet + aura + estações, a 60 Hz de passo fixo (mesma lógica do MascotView). */
class MundoRun(val sprite: PuppetSprite, val amb: Ambiente, val per: PeriodoDia, aura: MascotAura, var est: Estacao, val px: Int) {
    val meta = sprite.meta
    val anim = PuppetAnimator(meta)
    val painter = PuppetPainter(sprite)
    val fx = AuraFx(aura, compact = false, reducedMotion = false, seed = 3).also { it.mood = MascotMood.HAPPY }
    val mp = MascotPose()
    val loco = Locomocao()
    val camera = CameraCena()
    val def = CenarioCatalogo.def(amb)
    val cam = camadas(amb)
    val cena = EstacaoCena(EstacaoFade(est))
    var absT = 0f
    private var auraAcc = 0f
    private var lastTs = 0f
    private var lastEstado = ""
    var flips = 0

    fun posicionar(x: Float, esquerda: Boolean) {
        loco.teleportar(x); loco.esquerda = esquerda; anim.setFlip(esquerda)
        camera.centrar(loco.x, Mundo.Y_CHAO - 70f)
    }

    fun passo(dt: Float, estado: String, ts: Float) {
        absT += dt
        val dAnim = if (estado == lastEstado) Locomocao.dtCiclo(lastTs, ts, PuppetStates.duration(estado)) else 0f
        lastEstado = estado; lastTs = ts
        val antes = loco.esquerda
        loco.atualizar(dt, dAnim, estado, false, anim.mezcla)
        if (loco.esquerda != antes) flips++
        anim.setFlip(loco.esquerda)
        anim.update(dt, estado, ts)
        anim.pose.lift += loco.elevacaoSprite()
        val liftMundo = (anim.pose.lift * CenarioGeom.ESCALA_SPRITE).coerceAtLeast(0f)
        camera.atualizar(dt, loco.x, Mundo.Y_CHAO - liftMundo - 70f, false)
        val g = PuppetLayout.fit(px.toFloat(), px.toFloat(), meta, CenarioGeom.placement(camera, loco.x))
        val liftPx = puppetLiftPx(anim.pose, mp, g.scale, meta.tam)
        fx.setLift(liftPx)
        auraAcc += dt
        if (auraAcc >= 1f / 20f - 1e-4f) { fx.update(auraAcc, liftPx); auraAcc = 0f }
    }

    fun avancar(ate: Float, estadoDe: (Float) -> Pair<String, Float>, t0: Float) {
        while (absT < ate - 1e-4f) {
            val dt = minOf(1f / 60f, ate - absT)
            val (st, ts) = estadoDe(absT + dt - t0)
            passo(dt, st, ts)
        }
    }

    /** Desenha o quadro atual (a ordem do app: mundo atrás, dragão com luz, estação/frente por cima). */
    fun DrawScope.cenaAtual(t: Float, ciclo: Float) {
        val tc = t % ciclo
        val pl = CenarioGeom.placement(camera, loco.x)
        cena.dragaoX = loco.x; cena.dragaoY = Mundo.Y_CHAO - loco.altitude; cena.olhaDireita = !loco.esquerda
        drawMundo(def, cam, per, tc, ciclo, camera, frente = false, estacoes = cena)
        val luz = est.ajusteLuz(luzCena(amb, per, tc, ciclo, false, PosicaoNoMundo(loco.x, loco.altitude, camera.x)))
        drawPuppet(painter, anim.pose, anim.state, anim.stateTime, anim.clock, -1f, mp, fx, false, false, placement = pl, luz = luz)
        drawMundo(def, cam, per, tc, ciclo, camera, frente = true, estacoes = cena)
    }

    fun quadro(t: Float, ciclo: Float = CICLO): BufferedImage = render(px, px, Color.Black) { cenaAtual(t, ciclo) }
}

fun clipe(nome: String, vel: Float): (Float) -> Pair<String, Float> {
    val d = PuppetStates.duration(nome)
    return { tl -> nome to ((tl * vel) % d) }
}

// ---------------------------------------------------------------------------------------------------------------------
// "Sem cenário": aura sobre fundo escuro (como no piloto antigo); Andar/Voar com o piso rolante.
// ---------------------------------------------------------------------------------------------------------------------
fun DrawScope.piso(g: PuppetGeometry, scrollArt: Float, periodArt: Float, espelha: Boolean) {
    val w = size.width
    val s = g.scale
    drawRect(Brush.verticalGradient(listOf(Color(0xFF1B1B27), Color(0xFF101018)), startY = g.feetY - 6f, endY = size.height), topLeft = Offset(0f, g.feetY - 6f))
    drawLine(Color(0xFF3A3A55), Offset(0f, g.feetY), Offset(w, g.feetY), strokeWidth = 1.5f)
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
            val base = Color(0xFF7F96C4).copy(alpha = 0.55f - 0.07f * r)
            val hi = Color(0xFFD5E0FF).copy(alpha = 0.55f - 0.08f * r)
            withTransform({ translate(x, y); scale(1f, ry / rx, Offset.Zero) }) { drawCircle(base, rx, Offset.Zero) }
            withTransform({ translate(x - rx * 0.12f, y - ry * 0.45f); scale(1f, 0.28f, Offset.Zero) }) { drawCircle(hi, rx * 0.62f, Offset.Zero) }
            if (r == 0 && k % 2 == 0) drawLine(Color(0xFFE2EAFF).copy(alpha = 0.85f), Offset(x, y - 7f), Offset(x, y + 8f), strokeWidth = 2.5f, cap = StrokeCap.Round)
        }
    }
}

class SemRun(val sprite: PuppetSprite, aura: MascotAura, val px: Int, val estado: String, esquerda: Boolean) {
    val anim = PuppetAnimator(sprite.meta)
    val painter = PuppetPainter(sprite)
    val fx = AuraFx(aura, compact = false, reducedMotion = false, seed = 3).also { it.mood = MascotMood.HAPPY }
    val mp = MascotPose()
    val placement = CenarioGeom.PUPPET
    var absT = 0f
    private var auraAcc = 0f
    var t0 = 0f
    val gait = estado == MascotClipNames.WALK || estado == MascotClipNames.FLY
    private val sc = sched(estado)

    init {
        anim.setFlip(esquerda)
        avancar(1.2f, sched("idle"), 0f)
        t0 = absT
        if (gait) avancar(t0 + 3f * PuppetStates.duration(estado), sc, t0) // aquece: molas e mistura decaem
        t0 = if (gait) t0 else t0
    }

    fun avancar(ate: Float, f: (Float) -> Pair<String, Float>, tb: Float) {
        while (absT < ate - 1e-4f) {
            val dt = minOf(1f / 60f, ate - absT)
            absT += dt
            val (st, ts) = f(absT - tb)
            anim.update(dt, st, ts)
            val g = PuppetLayout.fit(px.toFloat(), px.toFloat(), sprite.meta, placement)
            val liftPx = puppetLiftPx(anim.pose, mp, g.scale, sprite.meta.tam)
            fx.setLift(liftPx)
            auraAcc += dt
            if (auraAcc >= 1f / 20f - 1e-4f) { fx.update(auraAcc, liftPx); auraAcc = 0f }
        }
    }

    /** [tl] = tempo desde o início do laço (depois do aquecimento). */
    fun quadro(tl: Float, base: Float): BufferedImage {
        avancar(base + tl, sc, t0)
        val g = PuppetLayout.fit(px.toFloat(), px.toFloat(), sprite.meta, placement)
        val scroll = PuppetGait.scroll(estado, anim.stateTime)
        val per0 = PuppetGait.floorPeriod(estado)
        return render(px, px, Color(0xFF0E0E12)) {
            if (gait) piso(g, scroll, per0, anim.pose.flipDisp < 0f)
            drawPuppet(painter, anim.pose, anim.state, anim.stateTime, anim.clock, -1f, mp, fx, false, false, placement = placement, luz = null)
        }
    }
}

// ---------------------------------------------------------------------------------------------------------------------
// Clipes
// ---------------------------------------------------------------------------------------------------------------------
val FPS_PAD = (System.getenv("VIZ_FPS") ?: "12").toFloat()
val CRF = System.getenv("VIZ_CRF") ?: "36"
const val TAIL = 6

/** Onde o dragão fica nos estados parados (x do mundo), por cenário: um ponto bonito perto de um adereço. */
val X_PARADO = mapOf("trabalho" to 420f, "lazer" to 560f, "casa" to 330f, "comer" to 600f)

fun encode(dir: File, saida: File, fps: Float) {
    saida.parentFile.mkdirs()
    val cmd = listOf(
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", "%.5f".format(java.util.Locale.ROOT, fps), "-i", "${dir.path}/%03d.ppm",
        "-c:v", "libvpx-vp9", "-crf", CRF, "-b:v", "0", "-pix_fmt", "yuv420p", "-g", "12", "-deadline", "good", "-cpu-used", "4",
        "-row-mt", "1", "-threads", "2", "-an", saida.path,
    )
    val p = ProcessBuilder(cmd).redirectErrorStream(true).start()
    val out = p.inputStream.bufferedReader().readText()
    if (p.waitFor() != 0) error("ffmpeg falhou: $out")
    dir.listFiles()?.forEach { it.delete() }; dir.delete()
}

/** Fecha o laço: os [TAIL] primeiros quadros recebem a mistura com a continuação do final (aura/partículas não são periódicas). */
fun fechar(frames: List<BufferedImage>, n: Int, dir: File) {
    for (i in 0 until n) {
        val im = if (i < TAIL && n + i < frames.size) mix(frames[n + i], frames[i], (i + 1f) / (TAIL + 1f)) else frames[i]
        salvarPPM(im, File(dir, "%03d.ppm".format(i)))
    }
}

class Resultado(val n: Int, val fps: Float)

fun clipeParado(sprite: PuppetSprite, aura: MascotAura, nomeCen: String, amb: Ambiente, per: PeriodoDia, est: Estacao,
                estado: String, esquerda: Boolean, px: Int, tmp: File): Resultado {
    val run = MundoRun(sprite, amb, per, aura, est, px)
    run.posicionar(X_PARADO[nomeCen.removeSuffix("_noite")] ?: Mundo.X_CENTRO, esquerda)
    run.avancar(1.4f, sched("idle"), 0f)
    val t0 = run.absT
    val d = PuppetStates.duration(estado)
    val loop = MascotClipNames.isLoop(estado)
    val dLoop = if (loop) d else d + 0.5f
    val n = Math.round(dLoop * FPS_PAD)
    val sc = sched(estado)
    val frames = ArrayList<BufferedImage>()
    for (i in 0 until n + TAIL) {
        val tl = i * dLoop / n
        run.avancar(t0 + tl, sc, t0)
        // as primeiras posições só valem para a mistura; as demais só precisam existir uma vez
        frames.add(run.quadro(tl))
    }
    tmp.mkdirs(); fechar(frames, n, tmp)
    return Resultado(n, n / dLoop)
}

/** Percurso: mede o período da ida e volta (do 2º giro em X_MIN ao 4º), depois grava um período + continuação. */
fun medirPeriodo(sprite: PuppetSprite, aura: MascotAura, amb: Ambiente, per: PeriodoDia, est: Estacao, estado: String): Pair<Float, Float> {
    val run = MundoRun(sprite, amb, per, aura, est, 64)
    run.posicionar(Mundo.X_MIN, false)
    run.avancar(1.2f, sched("idle"), 0f)
    val t0 = run.absT
    val c = clipe(estado, 1f)
    val tempos = ArrayList<Float>()
    var ult = run.flips
    while (tempos.size < 4 && run.absT - t0 < 200f) {
        run.avancar(run.absT + 1f / 60f, c, t0)
        if (run.flips != ult) { ult = run.flips; tempos.add(run.absT - t0) }
    }
    check(tempos.size == 4) { "não girou 4 vezes: $tempos" }
    return tempos[1] to (tempos[3] - tempos[1])
}

fun clipePercurso(sprite: PuppetSprite, aura: MascotAura, amb: Ambiente, per: PeriodoDia, est: Estacao, estado: String, px: Int, tmp: File): Resultado {
    val (ini, P) = medirPeriodo(sprite, aura, amb, per, est, estado)
    val run = MundoRun(sprite, amb, per, aura, est, px)
    run.posicionar(Mundo.X_MIN, false)
    run.avancar(1.2f, sched("idle"), 0f)
    val t0 = run.absT
    val c = clipe(estado, 1f)
    run.avancar(t0 + ini, c, t0)
    val n = Math.round(P * FPS_PAD)
    val frames = ArrayList<BufferedImage>()
    for (i in 0 until n + TAIL) {
        val tl = ini + i * P / n
        run.avancar(t0 + tl, c, t0)
        frames.add(run.quadro(tl))
    }
    tmp.mkdirs(); fechar(frames, n, tmp)
    return Resultado(n, n / P)
}

fun clipeSem(sprite: PuppetSprite, aura: MascotAura, estado: String, esquerda: Boolean, px: Int, tmp: File): Resultado {
    val run = SemRun(sprite, aura, px, estado, esquerda)
    val gait = run.gait
    val d = PuppetStates.duration(estado)
    val loop = MascotClipNames.isLoop(estado)
    val dLoop = if (loop || gait) d else d + 0.5f
    val n = Math.round(dLoop * FPS_PAD).coerceAtLeast(8)
    val frames = ArrayList<BufferedImage>()
    for (i in 0 until n + TAIL) frames.add(run.quadro(i * dLoop / n, run.t0 + 0f))
    tmp.mkdirs(); fechar(frames, n, tmp)
    return Resultado(n, n / dLoop)
}

fun main(args: Array<String>) {
    val out = File(args[0]).also { it.mkdirs() }
    val modo = args.getOrElse(1) { "clipes" }
    val sprite = PuppetSprite.load(DiskPuppetFiles(ASSETS), "dragao", "negro") ?: error("puppet nao carregou")
    val aura = MascotAura.padraoPara("dragao", "negro")
    when (modo) {
        "clipes" -> clipes(out, sprite, aura)
        else -> Provas.main(out, modo, sprite, aura, args)
    }
}

fun clipes(out: File, sprite: PuppetSprite, aura: MascotAura) {
    val px = (System.getenv("VIZ_PX") ?: "480").toInt()
    val cens = (System.getenv("VIZ_CEN") ?: "trabalho").split(",")
    val ests = (System.getenv("VIZ_EST") ?: "padrao,primavera,verao,outono,inverno,festas").split(",")
    val estados = (System.getenv("VIZ_ESTADOS") ?: (MascotClipNames.ALL_PUPPET.joinToString(","))).split(",")
    val shm = File("/dev/shm/r4_${cens.joinToString("_")}")
    val man = StringBuilder()
    fun reg(chave: String, r: Resultado) {
        man.append(if (man.isEmpty()) "" else ",\n").append("\"$chave\": {\"n\": ${r.n}, \"fps\": ${"%.4f".format(java.util.Locale.ROOT, r.fps)}}")
        File(out, "manifest_${cens.joinToString("_")}.json").writeText("{\n$man\n}\n")
    }
    val t00 = System.nanoTime()
    for (cen in cens) {
        if (cen == "sem") {
            for (estado in estados) for (dir in listOf("d", "e")) {
                val chave = "sem/padrao/${estado}_$dir"
                val dst = File(out, "$chave.webm")
                if (dst.exists() && System.getenv("VIZ_REFAZ") == null) continue
                val r = clipeSem(sprite, aura, estado, dir == "e", px, shm)
                encode(shm, dst, r.fps); reg(chave, r)
                println("$chave n=${r.n} fps=${r.fps} ${dst.length() / 1024} KB")
            }
            continue
        }
        val noite = cen.endsWith("_noite")
        val amb = Ambiente.valueOf(cen.removeSuffix("_noite").uppercase())
        val per = if (noite) PeriodoDia.NOITE else PeriodoDia.TARDE
        for (e in ests) {
            val est = Estacao.valueOf(e.uppercase())
            for (estado in estados) {
                val gait = estado == MascotClipNames.WALK || estado == MascotClipNames.FLY
                val dirs = if (gait) listOf("") else listOf("d", "e")
                for (dir in dirs) {
                    val chave = "$cen/$e/$estado" + (if (dir.isEmpty()) "" else "_$dir")
                    val dst = File(out, "$chave.webm")
                    if (dst.exists() && System.getenv("VIZ_REFAZ") == null) continue
                    val r = if (gait) clipePercurso(sprite, aura, amb, per, est, estado, px, shm)
                    else clipeParado(sprite, aura, cen, amb, per, est, estado, dir == "e", px, shm)
                    encode(shm, dst, r.fps); reg(chave, r)
                    println("$chave n=${r.n} fps=%.3f ${dst.length() / 1024} KB  [${(System.nanoTime() - t00) / 1_000_000_000}s]".format(r.fps))
                }
            }
        }
    }
    println("ok")
}
