import androidx.compose.ui.graphics.Color
import br.casal.gastos.cenario.*
import br.casal.gastos.core.cenario.Ambiente
import br.casal.gastos.core.cenario.Estacao
import br.casal.gastos.core.cenario.PeriodoDia
import br.casal.gastos.mascot.MascotAura
import br.casal.gastos.mascot.MascotClipNames
import br.casal.gastos.mascot.PuppetSprite
import java.io.File

/*
 * Provas da rodada 4. Modos (args: <saida> <modo> ...):
 *   folha                    -> folha/<amb>_<est>.png (6 estações x 4 ambientes, dragão em posições e estados diferentes)
 *   tiras                    -> tiras/<nome>_NN.png (andar e voar atravessando o mundo, câmera seguindo)
 *   video <seg...>           -> video/seg_NN/%04d.ppm (+ video/seg_NN.txt com fps) dos segmentos pedidos
 *   perf <estacao>           -> tempos
 */
object Provas {
    const val VFPS = 24

    fun main(out: File, modo: String, sprite: PuppetSprite, aura: MascotAura, args: Array<String>) {
        when (modo) {
            "folha" -> folha(out, sprite, aura)
            "tiras" -> tiras(out, sprite, aura)
            "video" -> video(out, sprite, aura, args.drop(2).map { it.toInt() })
            else -> println("modo desconhecido: $modo")
        }
    }

    val ESTS = listOf(Estacao.PADRAO, Estacao.PRIMAVERA, Estacao.VERAO, Estacao.OUTONO, Estacao.INVERNO, Estacao.FESTAS)

    /** (x do dragão, estado, direção esquerda) por posição da linha: o dragão aparece em lugares/ações diferentes. */
    fun folha(out: File, sprite: PuppetSprite, aura: MascotAura) {
        val px = (System.getenv("VIZ_PX") ?: "480").toInt()
        val xs = mapOf(
            Ambiente.TRABALHO to floatArrayOf(250f, 470f, 700f, 330f, 860f, 560f),
            Ambiente.LAZER to floatArrayOf(300f, 600f, 820f, 180f, 480f, 700f),
            Ambiente.CASA to floatArrayOf(560f, 330f, 800f, 220f, 480f, 700f),
            Ambiente.COMER to floatArrayOf(400f, 760f, 240f, 620f, 880f, 500f),
        )
        val estados = listOf("idle", "feliz", "idle", "acenar", "idle", "comemorar")
        for (amb in Ambiente.entries) for ((i, est) in ESTS.withIndex()) {
            val per = if (est == Estacao.FESTAS) PeriodoDia.NOITE else PeriodoDia.TARDE
            val run = MundoRun(sprite, amb, per, aura, est, px)
            val x = xs[amb]!![i]
            run.posicionar(x, i % 2 == 1)
            run.avancar(1.2f, sched("idle"), 0f)
            val t0 = run.absT
            val estado = estados[i]
            run.avancar(t0 + 1.0f, sched(estado), t0)
            save(run.quadro(6.5f + i * 3.1f), File(out, "folha/${amb.name.lowercase()}_${est.name.lowercase()}.png"))
        }
    }

    fun tiras(out: File, sprite: PuppetSprite, aura: MascotAura) {
        val px = (System.getenv("VIZ_PX") ?: "480").toInt()
        data class T(val nome: String, val amb: Ambiente, val per: PeriodoDia, val est: Estacao, val estado: String, val dur: Float, val n: Int, val x0: Float, val esq: Boolean)
        val ts = listOf(
            T("andar_trabalho_outono", Ambiente.TRABALHO, PeriodoDia.TARDE, Estacao.OUTONO, MascotClipNames.WALK, 29f, 6, Mundo.X_MIN, false),
            T("andar_comer_primavera", Ambiente.COMER, PeriodoDia.TARDE, Estacao.PRIMAVERA, MascotClipNames.WALK, 29f, 6, Mundo.X_MIN, false),
            T("voar_lazer_verao", Ambiente.LAZER, PeriodoDia.TARDE, Estacao.VERAO, MascotClipNames.FLY, 16f, 6, Mundo.X_MIN, false),
            T("voar_casa_inverno", Ambiente.CASA, PeriodoDia.TARDE, Estacao.INVERNO, MascotClipNames.FLY, 16f, 6, Mundo.X_MIN, false),
        )
        for (t in ts) {
            val run = MundoRun(sprite, t.amb, t.per, aura, t.est, px)
            run.posicionar(t.x0, t.esq)
            run.avancar(1.2f, sched("idle"), 0f)
            val t0 = run.absT
            val c = clipe(t.estado, 1f)
            for (k in 0 until t.n) {
                val tl = if (k == 0) 0.5f else t.dur * k / (t.n - 1f) * 0.97f + 0.5f
                run.avancar(t0 + tl, c, t0)
                save(run.quadro(tl), File(out, "tiras/${t.nome}_%02d.png".format(k)))
            }
        }
    }

    // ------------------------------------------------------------------------------------------------------------
    // Vídeo: segmentos independentes (cada um em /dev/shm), legendas e junção feitas depois pelo script.
    // ------------------------------------------------------------------------------------------------------------
    class Seg(val id: Int, val legenda: String, val amb: Ambiente?, val per: PeriodoDia, val est: Estacao, val est2: Estacao?, val estado: String, val dur: Float, val vel: Float, val x0: Float, val esq: Boolean)

    val SEGS: List<Seg> = listOf(
        Seg(0, "Cenários amplos: o dragão anda, voa e a câmera acompanha", Ambiente.TRABALHO, PeriodoDia.TARDE, Estacao.PADRAO, null, MascotClipNames.IDLE, 3.5f, 1f, 420f, false),
        Seg(1, "Trabalho · andando de ponta a ponta  (Padrão → Outono)", Ambiente.TRABALHO, PeriodoDia.TARDE, Estacao.PADRAO, Estacao.OUTONO, MascotClipNames.WALK, 9.6f, 1.6f, Mundo.X_MIN, false),
        Seg(2, "Trabalho · voando pelo espaço  (Outono)", Ambiente.TRABALHO, PeriodoDia.TARDE, Estacao.OUTONO, null, MascotClipNames.FLY, 8.4f, 1f, Mundo.X_MAX, true),
        Seg(3, "Lazer · andando de ponta a ponta  (Verão)", Ambiente.LAZER, PeriodoDia.NOITE, Estacao.VERAO, null, MascotClipNames.WALK, 9.6f, 1.6f, Mundo.X_MIN, false),
        Seg(4, "Lazer · voando entre os fogos  (Verão → Festas)", Ambiente.LAZER, PeriodoDia.NOITE, Estacao.VERAO, Estacao.FESTAS, MascotClipNames.FLY, 8.4f, 1f, Mundo.X_MAX, true),
        Seg(5, "Casa · andando de ponta a ponta  (Inverno)", Ambiente.CASA, PeriodoDia.TARDE, Estacao.INVERNO, null, MascotClipNames.WALK, 9.6f, 1.6f, Mundo.X_MIN, false),
        Seg(6, "Casa · voando pelo espaço  (Inverno)", Ambiente.CASA, PeriodoDia.TARDE, Estacao.INVERNO, null, MascotClipNames.FLY, 8.4f, 1f, Mundo.X_MAX, true),
        Seg(7, "Comer · andando de ponta a ponta  (Primavera → Festas)", Ambiente.COMER, PeriodoDia.TARDE, Estacao.PRIMAVERA, Estacao.FESTAS, MascotClipNames.WALK, 9.6f, 1.6f, Mundo.X_MIN, false),
        Seg(8, "Comer · voando pelo espaço  (Festas)", Ambiente.COMER, PeriodoDia.TARDE, Estacao.FESTAS, null, MascotClipNames.FLY, 8.4f, 1f, Mundo.X_MAX, true),
        Seg(9, "As seis estações: Padrão, Primavera, Verão, Outono, Inverno e Festas", null, PeriodoDia.TARDE, Estacao.PADRAO, null, MascotClipNames.IDLE, 6f, 1f, 0f, false),
    )

    fun video(out: File, sprite: PuppetSprite, aura: MascotAura, ids: List<Int>) {
        val px = (System.getenv("VIZ_PX") ?: "960").toInt()
        for (id in ids) {
            val s = SEGS[id]
            val dir = File("/dev/shm/r4_video/seg_%02d".format(id)).also { it.mkdirs() }
            val n = (s.dur * VFPS).toInt()
            if (s.amb != null) {
                val run = MundoRun(sprite, s.amb, s.per, aura, s.est, px)
                run.posicionar(s.x0, s.esq)
                run.avancar(1.2f, sched("idle"), 0f)
                val t0 = run.absT
                val c = clipe(s.estado, s.vel)
                var trocou = false
                for (i in 0 until n) {
                    val tl = i / VFPS.toFloat()
                    if (s.est2 != null && !trocou && tl >= s.dur * 0.45f) { run.est = s.est2; run.cena.fade.alvo(s.est2); trocou = true }
                    // o fade da estação anda no tempo do vídeo
                    run.avancar(t0 + tl, c, t0)
                    if (trocou) run.cena.fade.atualizar(1f / VFPS)
                    salvarPPM(run.quadro(tl + 2f), File(dir, "%04d.ppm".format(i)))
                }
            } else {
                // mosaico das 6 estações (3 x 2 painéis de 320 px num quadro de 960 x 960 com título)
                val pp = px / 3
                val runs = ESTS.mapIndexed { k, e ->
                    MundoRun(sprite, if (k % 2 == 0) Ambiente.LAZER else Ambiente.CASA, if (e == Estacao.FESTAS) PeriodoDia.NOITE else PeriodoDia.TARDE, aura, e, pp).also {
                        it.posicionar(if (k % 2 == 0) 560f else 330f, false)
                        it.avancar(1.2f, sched("idle"), 0f)
                    }
                }
                val t0s = runs.map { it.absT }
                for (i in 0 until n) {
                    val tl = i / VFPS.toFloat()
                    val imgs = runs.mapIndexed { k, r ->
                        r.avancar(t0s[k] + tl, sched(if (k % 3 == 0) MascotClipNames.HAPPY else MascotClipNames.IDLE), t0s[k])
                        r.quadro(tl + 4f + k)
                    }
                    val big = java.awt.image.BufferedImage(px, px, java.awt.image.BufferedImage.TYPE_INT_RGB)
                    val g = big.createGraphics()
                    for ((k, im) in imgs.withIndex()) g.drawImage(im, (k % 3) * pp, px / 6 + (k / 3) * pp, null)
                    g.dispose()
                    salvarPPM(big, File(dir, "%04d.ppm".format(i)))
                }
            }
            File(dir.parentFile, "seg_%02d.txt".format(id)).writeText("$n $VFPS\n")
            println("seg $id: $n quadros")
        }
    }
}
