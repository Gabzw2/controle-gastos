package br.casal.gastos.core.cenario

import java.time.DayOfWeek
import java.time.LocalDateTime

/**
 * Um bloco da rotina: nos [dias] (o dia em que o bloco COMEÇA), de [inicio] a [fim], vale [ambiente].
 * Horários em minutos desde 00:00 (0..1439 para o início, 0..1440 para o fim; 1440 = 24:00).
 * Se [fim] < [inicio] o bloco atravessa a meia-noite e termina no dia seguinte (ex.: 22:00-06:00).
 * [fim] == [inicio] é um bloco vazio (inválido).
 */
data class BlocoRotina(
    val dias: Set<DayOfWeek>,
    val inicio: Int,
    val fim: Int,
    val ambiente: Ambiente,
) {
    /** Duração em minutos (blocos que atravessam a meia-noite somam o dia seguinte). */
    val duracao: Int get() = if (fim > inicio) fim - inicio else fim + MIN_DIA - inicio

    val vazio: Boolean get() = fim == inicio || dias.isEmpty()
    val valido: Boolean get() = inicio in 0 until MIN_DIA && fim in 0..MIN_DIA && !vazio
    val atravessaMeiaNoite: Boolean get() = fim < inicio

    /** [t] = minuto da semana (seg 00:00 = 0, 0..10079) está dentro do bloco? Considera a virada dom->seg. */
    internal fun cobre(t: Int): Boolean {
        if (!valido) return false
        for (d in dias) {
            val ini = d.ordinal * MIN_DIA + inicio
            for (k in 0..1) {
                val x = t + k * MIN_SEMANA
                if (x >= ini && x < ini + duracao) return true
            }
        }
        return false
    }

    companion object {
        const val MIN_DIA = 1440
        const val MIN_SEMANA = 7 * MIN_DIA
    }
}

/** Um trecho contínuo de um dia (para desenhar a linha do tempo): [inicio, fim) em minutos, 0..1440. */
data class Segmento(val inicio: Int, val fim: Int, val ambiente: Ambiente)

/** Problema encontrado ao validar uma rotina. */
sealed interface ProblemaRotina {
    val mensagem: String

    /** Bloco sem dias, com início == fim ou horários fora de 00:00..24:00. Blocos assim são ignorados. */
    data class BlocoInvalido(val indice: Int) : ProblemaRotina {
        override val mensagem get() = "O bloco ${indice + 1} está vazio ou inválido e será ignorado."
    }

    /** Dois blocos ocupam o mesmo horário; o mais curto vence (ver [RotinaUsuario]). */
    data class Sobreposicao(val a: Int, val b: Int) : ProblemaRotina {
        override val mensagem get() = "Os blocos ${a + 1} e ${b + 1} se sobrepõem; vale o mais curto."
    }
}

/**
 * Rotina do usuário: lista de [blocos]; tudo fora dos blocos é CASA (inclui dormir). Puro Kotlin, testável.
 *
 * Sobreposição: NÃO é recusada. Onde dois blocos se cruzam vale o MAIS CURTO (o mais específico, ex.: um
 * "almoço" de 1 h dentro de um "trabalho" de 9 h); empate de duração: vale o que aparece depois na lista.
 * [validar] avisa das sobreposições e dos blocos vazios/inválidos (que são ignorados em [ambienteEm]).
 */
data class RotinaUsuario(val blocos: List<BlocoRotina>) {

    /** Ambiente no dia [dia] ao minuto [minutoDoDia] (0..1439). */
    fun ambienteEm(dia: DayOfWeek, minutoDoDia: Int): Ambiente {
        val t = dia.ordinal * MIN_DIA + minutoDoDia.coerceIn(0, MIN_DIA - 1)
        var melhor: BlocoRotina? = null
        for (b in blocos) {
            if (b.cobre(t) && (melhor == null || b.duracao <= melhor.duracao)) melhor = b
        }
        return melhor?.ambiente ?: Ambiente.CASA
    }

    fun ambienteEm(momento: LocalDateTime): Ambiente =
        ambienteEm(momento.dayOfWeek, momento.hour * 60 + momento.minute)

    /** O dia inteiro em trechos contínuos, cobrindo 00:00-24:00 sem buracos (lacunas = CASA). */
    fun segmentosDoDia(dia: DayOfWeek): List<Segmento> {
        val out = mutableListOf<Segmento>()
        var ini = 0
        var atual = ambienteEm(dia, 0)
        for (m in 1 until MIN_DIA) {
            val a = ambienteEm(dia, m)
            if (a != atual) {
                out += Segmento(ini, m, atual); ini = m; atual = a
            }
        }
        out += Segmento(ini, MIN_DIA, atual)
        return out
    }

    /**
     * Próximo instante (até 8 dias à frente) em que o ambiente muda; null se a rotina nunca muda.
     * Só examina as fronteiras dos blocos (sem varrer minuto a minuto).
     */
    fun proximaTroca(agora: LocalDateTime): LocalDateTime? {
        val atual = ambienteEm(agora)
        val base = agora.withSecond(0).withNano(0)
        val minAgora = agora.dayOfWeek.ordinal * MIN_DIA + agora.hour * 60 + agora.minute
        val candidatos = sortedSetOf<Int>() // deslocamento em minutos a partir de [base], 1..8 dias
        for (b in blocos) {
            if (!b.valido) continue
            for (d in b.dias) {
                val ini = d.ordinal * MIN_DIA + b.inicio
                val fimAbs = ini + b.duracao
                // -1: um bloco de domingo que atravessa a meia-noite termina na segunda "desta" semana (fimAbs > 10080)
                for (semana in -1..2) {
                    for (ponto in intArrayOf(ini, fimAbs)) {
                        val delta = ponto + semana * MIN_SEMANA - minAgora
                        if (delta in 1..8 * MIN_DIA) candidatos += delta
                    }
                }
            }
        }
        for (delta in candidatos) {
            val t = base.plusMinutes(delta.toLong())
            if (ambienteEm(t) != atual) return t
        }
        return null
    }

    /**
     * Copia a agenda de [origem] para [destinos]: os blocos que começam em [origem] passam a valer também nos
     * destinos e os blocos que começavam nos destinos (e não em [origem]) saem de lá. Blocos que ficam sem dia somem.
     */
    fun copiarDia(origem: DayOfWeek, destinos: Set<DayOfWeek>): RotinaUsuario {
        val dest = destinos - origem
        return RotinaUsuario(blocos.mapNotNull { b ->
            val dias = if (origem in b.dias) b.dias + dest else b.dias - dest
            if (dias.isEmpty()) null else b.copy(dias = dias)
        })
    }

    /** Problemas da rotina; lista vazia = tudo certo. */
    fun validar(): List<ProblemaRotina> {
        val out = mutableListOf<ProblemaRotina>()
        blocos.forEachIndexed { i, b -> if (!b.valido) out += ProblemaRotina.BlocoInvalido(i) }
        for (i in blocos.indices) for (j in i + 1 until blocos.size) {
            if (blocos[i].valido && blocos[j].valido && sobrepoe(blocos[i], blocos[j])) {
                out += ProblemaRotina.Sobreposicao(i, j)
            }
        }
        return out
    }

    /** Serialização compacta: `v1|1111100,0800,1200,TRABALHO;...` (máscara seg..dom, HHmm início, HHmm fim, ambiente). */
    fun serializar(): String = "v1|" + blocos.joinToString(";") { b ->
        val mask = DayOfWeek.entries.joinToString("") { if (it in b.dias) "1" else "0" }
        "$mask,${hhmm(b.inicio)},${hhmm(b.fim)},${b.ambiente.name}"
    }

    companion object {
        private const val MIN_DIA = BlocoRotina.MIN_DIA
        private const val MIN_SEMANA = BlocoRotina.MIN_SEMANA

        /** Inverso de [serializar]; null (ausente) ou texto inválido = null (o chamador usa [PADRAO]). */
        fun desserializar(texto: String?): RotinaUsuario? {
            if (texto == null || !texto.startsWith("v1|")) return null
            val corpo = texto.removePrefix("v1|")
            if (corpo.isBlank()) return RotinaUsuario(emptyList())
            val blocos = corpo.split(';').map { item ->
                val p = item.split(',')
                if (p.size != 4 || p[0].length != 7 || p[0].any { it != '0' && it != '1' }) return null
                val ini = minutos(p[1]) ?: return null
                val fim = minutos(p[2]) ?: return null
                val amb = Ambiente.entries.firstOrNull { it.name == p[3] } ?: return null
                val dias = DayOfWeek.entries.filterIndexed { i, _ -> p[0][i] == '1' }.toSet()
                BlocoRotina(dias, ini, fim, amb)
            }
            return RotinaUsuario(blocos)
        }

        /** Texto "HH:mm" (24:00 permitido para o fim). */
        fun formatar(minutos: Int): String = "%02d:%02d".format(minutos / 60, minutos % 60)

        private fun hhmm(m: Int) = "%02d%02d".format(m / 60, m % 60)

        private fun minutos(s: String): Int? {
            if (s.length != 4 || s.any { !it.isDigit() }) return null
            val h = s.substring(0, 2).toInt()
            val m = s.substring(2).toInt()
            val total = h * 60 + m
            return if (m < 60 && total in 0..MIN_DIA) total else null
        }

        /** Intervalos (em minutos da semana, com a virada semana->semana) se cruzam? */
        private fun sobrepoe(a: BlocoRotina, b: BlocoRotina): Boolean {
            for (da in a.dias) for (db in b.dias) {
                val ia = da.ordinal * MIN_DIA + a.inicio
                val ib = db.ordinal * MIN_DIA + b.inicio
                for (k in -1..1) {
                    val ibk = ib + k * MIN_SEMANA
                    if (ia < ibk + b.duracao && ibk < ia + a.duracao) return true
                }
            }
            return false
        }

        private fun uteis() = setOf(
            DayOfWeek.MONDAY, DayOfWeek.TUESDAY, DayOfWeek.WEDNESDAY, DayOfWeek.THURSDAY, DayOfWeek.FRIDAY,
        )
        private fun fds() = setOf(DayOfWeek.SATURDAY, DayOfWeek.SUNDAY)
        private fun h(hora: Int, min: Int = 0) = hora * 60 + min

        /** Igual a [RotinaCenario.porRotina] (rotina fixa original). */
        val PADRAO = RotinaUsuario(listOf(
            BlocoRotina(uteis(), h(7), h(8), Ambiente.COMER),
            BlocoRotina(uteis(), h(8), h(12), Ambiente.TRABALHO),
            BlocoRotina(uteis(), h(12), h(13), Ambiente.COMER),
            BlocoRotina(uteis(), h(13), h(18), Ambiente.TRABALHO),
            BlocoRotina(uteis(), h(18), h(19), Ambiente.LAZER),
            BlocoRotina(uteis(), h(19), h(20), Ambiente.COMER),
            BlocoRotina(uteis(), h(20), h(22), Ambiente.LAZER),
            BlocoRotina(fds(), h(10), h(18), Ambiente.LAZER),
        ))

        val TRABALHO_NOITE = RotinaUsuario(listOf(
            BlocoRotina(uteis(), h(12), h(13), Ambiente.COMER),
            BlocoRotina(uteis(), h(13), h(17), Ambiente.LAZER),
            BlocoRotina(uteis(), h(18), h(19), Ambiente.COMER),
            BlocoRotina(uteis(), h(19), h(3), Ambiente.TRABALHO),
            BlocoRotina(fds(), h(12), h(13), Ambiente.COMER),
            BlocoRotina(fds(), h(14), h(20), Ambiente.LAZER),
        ))

        val HOME_OFFICE = RotinaUsuario(listOf(
            BlocoRotina(uteis(), h(7, 30), h(8, 30), Ambiente.COMER),
            BlocoRotina(uteis(), h(8, 30), h(12), Ambiente.TRABALHO),
            BlocoRotina(uteis(), h(12), h(13), Ambiente.COMER),
            BlocoRotina(uteis(), h(13), h(18), Ambiente.TRABALHO),
            BlocoRotina(uteis(), h(18), h(19, 30), Ambiente.LAZER),
            BlocoRotina(uteis(), h(19, 30), h(20, 30), Ambiente.COMER),
            BlocoRotina(uteis(), h(20, 30), h(23), Ambiente.LAZER),
            BlocoRotina(fds(), h(9), h(10), Ambiente.COMER),
            BlocoRotina(fds(), h(10), h(18), Ambiente.LAZER),
        ))

        val ESTUDANTE = RotinaUsuario(listOf(
            BlocoRotina(uteis(), h(7), h(8), Ambiente.COMER),
            BlocoRotina(uteis(), h(8), h(12), Ambiente.TRABALHO),
            BlocoRotina(uteis(), h(12), h(13), Ambiente.COMER),
            BlocoRotina(uteis(), h(14), h(17), Ambiente.TRABALHO),
            BlocoRotina(uteis(), h(17), h(19), Ambiente.LAZER),
            BlocoRotina(uteis(), h(19), h(20), Ambiente.COMER),
            BlocoRotina(uteis(), h(20), h(22), Ambiente.TRABALHO),
            BlocoRotina(setOf(DayOfWeek.SATURDAY), h(9), h(12), Ambiente.TRABALHO),
            BlocoRotina(setOf(DayOfWeek.SATURDAY), h(14), h(20), Ambiente.LAZER),
            BlocoRotina(setOf(DayOfWeek.SUNDAY), h(10), h(18), Ambiente.LAZER),
        ))
    }
}

/** Preset de rotina escolhível na tela. */
data class PresetRotina(val id: String, val nome: String, val rotina: RotinaUsuario) {
    companion object {
        val TODOS = listOf(
            PresetRotina("padrao", "Padrão (horário comercial)", RotinaUsuario.PADRAO),
            PresetRotina("noite", "Trabalho à noite", RotinaUsuario.TRABALHO_NOITE),
            PresetRotina("homeoffice", "Home office", RotinaUsuario.HOME_OFFICE),
            PresetRotina("estudante", "Estudante", RotinaUsuario.ESTUDANTE),
        )
    }
}
