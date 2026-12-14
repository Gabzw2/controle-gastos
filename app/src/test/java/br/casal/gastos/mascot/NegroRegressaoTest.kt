package br.casal.gastos.mascot

import br.casal.gastos.cenario.Locomocao
import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Regressão do piloto aprovado (Dragão Negro): amostra poses do animator (14 estados) e a locomoção e compara com o golden
 * gravado ANTES da generalização por perfil (src/test/resources/puppet/negro_golden.txt). Para regravar (só se a mudança
 * de aparência for intencional): GERAR_GOLDEN=1 gradle test --tests '*NegroRegressaoTest*'.
 */
class NegroRegressaoTest {
    private fun asset(name: String): String {
        val rel = "src/main/assets/mascotes/sprites/dragao/$name"
        val c = listOf(File(rel), File("app/$rel"), File("/home/claude/controle-gastos/app/$rel")).firstOrNull { it.exists() }
        return requireNotNull(c) { "asset $name nao achado" }.readText()
    }

    private fun goldenFile(): File {
        val rel = "src/test/resources/puppet/negro_golden.txt"
        return listOf(File(rel), File("app/$rel"), File("/home/claude/controle-gastos/app/$rel")).first { it.parentFile.exists() }
    }

    private fun campos(p: PuppetPose): FloatArray {
        val l = ArrayList<Float>()
        l += listOf(p.lift, p.stretch, p.lean, p.sway, p.headDx, p.headDy, p.headLean, p.headStretch, p.belly, p.wing, p.wingPhase,
            p.eyeClosed, p.eyeWide, p.eyeGlow, p.breath, p.neck, p.headAng, p.mane, p.wingA, p.wingTip, p.wingF, p.wingFold,
            p.tail1, p.tail2, p.tail3, p.tail4, p.turn, p.flipDisp, p.crouch, p.pitch, p.tuck, p.wingLen, p.wingFLen)
        for (i in 0 until 4) { l += p.footX[i]; l += p.footY[i] }
        return l.toFloatArray()
    }

    private fun dump(): List<String> {
        val meta = PuppetMeta.parse(asset("negro.json"))!!
        val skin = PuppetSkin.parse(asset("negro_rig.json"))!!
        val rig = PuppetRig(meta, skin)
        val g = PuppetGeometry(meta, 1f, 0f, 0f)
        val pos = FloatArray(rig.vertexCount * 2)
        val out = ArrayList<String>()
        for (name in MascotClipNames.ALL_PUPPET) {
            val an = PuppetAnimator(meta)
            an.setFlip(false)
            val dur = PuppetStates.duration(name)
            val dt = 1f / 60f
            var t = 0f
            var k = 0
            val total = (dur * 2.2f / dt).toInt()
            for (f in 0 until total) {
                an.update(dt, name, t % dur)
                t += dt
                if (f % 15 == 0) {
                    rig.buildPositions(an.pose, g, pos)
                    val sb = StringBuilder("$name $f ")
                    for (v in campos(an.pose)) sb.append(String.format(java.util.Locale.ROOT, "%.4f ", v))
                    var v = 3
                    while (v < pos.size / 2) { sb.append(String.format(java.util.Locale.ROOT, "%.3f %.3f ", pos[v * 2], pos[v * 2 + 1])); v += 211 }
                    out += sb.toString().trim()
                    k++
                }
            }
        }
        for (estado in listOf(MascotClipNames.WALK, MascotClipNames.FLY)) {
            val lo = Locomocao()
            var animT = 0f
            for (f in 0 until 60 * 40) {
                val dt = 1f / 60f
                val ant = animT
                animT = (animT + dt) % PuppetStates.duration(estado)
                val turned = lo.atualizar(dt, Locomocao.dtCiclo(ant, animT, PuppetStates.duration(estado)), estado)
                if (f % 30 == 0) out += String.format(java.util.Locale.ROOT, "loco %s %d %.3f %.3f %.3f %b %b", estado, f, lo.x, lo.altitude, lo.velX, lo.esquerda, turned)
            }
        }
        return out
    }

    @Test fun negroIdenticoAoAprovado() {
        val atual = dump()
        val f = goldenFile()
        if (System.getenv("GERAR_GOLDEN") == "1") { f.writeText(atual.joinToString("\n") + "\n"); return }
        assertTrue("golden ausente", f.exists())
        val ref = f.readLines().filter { it.isNotBlank() }
        assertEquals("numero de linhas", ref.size, atual.size)
        for (i in ref.indices) {
            val a = ref[i].split(" "); val b = atual[i].split(" ")
            assertEquals("campos linha $i", a.size, b.size)
            for (j in a.indices) {
                val x = a[j].toFloatOrNull(); val y = b[j].toFloatOrNull()
                if (x == null || y == null) assertEquals("linha $i campo $j", a[j], b[j])
                else assertEquals("linha $i (${a[0]}) campo $j", x, y, 2e-3f + 1e-4f * kotlin.math.abs(x))
            }
        }
    }
}
