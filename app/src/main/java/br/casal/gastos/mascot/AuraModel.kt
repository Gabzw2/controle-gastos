package br.casal.gastos.mascot

import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.roundToInt

/*
 * Modelo das "auras" dos mascotes. Lógica pura (sem Android/Compose) para ser testada na JVM.
 * Cores são ARGB (Int, 0xAARRGGBB); a camada Compose converte com Color(argb).
 */

/**
 * Tipo (elemento) da aura. [emoji] e [rotulo] são usados nos chips da tela Mascote.
 * Cada elemento tem geometria, física e ritmo próprios (ver AuraDraw*.kt / AuraSim).
 */
enum class AuraTipo(val rotulo: String, val emoji: String) {
    NENHUMA("Nenhuma", "🚫"),

    /** Línguas de fogo subindo, brasas, círculo mágico flamejante. */
    FOGO("Fogo", "🔥"),

    /** Arcos elétricos irregulares e ramificados, clarões curtos. */
    TROVAO("Trovão", "⚡"),

    /** Cristais de gelo, flocos hexagonais, névoa fria. */
    GELO("Gelo", "❄️"),

    /** Feixes celestiais, asas e penas, anéis rúnicos dourados. */
    LUZ("Luz", "✨"),

    /** Vórtice sombrio, relâmpagos roxos, fumaça. */
    TREVAS("Trevas", "🌑"),

    /** Redemoinho de folhas/pétalas em espiral, fitas de vento. */
    VENTO("Vento", "🍃"),

    /** Constelações, estrelas cadentes, círculo arcano. */
    COSMICO("Cósmico", "🌌"),

    /** Energia sombria roxa, arcos elétricos ciano, chamas escuras e runas dracônicas no chão (padrão dos dragões). */
    DRACONICA("Dracônica", "🐉"),
    ;

    companion object {
        /** Nomes antigos (salvos nas preferências) -> tipo novo. */
        private val LEGADO = mapOf(
            "CHAMA" to FOGO,
            "RAIOS" to TROVAO,
            "BOLHAS" to GELO,
            "BRILHO" to LUZ,
            "FUMACA" to TREVAS,
            "FAISCAS" to VENTO,
            "ESTRELAS" to COSMICO,
        )

        /**
         * Lê um nome de tipo (atual ou antigo, sem diferenciar maiúsculas/espaços). Nome desconhecido, nulo ou vazio
         * -> null (quem chama decide o padrão).
         */
        fun fromName(name: String?): AuraTipo? {
            val n = name?.trim()?.uppercase() ?: return null
            if (n.isEmpty()) return null
            return entries.firstOrNull { it.name == n } ?: LEGADO[n]
        }
    }
}

/**
 * Cor da aura: principal ([main]), de brilho (mais clara, [glow]) e de borda ([edge], contorno fino).
 * Em [dark] (Preto) o corpo da aura é escuro e a borda é clara para aparecer no fundo escuro.
 * Em [rainbow] as três cores giram no matiz com o tempo (e com a "fase" de cada partícula).
 * Para as demais cores, a borda é um tom mais fechado, que aparece no tema claro.
 */
enum class AuraCor(
    val rotulo: String,
    val main: Int,
    val glow: Int,
    val edge: Int,
    val dark: Boolean = false,
    val rainbow: Boolean = false,
) {
    VERMELHO("Vermelho", 0xFFE53935.toInt(), 0xFFFF8A80.toInt(), 0xFFB71C1C.toInt()),
    LARANJA("Laranja", 0xFFFB8C00.toInt(), 0xFFFFC27A.toInt(), 0xFFE65100.toInt()),
    AMARELO("Amarelo", 0xFFFBC02D.toInt(), 0xFFFFF176.toInt(), 0xFFF57F17.toInt()),
    VERDE("Verde", 0xFF43A047.toInt(), 0xFF8BE59B.toInt(), 0xFF2E7D32.toInt()),
    CIANO("Ciano", 0xFF00ACC1.toInt(), 0xFF7FE3F0.toInt(), 0xFF00838F.toInt()),
    AZUL("Azul", 0xFF1E88E5.toInt(), 0xFF82B8FF.toInt(), 0xFF1565C0.toInt()),
    ROXO("Roxo", 0xFF8E4EC6.toInt(), 0xFFCBA0F5.toInt(), 0xFF5E2CA5.toInt()),
    ROSA("Rosa", 0xFFEC407A.toInt(), 0xFFFF9EC4.toInt(), 0xFFC2185B.toInt()),
    BRANCO("Branco", 0xFFF4F6FA.toInt(), 0xFFFFFFFF.toInt(), 0xFF8FA3B5.toInt()),
    PRETO("Preto", 0xFF2A2A38.toInt(), 0xFF8C8CB0.toInt(), 0xFFD8D8EE.toInt(), dark = true),
    DOURADO("Dourado", 0xFFE2A82B.toInt(), 0xFFFFE08A.toInt(), 0xFF9C6B0A.toInt()),
    PRATA("Prata", 0xFFB4BFCC.toInt(), 0xFFF1F4F8.toInt(), 0xFF6F8296.toInt()),
    ARCO_IRIS("Arco-íris", 0xFFE53935.toInt(), 0xFFFFB3C0.toInt(), 0xFFB71C1C.toInt(), rainbow = true),
    ;

    /** Cor principal no instante [t] (s); [phase] 0..1 desloca o matiz do Arco-íris (ex.: por partícula). */
    fun mainAt(t: Float, phase: Float = 0f): Int =
        if (rainbow) AuraColors.rainbowArgb(t, phase, saturation = 0.78f, value = 0.95f) else main

    /** Cor de brilho (mais clara) no instante [t]. */
    fun glowAt(t: Float, phase: Float = 0f): Int =
        if (rainbow) AuraColors.rainbowArgb(t, phase, saturation = 0.42f, value = 1f) else glow

    /** Cor de borda no instante [t]. */
    fun edgeAt(t: Float, phase: Float = 0f): Int =
        if (rainbow) AuraColors.rainbowArgb(t, phase, saturation = 0.9f, value = 0.72f) else edge

    companion object {
        /** Cores varridas pelo gradiente da bolinha "Arco-íris" na tela de escolha. */
        val SWATCH_RAINBOW: IntArray = IntArray(7) { i ->
            AuraColors.hsvToArgb(i * 360f / 6f, 0.80f, 0.95f)
        }
    }
}

object AuraColors {
    /** Segundos para o Arco-íris dar uma volta completa no matiz. */
    const val RAINBOW_PERIOD_S = 6f

    /** Matiz (0..360) do Arco-íris no instante [t] (s), com [phase] (0..1 = volta inteira) de deslocamento. */
    fun rainbowHue(t: Float, phase: Float = 0f): Float {
        val h = (t / RAINBOW_PERIOD_S + phase) * 360f
        val m = h % 360f
        return if (m < 0f) m + 360f else m
    }

    fun rainbowArgb(t: Float, phase: Float = 0f, saturation: Float = 0.78f, value: Float = 0.95f): Int =
        hsvToArgb(rainbowHue(t, phase), saturation, value)

    /** HSV (h em graus 0..360, s e v em 0..1) -> ARGB opaco. */
    fun hsvToArgb(h: Float, s: Float, v: Float): Int {
        val hh = ((h % 360f) + 360f) % 360f / 60f
        val i = floor(hh).toInt()
        val f = hh - i
        val p = v * (1f - s)
        val q = v * (1f - s * f)
        val u = v * (1f - s * (1f - f))
        val r: Float
        val g: Float
        val b: Float
        when (i % 6) {
            0 -> { r = v; g = u; b = p }
            1 -> { r = q; g = v; b = p }
            2 -> { r = p; g = v; b = u }
            3 -> { r = p; g = q; b = v }
            4 -> { r = u; g = p; b = v }
            else -> { r = v; g = p; b = q }
        }
        return (0xFF shl 24) or (to255(r) shl 16) or (to255(g) shl 8) or to255(b)
    }

    private fun to255(x: Float): Int = (x.coerceIn(0f, 1f) * 255f).roundToInt()

    /** Componentes (0..255) do ARGB, para testes e para misturas. */
    fun red(argb: Int) = (argb shr 16) and 0xFF
    fun green(argb: Int) = (argb shr 8) and 0xFF
    fun blue(argb: Int) = argb and 0xFF

    /** Distância cromática simples (0..765) entre duas cores ARGB. */
    fun distance(a: Int, b: Int): Int =
        abs(red(a) - red(b)) + abs(green(a) - green(b)) + abs(blue(a) - blue(b))

    /** Mistura linear (f = 0 -> [a], f = 1 -> [b]) em ARGB opaco. */
    fun mix(a: Int, b: Int, f: Float): Int {
        val k = f.coerceIn(0f, 1f)
        fun ch(x: Int, y: Int) = (x + (y - x) * k).roundToInt().coerceIn(0, 255)
        return (0xFF shl 24) or (ch(red(a), red(b)) shl 16) or (ch(green(a), green(b)) shl 8) or ch(blue(a), blue(b))
    }
}

/**
 * Rampa de 5 tons (estilo pixel art) de cada [AuraCor]: contorno, sombra, corpo, luz e brilho máximo.
 * Formas sólidas usam a rampa inteira (o contorno garante leitura em fundo claro e escuro); brilhos aditivos usam
 * LIGHT/HOT. Na cor Preto o corpo é escuro e o contorno/realces são claros. No Arco-íris a rampa gira no matiz
 * (24 passos, para o visual "paletizado" do pixel art).
 */
object AuraPalette {
    const val OUTLINE = 0
    const val SHADE = 1
    const val MAIN = 2
    const val LIGHT = 3
    const val HOT = 4
    const val TONES = 5

    private const val RAINBOW_STEPS = 24

    private val fixed: Array<IntArray> = Array(AuraCor.entries.size) { i ->
        val c = AuraCor.entries[i]
        if (c.rainbow) {
            IntArray(TONES)
        } else if (c.dark) {
            intArrayOf(
                c.edge,
                AuraColors.mix(c.main, 0xFF000000.toInt(), 0.35f),
                c.main,
                AuraColors.mix(c.main, c.glow, 0.6f),
                AuraColors.mix(c.glow, c.edge, 0.5f),
            )
        } else {
            intArrayOf(
                AuraColors.mix(c.edge, 0xFF000000.toInt(), 0.35f),
                c.edge,
                c.main,
                c.glow,
                AuraColors.mix(c.glow, 0xFFFFFFFF.toInt(), 0.65f),
            )
        }
    }

    private val rainbow: Array<IntArray> = Array(RAINBOW_STEPS) { k ->
        val h = (k + 0.5f) * 360f / RAINBOW_STEPS
        intArrayOf(
            AuraColors.hsvToArgb(h, 0.90f, 0.55f),
            AuraColors.hsvToArgb(h, 0.85f, 0.74f),
            AuraColors.hsvToArgb(h, 0.78f, 0.95f),
            AuraColors.hsvToArgb(h, 0.45f, 1.00f),
            AuraColors.hsvToArgb(h, 0.12f, 1.00f),
        )
    }

    /** Tom [tone] (0..4) da cor [cor] no instante [t] (s); [phase] 0..1 desloca o matiz do Arco-íris. Sem alocação. */
    fun argb(cor: AuraCor, tone: Int, t: Float = 0f, phase: Float = 0f): Int {
        val k = tone.coerceIn(0, TONES - 1)
        if (!cor.rainbow) return fixed[cor.ordinal][k]
        val step = (AuraColors.rainbowHue(t, phase) / 360f * RAINBOW_STEPS).toInt().coerceIn(0, RAINBOW_STEPS - 1)
        return rainbow[step][k]
    }
}

/**
 * Rampa sombria (roxo) da DRACONICA: contorno, sombra, corpo, luz, brilho. Os arcos e realces usam a [AuraCor]
 * escolhida (padrão CIANO); a energia/chamas escuras usam esta rampa.
 */
object AuraViolet {
    val RAMP: IntArray = intArrayOf(0xFF12041F.toInt(), 0xFF3A1166.toInt(), 0xFF6B2BB8.toInt(), 0xFFA466FF.toInt(), 0xFFE0C4FF.toInt())
    fun argb(tone: Int): Int = RAMP[tone.coerceIn(0, RAMP.size - 1)]
}

/** Aura escolhida: tipo + cor. Vale para qualquer mascote. */
data class MascotAura(val tipo: AuraTipo, val cor: AuraCor) {
    /** "TIPO:COR" (nomes dos enums), ex.: "LUZ:DOURADO". */
    fun serialize(): String = "${tipo.name}:${cor.name}"

    val isNone: Boolean get() = tipo == AuraTipo.NENHUMA

    companion object {
        val DEFAULT = MascotAura(AuraTipo.LUZ, AuraCor.DOURADO)

        /** Aura dracônica padrão do Dragão Negro. */
        val DRACONICA_CIANO = MascotAura(AuraTipo.DRACONICA, AuraCor.CIANO)

        private fun A(t: AuraTipo, c: AuraCor) = MascotAura(t, c)

        /** Aura padrão de cada skin ("<especie>/<skin>"), coerente com o tema dela. Dragão Negro = DRACONICA:CIANO. */
        val PADROES: Map<String, MascotAura> = mapOf(
            "dragao/negro" to DRACONICA_CIANO,
            "dragao/cosmico" to A(AuraTipo.COSMICO, AuraCor.ROXO), "dragao/tesouro" to A(AuraTipo.LUZ, AuraCor.DOURADO),
            "dragao/sombrio" to A(AuraTipo.TREVAS, AuraCor.ROXO), "dragao/classico" to A(AuraTipo.VENTO, AuraCor.VERDE),
            "dragao/safira" to A(AuraTipo.LUZ, AuraCor.AZUL), "dragao/fogo" to A(AuraTipo.FOGO, AuraCor.LARANJA),
            "dragao/gelo" to A(AuraTipo.GELO, AuraCor.CIANO), "dragao/celestial" to A(AuraTipo.LUZ, AuraCor.DOURADO),
            "dragao/bambu" to A(AuraTipo.VENTO, AuraCor.ROSA),
            "slime/cosmico" to A(AuraTipo.COSMICO, AuraCor.AZUL), "slime/azul" to A(AuraTipo.GELO, AuraCor.AZUL),
            "slime/classico" to A(AuraTipo.VENTO, AuraCor.VERDE), "slime/rei" to A(AuraTipo.LUZ, AuraCor.DOURADO),
            "slime/metal" to A(AuraTipo.TROVAO, AuraCor.PRATA), "slime/moedas" to A(AuraTipo.LUZ, AuraCor.AMARELO),
            "slime/trovao" to A(AuraTipo.TROVAO, AuraCor.AMARELO), "slime/vampiro" to A(AuraTipo.TREVAS, AuraCor.VERMELHO),
            "slime/doce" to A(AuraTipo.LUZ, AuraCor.ROSA),
            "pato/cosmico" to A(AuraTipo.COSMICO, AuraCor.CIANO), "pato/classico" to A(AuraTipo.LUZ, AuraCor.AMARELO),
            "pato/detetive" to A(AuraTipo.LUZ, AuraCor.AMARELO), "pato/psicopato" to A(AuraTipo.TREVAS, AuraCor.VERDE),
            "pato/jason" to A(AuraTipo.TREVAS, AuraCor.VERMELHO), "pato/pirata" to A(AuraTipo.VENTO, AuraCor.AZUL),
            "pato/ricaco" to A(AuraTipo.LUZ, AuraCor.DOURADO), "pato/chapeu_palha" to A(AuraTipo.VENTO, AuraCor.AMARELO),
            "pato/espadachim" to A(AuraTipo.TROVAO, AuraCor.CIANO), "pato/punho_fogo" to A(AuraTipo.FOGO, AuraCor.VERMELHO),
            "pato/aventureiro" to A(AuraTipo.VENTO, AuraCor.LARANJA), "pato/ninja_folha" to A(AuraTipo.VENTO, AuraCor.VERDE),
            "pato/cacador" to A(AuraTipo.VENTO, AuraCor.ROXO),
            "pinguim/cosmico" to A(AuraTipo.COSMICO, AuraCor.CIANO), "pinguim/classico" to A(AuraTipo.GELO, AuraCor.AZUL),
            "pinguim/imperador" to A(AuraTipo.LUZ, AuraCor.DOURADO), "pinguim/surfista" to A(AuraTipo.VENTO, AuraCor.CIANO),
            "pinguim/nerd" to A(AuraTipo.TROVAO, AuraCor.AZUL), "pinguim/natal" to A(AuraTipo.LUZ, AuraCor.VERMELHO),
            "unicornio/classico" to A(AuraTipo.LUZ, AuraCor.ARCO_IRIS), "unicornio/sombrio" to A(AuraTipo.TREVAS, AuraCor.ROXO),
            "unicornio/princesa" to A(AuraTipo.LUZ, AuraCor.ROSA), "unicornio/cosmico" to A(AuraTipo.COSMICO, AuraCor.ROSA),
            "unicornio/dourado" to A(AuraTipo.LUZ, AuraCor.DOURADO),
            "gato/cosmico" to A(AuraTipo.COSMICO, AuraCor.ROXO), "gato/classico" to A(AuraTipo.LUZ, AuraCor.LARANJA),
            "gato/ninja" to A(AuraTipo.VENTO, AuraCor.PRATA), "gato/mago" to A(AuraTipo.COSMICO, AuraCor.AZUL),
            "gato/sorte" to A(AuraTipo.LUZ, AuraCor.DOURADO), "gato/pirata" to A(AuraTipo.VENTO, AuraCor.VERMELHO),
            "gato/corvo" to A(AuraTipo.TREVAS, AuraCor.VERMELHO), "gato/vendado" to A(AuraTipo.COSMICO, AuraCor.AZUL),
            "gato/ghoul" to A(AuraTipo.TREVAS, AuraCor.ROXO),
            "cachorro/cosmico" to A(AuraTipo.COSMICO, AuraCor.AZUL), "cachorro/astronauta" to A(AuraTipo.COSMICO, AuraCor.CIANO),
            "cachorro/caramelo" to A(AuraTipo.LUZ, AuraCor.LARANJA), "cachorro/policial" to A(AuraTipo.TROVAO, AuraCor.AZUL),
            "cachorro/chef" to A(AuraTipo.FOGO, AuraCor.LARANJA), "cachorro/dalmata" to A(AuraTipo.LUZ, AuraCor.VERDE),
            "cachorro/copiador" to A(AuraTipo.VENTO, AuraCor.VERMELHO), "cachorro/javali" to A(AuraTipo.VENTO, AuraCor.LARANJA),
            "coruja/cosmica" to A(AuraTipo.COSMICO, AuraCor.ROXO), "coruja/classico" to A(AuraTipo.VENTO, AuraCor.AMARELO),
            "coruja/contadora" to A(AuraTipo.LUZ, AuraCor.VERDE), "coruja/noturna" to A(AuraTipo.COSMICO, AuraCor.AZUL),
            "coruja/feiticeira" to A(AuraTipo.TREVAS, AuraCor.ROXO), "coruja/neve" to A(AuraTipo.GELO, AuraCor.CIANO),
            "raposa/nove_caudas" to A(AuraTipo.FOGO, AuraCor.LARANJA),
        )

        /** Aura padrão de [especie]/[skin] (sem diferenciar maiúsculas/acentos/espaços); skin desconhecida ou null -> [DEFAULT]. */
        fun padraoPara(especie: String?, skin: String?): MascotAura {
            fun n(x: String?) = x?.trim()?.lowercase()?.replace('ã', 'a')?.replace('ô', 'o')?.replace('ó', 'o')?.replace('í', 'i')?.replace('é', 'e')?.replace('ç', 'c')
            val e = n(especie) ?: return DEFAULT
            val k = n(skin) ?: return DEFAULT
            return PADROES["$e/$k"] ?: DEFAULT
        }

        /**
         * Lê "TIPO:COR" (sem diferenciar maiúsculas). Aceita os nomes antigos de tipo (CHAMA, RAIOS, BOLHAS, BRILHO,
         * FUMACA, FAISCAS, ESTRELAS). Null, vazio ou qualquer parte inválida -> [DEFAULT].
         */
        fun parse(raw: String?): MascotAura {
            if (raw.isNullOrBlank()) return DEFAULT
            val parts = raw.trim().split(':')
            if (parts.size != 2) return DEFAULT
            val tipo = AuraTipo.fromName(parts[0]) ?: return DEFAULT
            val cor = AuraCor.entries.firstOrNull { it.name.equals(parts[1].trim(), ignoreCase = true) }
                ?: return DEFAULT
            return MascotAura(tipo, cor)
        }
    }
}

/** Intensidade (força/opacidade) e velocidade da aura, derivadas do humor do mês. */
data class AuraDynamics(val intensity: Float, val speed: Float) {
    companion object {
        fun forMood(mood: MascotMood): AuraDynamics = when (mood) {
            MascotMood.HAPPY -> AuraDynamics(1.2f, 1.35f)
            MascotMood.NEUTRAL -> AuraDynamics(0.9f, 1.0f)
            MascotMood.ATTENTION -> AuraDynamics(1.0f, 1.15f)
            MascotMood.SAD -> AuraDynamics(0.5f, 0.6f)
            MascotMood.CALMO -> AuraDynamics(0.8f, 0.9f)
        }
    }
}

/**
 * "Pulso" da aura: [trigger] (pode ser chamado de qualquer lugar, ex.: no toque/pulo do mascote) faz a aura
 * dar um clarão e crescer por instantes. A camada consome o pedido uma vez por quadro.
 */
class AuraPulse {
    @Volatile
    private var pending = 0f

    fun trigger(strength: Float = 1f) {
        if (strength > pending) pending = strength
    }

    /** Devolve a força pendente e zera. */
    fun consume(): Float {
        val p = pending
        pending = 0f
        return p
    }
}
