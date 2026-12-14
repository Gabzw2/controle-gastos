package br.casal.gastos.mascot

import java.io.File

/** Rigs sintéticos (um por perfil) para testar o puppet sem a arte real. Mesmas convenções de ossos do brief da Fase 2. */
object PerfilRigs {
    private class B(val nome: String, val pai: String?, val x: Int, val y: Int, val ponta: Pair<Int, Int>? = null, val dobra: Int = 0)
    private class R(val osso: String, val pts: List<Pair<Int, Int>>, val raio: Int, val pena: Int = 4, val rampa: Pair<Int, Int>? = null)

    private fun json(base: String, perfil: String?, voa: Boolean?, ossos: List<B>, regs: List<R>, andar: String? = null): String {
        val sb = StringBuilder("{\"versao\":3,\"tam\":320,\"grade\":4,\"base\":\"$base\"")
        if (perfil != null) sb.append(",\"perfil\":\"$perfil\"")
        if (voa != null) sb.append(",\"voa\":$voa")
        if (andar != null) sb.append(",\"andar\":\"$andar\"")
        sb.append(",\"ossos\":[")
        sb.append(ossos.joinToString(",") { b ->
            val pai = if (b.pai == null) "null" else "\"${b.pai}\""
            val pt = if (b.ponta != null) ",\"ponta\":[${b.ponta.first},${b.ponta.second}],\"dobra\":${b.dobra}" else ""
            "{\"nome\":\"${b.nome}\",\"pai\":$pai,\"pivo\":[${b.x},${b.y}]$pt}"
        })
        sb.append("],\"regioes\":[")
        sb.append(regs.joinToString(",") { r ->
            val ramp = if (r.rampa != null) ",\"rampa\":[${r.rampa.first},${r.rampa.second}]" else ""
            "{\"osso\":\"${r.osso}\",\"eixo\":[${r.pts.joinToString(",") { "[${it.first},${it.second}]" }}],\"raio\":${r.raio},\"pena\":${r.pena}$ramp}"
        })
        sb.append("]}")
        return sb.toString()
    }

    const val META = """{"versao":3,"tam":320,"peY":300,"caixa":[20,40,300,300],"olhos":[200,100,220,120],"cabecaY":170,"provisorio":false}"""

    /** Pato/pinguim/coruja: asaP/asaL, cauda1, coxaP/canelaP e coxaL/canelaL (joelho dobrado). */
    fun bipede(voa: Boolean? = null, andar: String? = null): String = json(
        "torso", "bipede", voa,
        listOf(
            B("raiz", null, 160, 300), B("torso", "raiz", 160, 262), B("cabeca", "torso", 172, 150),
            B("asaP", "torso", 150, 205), B("asaL", "torso", 180, 205), B("cauda1", "torso", 112, 250),
            B("coxaP", "torso", 148, 262), B("canelaP", "coxaP", 158, 284, 150 to 300, -1),
            B("coxaL", "torso", 176, 262), B("canelaL", "coxaL", 186, 284, 178 to 300, -1),
        ),
        listOf(
            R("cabeca", listOf(170 to 130, 172 to 185), 30, 6, 0 to 12),
            R("asaP", listOf(150 to 205, 142 to 255), 11, 4, 0 to 10), R("asaL", listOf(180 to 205, 188 to 255), 11, 4, 0 to 10),
            R("cauda1", listOf(112 to 250, 80 to 244), 12, 4),
            R("coxaP", listOf(148 to 262, 158 to 284), 7, 3), R("canelaP", listOf(158 to 284, 150 to 300), 6, 3),
            R("coxaL", listOf(176 to 262, 186 to 284), 7, 3), R("canelaL", listOf(186 to 284, 178 to 300), 6, 3),
        ),
        andar,
    )

    /** Slime: raiz, torso, cabeca (topo), base. Sem pernas nem asas. */
    fun slime(voa: Boolean? = null): String = json(
        "torso", "slime", voa,
        listOf(B("raiz", null, 160, 300), B("torso", "raiz", 160, 296), B("cabeca", "torso", 160, 205), B("base", "raiz", 160, 296)),
        listOf(R("cabeca", listOf(160 to 170 , 160 to 205), 26, 6, 0 to 10), R("base", listOf(100 to 294, 220 to 294), 6, 3)),
    )

    /** Serpente: raiz, cabeca, corpo1..6 em cadeia, bracoD e cauda. */
    fun serpente(voa: Boolean? = null): String {
        val pts = listOf(230 to 190, 205 to 225, 175 to 248, 145 to 262, 115 to 268, 85 to 270)
        val ossos = ArrayList<B>()
        ossos += B("raiz", null, 160, 300)
        ossos += B("cabeca", "raiz", 240, 150)
        for (i in pts.indices) ossos += B("corpo${i + 1}", if (i == 0) "raiz" else "corpo$i", pts[i].first, pts[i].second)
        ossos += B("bracoD", "corpo1", 215, 215)
        ossos += B("cauda", "corpo6", 70, 272)
        val regs = ArrayList<R>()
        regs += R("cabeca", listOf(240 to 130, 240 to 170), 26, 5, 0 to 10)
        for (i in pts.indices) {
            val a = pts[i]
            val b = if (i + 1 < pts.size) pts[i + 1] else (a.first - 25 to a.second + 2)
            regs += R("corpo${i + 1}", listOf(a, b), 13, 5)
        }
        regs += R("bracoD", listOf(215 to 215, 235 to 232), 7, 3)
        regs += R("cauda", listOf(60 to 272, 30 to 276), 7, 3)
        return json("corpo1", "serpente", voa, ossos, regs)
    }

    private fun negro(): String {
        val rel = "src/main/assets/mascotes/sprites/dragao/negro_rig.json"
        return listOf(File(rel), File("app/$rel"), File("/home/claude/controle-gastos/app/$rel")).first { it.exists() }.readText()
    }

    /** O rig real do Dragão Negro com outro "perfil"/"voa" injetado (para testar sentado e quadrúpede sem asas). */
    fun negroComo(perfil: String?, voa: Boolean?): String {
        var s = negro()
        val extra = (if (perfil != null) "\"perfil\":\"$perfil\"," else "") + (if (voa != null) "\"voa\":$voa," else "")
        s = s.replaceFirst("{", "{$extra")
        return s
    }
}
