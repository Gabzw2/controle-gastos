import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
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
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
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

/*
 * Harness do MUNDO (JVM headless, código REAL do app): simula locomoção + câmera + puppet + aura e exporta quadros 640x640
 * (janela de 320 a 2x) a 20 fps, e os panoramas com o caminho do dragão.
 *   gradle viz -DvizMode=mundo   (VIZ_SO=amb:estado,... para filtrar; VIZ_ANDAR_S / VIZ_VOO_S duração em s; VIZ_VEL velocidade do andar)
 */
const val ASSETS = "/home/claude/controle-gastos/app/src/main/assets"
const val PX = 640
const val FPS = 20

fun bmp(path: String): ImageBitmap = SkImage.makeFromEncoded(File(path).readBytes()).toComposeImageBitmap()

class DiskPuppetFiles(val root: String) : PuppetFiles {
    override fun readText(path: String): String? = File("$root/$path").takeIf { it.exists() }?.readText()
    override fun loadImage(path: String): ImageBitmap? = File("$root/$path").takeIf { it.exists() }?.let { bmp(it.path) }
}

fun camadas(a: Ambiente): CenarioCamadas {
    val d = "$ASSETS/${CenarioCatalogo.def(a).pasta}"
    return CenarioCamadas(bmp("$d/longe.png"), bmp("$d/fundo.png"), bmp("$d/chao.png"), bmp("$d/meio.png"), bmp("$d/frente.png"))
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

fun save(img: BufferedImage, f: File) { f.parentFile.mkdirs(); ImageIO.write(img, "png", f) }

/** Simulação do dragão no mundo: locomoção + câmera + puppet + aura, a 60 Hz de passo fixo. */
class MundoRun(val sprite: PuppetSprite, val amb: Ambiente, val per: PeriodoDia, aura: MascotAura) {
    val meta = sprite.meta
    val anim = PuppetAnimator(meta)
    val painter = PuppetPainter(sprite)
    val fx = AuraFx(aura, compact = false, reducedMotion = false, seed = 3).also { it.mood = MascotMood.HAPPY }
    val mp = MascotPose()
    val loco = Locomocao()
    val camera = CameraCena()
    val def = CenarioCatalogo.def(amb)
    val cam = camadas(amb)
    var absT = 0f
    private var auraAcc = 0f
    private var lastTs = 0f
    private var lastEstado = ""
    val caminho = ArrayList<FloatArray>() // x, ySobreChao (px mundo acima do chao incl. elevação da pose)

    /** Um passo de [dt] s no [estado], com tempo de clipe [ts]. */
    fun passo(dt: Float, estado: String, ts: Float) {
        absT += dt
        val dAnim = if (estado == lastEstado) Locomocao.dtCiclo(lastTs, ts, PuppetStates.duration(estado)) else 0f
        lastEstado = estado; lastTs = ts
        loco.atualizar(dt, dAnim, estado, false, anim.mezcla)
        anim.setFlip(loco.esquerda)
        anim.update(dt, estado, ts)
        anim.pose.lift += loco.elevacaoSprite()
        val liftMundo = (anim.pose.lift * CenarioGeom.ESCALA_SPRITE).coerceAtLeast(0f)
        camera.atualizar(dt, loco.x, Mundo.Y_CHAO - liftMundo - 70f, false)
        val g = PuppetLayout.fit(PX.toFloat(), PX.toFloat(), meta, CenarioGeom.placement(camera, loco.x))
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

    fun quadro(t: Float, ciclo: Float): BufferedImage {
        val pl = CenarioGeom.placement(camera, loco.x)
        val tc = t % ciclo
        return render(PX, PX, Color.Black) {
            drawMundo(def, cam, per, tc, ciclo, camera, frente = false)
            val luz = luzCena(amb, per, tc, ciclo, false, PosicaoNoMundo(loco.x, loco.altitude, camera.x))
            drawPuppet(painter, anim.pose, anim.state, anim.stateTime, anim.clock, -1f, mp, fx, false, false, placement = pl, luz = luz)
            drawMundo(def, cam, per, tc, ciclo, camera, frente = true)
        }
    }

    fun anotar() { caminho.add(floatArrayOf(loco.x, (anim.pose.lift * CenarioGeom.ESCALA_SPRITE))) }
}

fun clipe(nome: String, vel: Float): (Float) -> Pair<String, Float> {
    val d = PuppetStates.duration(nome)
    return { tl -> nome to ((tl * vel) % d) }
}

/** Panorama: o mundo inteiro (longe/fundo/frente esticados à largura do mundo) + caminho + dragões nas amostras. */
fun panorama(run: MundoRun, caminhos: List<Pair<List<FloatArray>, Color>>, sprite: ImageBitmap): BufferedImage {
    val c = run.cam
    val W = Mundo.LARGURA.toInt(); val H = Mundo.ALTURA.toInt()
    return render(W, H, Color.Black) {
        fun esticada(im: ImageBitmap) = drawImage(im, IntOffset.Zero, IntSize(im.width, im.height), IntOffset.Zero, IntSize(W, H))
        esticada(c.longe); esticada(c.fundo)
        drawImage(c.chao); drawImage(c.meio); esticada(c.frente)
        val s = CenarioGeom.ESCALA_SPRITE
        for ((ptos, cor) in caminhos) {
            for (i in 1 until ptos.size) {
                val a = ptos[i - 1]; val b = ptos[i]
                drawLine(cor.copy(alpha = 0.9f), Offset(a[0], Mundo.Y_CHAO - a[1]), Offset(b[0], Mundo.Y_CHAO - b[1]), strokeWidth = 2f, cap = StrokeCap.Round)
            }
            val n = 5
            for (k in 0 until n) {
                val p = ptos[((ptos.size - 1) * k / (n - 1).toFloat()).toInt()]
                val lado = 320f * s * 0.5f
                drawImage(sprite, IntOffset.Zero, IntSize(320, 320), IntOffset((p[0] - 160f * s).toInt(), (Mundo.Y_CHAO - p[1] - 300f * s).toInt()), IntSize((320 * s).toInt(), (320 * s).toInt()), alpha = 0.55f)
            }
        }
        // limites da faixa andável e linha do chão
        drawLine(Color.White.copy(alpha = 0.5f), Offset(Mundo.X_MIN, 0f), Offset(Mundo.X_MIN, H.toFloat()), strokeWidth = 1f)
        drawLine(Color.White.copy(alpha = 0.5f), Offset(Mundo.X_MAX, 0f), Offset(Mundo.X_MAX, H.toFloat()), strokeWidth = 1f)
        drawLine(Color.White.copy(alpha = 0.5f), Offset(0f, Mundo.Y_CHAO), Offset(W.toFloat(), Mundo.Y_CHAO), strokeWidth = 1f)
        drawLine(Color.White.copy(alpha = 0.5f), Offset(0f, Mundo.Y_VOO_MIN), Offset(W.toFloat(), Mundo.Y_VOO_MIN), strokeWidth = 1f)
    }
}

fun main(args: Array<String>) {
    val out = File(args[0]).also { it.mkdirs() }
    val so = System.getenv("VIZ_SO")?.split(",")
    val andarS = (System.getenv("VIZ_ANDAR_S") ?: "18.4").toFloat()
    val vooS = (System.getenv("VIZ_VOO_S") ?: "8").toFloat()
    val vel = (System.getenv("VIZ_VEL") ?: "1.6").toFloat()
    val passoQ = (System.getenv("VIZ_PASSO") ?: "1").toInt()
    val sprite = PuppetSprite.load(DiskPuppetFiles(ASSETS), "dragao", "negro") ?: error("puppet nao carregou")
    val aura = MascotAura.padraoPara("dragao", "negro")
    val per = PeriodoDia.TARDE
    for (amb in Ambiente.entries) {
        val nome = amb.name.lowercase()
        val caminhos = ArrayList<Pair<List<FloatArray>, Color>>()
        for ((estado, clip, dur, cor) in listOf(
            listOf("andar", MascotClipNames.WALK, andarS, Color(0xFF6FE8FF)),
            listOf("voar", MascotClipNames.FLY, vooS, Color(0xFFFFD878)),
        ).map { Quad(it[0] as String, it[1] as String, it[2] as Float, it[3] as Color) }) {
            val ciclo = 24f
            val run = MundoRun(sprite, amb, per, aura)
            val ligado = so == null || "$nome:$estado" in so || nome in so || estado in so
            // idle de aquecimento, depois o estado
            run.loco.teleportar(if (estado == "andar") Mundo.X_MIN else 200f)
            run.camera.centrar(run.loco.x, Mundo.Y_CHAO - 70f)
            run.avancar(1.2f, clipe(MascotClipNames.IDLE, 1f), 0f)
            val t0 = run.absT
            val n = (dur * FPS).toInt()
            val dirOut = File(out, "$nome/$estado")
            for (i in 0 until n) {
                val tl = i / FPS.toFloat()
                run.avancar(t0 + tl, clipe(clip, if (estado == "andar") vel else 1f), t0)
                run.anotar()
                if (ligado && i % passoQ == 0) save(run.quadro(tl, ciclo), File(dirOut, "%03d.png".format(i)))
            }
            caminhos.add(run.caminho.toList() to cor)
            if (estado == "voar") {
                // panorama com os dois caminhos
                if (so == null || "pan" in so) save(panorama(run, caminhos, sprite.body), File(out, "pan_$nome.png"))
            }
            println("$nome $estado: $n quadros, x final=${run.loco.x}, cam=${run.camera.x},${run.camera.y}")
        }
    }
}

data class Quad(val a: String, val b: String, val c: Float, val d: Color)
