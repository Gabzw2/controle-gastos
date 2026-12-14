import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import br.casal.gastos.cenario.*
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.*
import java.awt.RenderingHints
import java.awt.image.BufferedImage
import java.awt.image.DataBufferInt
import java.io.File

/*
 * Harness da FASE 2 (JVM headless, código REAL do app): as 67 skins, cada uma no cenário do seu tema (webp), com perfil de movimento,
 * aura padrão e estações. Depende de VizR4.kt (render, bmp, DiskPuppetFiles, ASSETS).
 *   java -cp "$CP" VizFase2Kt catalogo <saida.png> [cell]            67 skins paradas, cada uma no seu Lazer, com nome
 *   java -cp "$CP" VizFase2Kt cenarios <especie> <saida.png> [cell]   por skin da espécie: os 4 ambientes, andando (meio do passo)
 *   java -cp "$CP" VizFase2Kt video <pasta> <parte> <partes>          segmentos mp4 960x960 (a parte p faz as skins i % partes == p)
 *   java -cp "$CP" VizFase2Kt quadro <saida.png> <esp/skin> <amb> <estado> <seg> [estacao] [px]
 *   java -cp "$CP" VizFase2Kt clipe <saida.webm> <esp/skin> <amb> <seg> <fps> <px>   clipe curto (andar [+ voar]) para a galeria
 */
class Skin2(val esp: String, val id: String, val nome: String, val tema: String, val voa: Boolean, val espNome: String)

fun catalogo2(): List<Skin2> {
    // catalogo.json é gerado com indent=2: espécie com 6 espaços, skin com 10 (parse por linha, sem biblioteca JSON)
    val out = ArrayList<Skin2>()
    var esp = ""; var espNome = ""
    var id = ""; var nome = ""; var tema = ""
    fun v(l: String) = l.substringAfter(": ").trim().trim(',').trim('"')
    for (l in File("$ASSETS/mascotes/catalogo.json").readLines()) {
        when {
            l.startsWith("      \"id\"") -> esp = v(l)
            l.startsWith("      \"nome\"") -> espNome = v(l)
            l.startsWith("          \"id\"") -> id = v(l)
            l.startsWith("          \"nome\"") -> nome = v(l)
            l.startsWith("          \"tema\"") -> tema = v(l)
            l.startsWith("          \"voa\"") -> out += Skin2(esp, id, nome, tema, v(l) == "true", espNome)
        }
    }
    return out
}

private val CAM2 = LinkedHashMap<String, CenarioCamadas>()
fun camadas2(tema: String, a: Ambiente): CenarioCamadas {
    val k = "$tema/${a.name}"
    CAM2[k]?.let { return it }
    if (CAM2.size > 12) CAM2.remove(CAM2.keys.first())
    val d = "$ASSETS/${CenarioCatalogo.def(tema, a).pasta}"
    fun l(n: String) = bmp(if (File("$d/$n.webp").exists()) "$d/$n.webp" else "$d/$n.png")
    return CenarioCamadas(l("longe"), l("fundo"), l("chao"), l("meio"), l("frente")).also { CAM2[k] = it }
}

/** Simulação da skin no mundo do tema dela: locomoção por perfil + câmera + puppet + aura + estação, a 60 Hz (mesma lógica do MascotView). */
class F2Run(val skin: Skin2, val amb: Ambiente, val per: PeriodoDia, val est: Estacao, val px: Int, comAura: Boolean = true) {
    val sprite = PuppetSprite.load(DiskPuppetFiles(ASSETS), skin.esp, skin.id) ?: error("puppet ${skin.esp}/${skin.id}")
    val perfil = sprite.rig?.perfil ?: PuppetPerfil.QUADRUPEDE
    val meta = sprite.meta
    val anim = PuppetAnimator(meta, perfil = perfil)
    val painter = PuppetPainter(sprite)
    val fx: AuraFx? = if (comAura) AuraFx(MascotAura.padraoPara(skin.esp, skin.id), compact = false, reducedMotion = false, seed = 3).also { it.mood = MascotMood.HAPPY } else null
    val mp = MascotPose()
    val loco = Locomocao().also { it.perfil = perfil }
    val camera = CameraCena()
    val def = CenarioCatalogo.def(skin.tema, amb)
    val cam = camadas2(skin.tema, amb)
    val cena = EstacaoCena(EstacaoFade(est))
    var absT = 0f
    private var auraAcc = 0f
    private var lastTs = 0f
    private var lastEstado = ""

    fun posicionar(x: Float, esquerda: Boolean = false) {
        loco.teleportar(x); loco.esquerda = esquerda; anim.setFlip(esquerda)
        camera.centrar(loco.x, Mundo.Y_CHAO - 70f)
    }

    fun passo(dt: Float, estado: String, ts: Float) {
        absT += dt
        val dAnim = if (estado == lastEstado) Locomocao.dtCiclo(lastTs, ts, PuppetStates.duration(estado, perfil)) else 0f
        lastEstado = estado; lastTs = ts
        loco.perfil = perfil
        loco.atualizar(dt, dAnim, PuppetStates.efetivo(estado, perfil), false, anim.mezcla)
        anim.setFlip(loco.esquerda)
        anim.update(dt, estado, ts)
        anim.pose.lift += loco.elevacaoSprite()
        val liftMundo = (anim.pose.lift * CenarioGeom.ESCALA_SPRITE).coerceAtLeast(0f)
        camera.atualizar(dt, loco.x, Mundo.Y_CHAO - liftMundo - 70f, false)
        val g = PuppetLayout.fit(px.toFloat(), px.toFloat(), meta, CenarioGeom.placement(camera, loco.x))
        val liftPx = puppetLiftPx(anim.pose, mp, g.scale, meta.tam)
        fx?.setLift(liftPx)
        auraAcc += dt
        if (auraAcc >= 1f / 20f - 1e-4f) { fx?.update(auraAcc, liftPx); auraAcc = 0f }
    }

    fun avancar(ate: Float, estadoDe: (Float) -> Pair<String, Float>, t0: Float) {
        while (absT < ate - 1e-4f) {
            val dt = minOf(1f / 60f, ate - absT)
            val (st, ts) = estadoDe(absT + dt - t0)
            passo(dt, st, ts)
        }
    }

    fun DrawScope.cenaAtual(t: Float, ciclo: Float) {
        val tc = t % ciclo
        val pl = CenarioGeom.placement(camera, loco.x)
        cena.dragaoX = loco.x; cena.dragaoY = Mundo.Y_CHAO - loco.altitude; cena.olhaDireita = !loco.esquerda
        drawMundo(def, cam, per, tc, ciclo, camera, frente = false, estacoes = cena)
        val luz = est.ajusteLuz(luzCena(amb, per, tc, ciclo, false, PosicaoNoMundo(loco.x, loco.altitude, camera.x), skin.tema))
        drawPuppet(painter, anim.pose, anim.state, anim.stateTime, anim.clock, -1f, mp, fx, false, false, placement = pl, luz = luz)
        drawMundo(def, cam, per, tc, ciclo, camera, frente = true, estacoes = cena)
    }

    fun quadro(t: Float): BufferedImage = render(px, px, Color.Black) { cenaAtual(t, CICLO2) }
}

const val CICLO2 = 24f

fun clipe2(perfil: PuppetPerfil, nome: String, vel: Float): (Float) -> Pair<String, Float> {
    val d = PuppetStates.duration(nome, perfil)
    return { tl -> nome to ((tl * vel) % d) }
}

fun legenda(img: BufferedImage, linha1: String, linha2: String?, tam: Int) {
    val g = img.createGraphics()
    g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON)
    val h = if (linha2 != null) (tam * 2.6f).toInt() else (tam * 1.7f).toInt()
    g.color = java.awt.Color(0, 0, 0, 150)
    g.fillRect(0, img.height - h, img.width, h)
    g.color = java.awt.Color.WHITE
    g.font = java.awt.Font("DejaVu Sans", java.awt.Font.BOLD, tam)
    g.drawString(linha1, tam / 2, img.height - h + (tam * 1.2f).toInt())
    if (linha2 != null) {
        g.color = java.awt.Color(0xFFE8A8)
        g.font = java.awt.Font("DejaVu Sans", java.awt.Font.PLAIN, (tam * 0.8f).toInt())
        g.drawString(linha2, tam / 2, img.height - (tam * 0.45f).toInt())
    }
    g.dispose()
}

val ESTACOES2 = listOf(Estacao.PADRAO, Estacao.PRIMAVERA, Estacao.VERAO, Estacao.OUTONO, Estacao.INVERNO, Estacao.FESTAS)

// ---------------------------------------------------------------------------------------------------------------------
fun folhaCatalogo(saida: File, cell: Int) {
    val sk = catalogo2()
    val cols = 9
    val rows = (sk.size + cols - 1) / cols
    val img = BufferedImage(cols * cell, rows * cell, BufferedImage.TYPE_INT_RGB)
    val g = img.createGraphics()
    for ((i, s) in sk.withIndex()) {
        val run = F2Run(s, Ambiente.LAZER, PeriodoDia.TARDE, Estacao.PADRAO, cell)
        run.posicionar(Mundo.X_CENTRO - 40f)
        run.avancar(1.6f, clipe2(run.perfil, MascotClipNames.IDLE, 1f), 0f)
        val q = run.quadro(3.1f)
        legenda(q, s.nome, null, cell / 17)
        g.drawImage(q, (i % cols) * cell, (i / cols) * cell, null)
        println("catalogo ${i + 1}/${sk.size} ${s.tema}")
    }
    g.dispose(); save(img, saida)
}

fun folhaEspecie(esp: String, saida: File, cell: Int) {
    val sk = catalogo2().filter { it.esp == esp }
    val amb = Ambiente.entries
    val img = BufferedImage(amb.size * cell, sk.size * cell, BufferedImage.TYPE_INT_RGB)
    val g = img.createGraphics()
    for ((r, s) in sk.withIndex()) for ((c, a) in amb.withIndex()) {
        val run = F2Run(s, a, PeriodoDia.TARDE, Estacao.PADRAO, cell)
        run.posicionar(Mundo.X_MIN + 150f)
        val d = PuppetStates.duration(MascotClipNames.WALK, run.perfil)
        // 1,3 ciclos de andar: termina no meio do passo
        run.avancar(d * 1.3f, clipe2(run.perfil, MascotClipNames.WALK, 1f), 0f)
        val q = run.quadro(2.7f + c)
        legenda(q, "${s.nome} · ${a.rotulo}", null, cell / 17)
        g.drawImage(q, c * cell, r * cell, null)
    }
    g.dispose(); save(img, saida)
    println("cenarios $esp ${sk.size} skins")
}

// ---------------------------------------------------------------------------------------------------------------------
fun escreverRgb(os: java.io.OutputStream, img: BufferedImage, buf: ByteArray) {
    val data = (img.raster.dataBuffer as DataBufferInt).data
    var j = 0
    for (p in data) { buf[j++] = (p shr 16).toByte(); buf[j++] = (p shr 8).toByte(); buf[j++] = p.toByte() }
    os.write(buf, 0, j)
}

/** Segmento de [dur] s da skin: anda (e, se voa, voa) no próprio cenário. */
fun segmento(s: Skin2, idx: Int, total: Int, saida: File, px: Int, fps: Int, dur: Float) {
    val amb = Ambiente.entries[idx % 4]
    val per = if (idx % 5 == 4) PeriodoDia.NOITE else if (idx % 7 == 3) PeriodoDia.MANHA else PeriodoDia.TARDE
    val est = if (idx % 3 == 0) ESTACOES2[(idx / 3) % ESTACOES2.size] else Estacao.PADRAO
    val run = F2Run(s, amb, per, est, px)
    run.posicionar(Mundo.X_MIN + 60f + (idx % 5) * 30f)
    val perfil = run.perfil
    val aquecer = 0.6f
    val metade = dur / 2f
    val andar = clipe2(perfil, MascotClipNames.WALK, 1.3f)
    val voar = clipe2(perfil, MascotClipNames.FLY, 1f)
    val tem = s.voa && perfil.voa
    val pb = ProcessBuilder("ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "${px}x$px", "-r", "$fps", "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "$fps", saida.path).redirectErrorStream(true)
    val proc = pb.start()
    val os = proc.outputStream.buffered(1 shl 20)
    val buf = ByteArray(px * px * 3)
    // aquecimento (andando) e depois grava
    run.avancar(aquecer, andar, 0f)
    val n = (dur * fps).toInt()
    val rotulo = "${s.nome}   ·   ${amb.rotulo}" + (if (est != Estacao.PADRAO) "   ·   ${est.rotulo}" else "")
    val sub = "${s.espNome} ${idx + 1}/$total   ·   " + (if (tem) "andar e voar" else "andar") + "   ·   ${CenarioCatalogo.def(s.tema, amb).tema}"
    for (i in 0 until n) {
        val tl = i / fps.toFloat()
        val voando = tem && tl >= metade
        // o relógio do clipe do estado é local (reinicia ao trocar); o aquecimento já cobriu o andar
        run.avancar(aquecer + tl, if (voando) { t -> voar(t - metade) } else andar, 0f)
        val q = run.quadro(tl + 2f)
        legenda(q, rotulo, sub, px / 28)
        escreverRgb(os, q, buf)
    }
    os.close()
    val rc = proc.waitFor()
    check(rc == 0) { "ffmpeg rc=$rc ${s.tema}" }
    println("segmento ${idx + 1}/$total ${s.tema} ${amb.rotulo} ${est.rotulo} perfil=${perfil.id} voa=$tem")
}

fun main(args: Array<String>) {
    when (args[0]) {
        "catalogo" -> folhaCatalogo(File(args[1]), args.getOrNull(2)?.toInt() ?: 224)
        "cenarios" -> folhaEspecie(args[1], File(args[2]), args.getOrNull(3)?.toInt() ?: 256)
        "video" -> {
            val dir = File(args[1]).also { it.mkdirs() }
            val parte = args[2].toInt(); val partes = args[3].toInt()
            val sk = catalogo2()
            val fps = (System.getenv("VIZ_FPS") ?: "20").toInt()
            val px = (System.getenv("VIZ_PX") ?: "960").toInt()
            val dur = (System.getenv("VIZ_DUR") ?: "2.5").toFloat()
            for ((i, s) in sk.withIndex()) if (i % partes == parte) {
                val f = File(dir, "seg_%02d.mp4".format(i))
                if (f.exists() && System.getenv("VIZ_REFAZ") == null) continue
                segmento(s, i, sk.size, f, px, fps, dur)
            }
        }
        "quadro" -> {
            val (esp, id) = args[2].split("/")
            val s = catalogo2().first { it.esp == esp && it.id == id }
            val amb = Ambiente.entries.first { it.name.equals(args[3], true) }
            val estado = args[4]
            val est = args.getOrNull(6)?.let { n -> Estacao.entries.first { it.name.equals(n, true) } } ?: Estacao.PADRAO
            val px = args.getOrNull(7)?.toInt() ?: 640
            val run = F2Run(s, amb, PeriodoDia.TARDE, est, px)
            run.posicionar(Mundo.X_MIN + 120f)
            run.avancar(args[5].toFloat(), clipe2(run.perfil, estado, 1f), 0f)
            save(run.quadro(3f), File(args[1]))
        }
        "clipe" -> {
            // clipe da galeria: andar (e voar, se voa) no Lazer, SEM legenda; frames para o ffmpeg (webm) via stdin
            val (esp, id) = args[2].split("/")
            val s = catalogo2().first { it.esp == esp && it.id == id }
            val amb = Ambiente.entries.first { it.name.equals(args[3], true) }
            val dur = args[4].toFloat(); val fps = args[5].toInt(); val px = args[6].toInt()
            val run = F2Run(s, amb, PeriodoDia.TARDE, Estacao.PADRAO, px)
            run.posicionar(Mundo.X_MIN + 80f)
            val tem = s.voa && run.perfil.voa
            val metade = dur * 0.6f
            val andar = clipe2(run.perfil, MascotClipNames.WALK, 1.3f)
            val voar = clipe2(run.perfil, MascotClipNames.FLY, 1f)
            val proc = ProcessBuilder("ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "${px}x$px", "-r", "$fps", "-i", "-",
                "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", (System.getenv("VIZ_CRF") ?: "45"), "-pix_fmt", "yuv420p", "-an", args[1]).redirectErrorStream(true).start()
            val os = proc.outputStream.buffered(1 shl 20); val buf = ByteArray(px * px * 3)
            run.avancar(0.6f, andar, 0f)
            for (i in 0 until (dur * fps).toInt()) {
                val tl = i / fps.toFloat()
                run.avancar(0.6f + tl, if (tem && tl >= metade) { t -> voar(t - metade) } else andar, 0f)
                escreverRgb(os, run.quadro(tl + 2f), buf)
            }
            os.close(); check(proc.waitFor() == 0)
        }
    }
}
