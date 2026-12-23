package br.casal.gastos.mascot

import android.content.Context
import org.json.JSONObject

data class MascotSkin(
    val id: String,
    val nome: String,
    /** Chave estável da skin ("<especie>_<skin>"), guardada nas preferências (aceita ainda a identidade antiga, ver [MascotPaths.chave]). */
    val arquivo: String,
    val descricao: String,
    val personalidade: String,
    /** Pasta/prefixo do puppet ("mascotes/sprites/<especie>/<skin>"): <skin>.webp, _rim, _olhos, .json e _rig.json ficam em <especie>/. */
    val sprites: String,
    /** Tema do cenário ("<especie>_<skin>"; ver [br.casal.gastos.cenario.temaDe]). */
    val tema: String = "",
    /** Perfil de movimento declarado no rig (informativo; o motor lê o do rig) e se a skin voa. */
    val perfil: String = "quadrupede",
    val voa: Boolean = false,
)

data class MascotSpecies(
    val id: String,
    val nome: String,
    val skins: List<MascotSkin>,
)

/**
 * Lê assets/mascotes/catalogo.json. Por skin: "id", "nome", "descricao", "personalidade", "sprite" (prefixo do puppet; se
 * faltar vira "mascotes/sprites/<especie>/<id>"), "tema" (cenário; se faltar vira "<especie>_<id>"), "perfil" e "voa".
 * A chave guardada nas preferências é "<especie>_<id>".
 */
object MascotCatalog {
    private const val CATALOG_PATH = "mascotes/catalogo.json"

    @Volatile
    private var cache: List<MascotSpecies>? = null

    /** Catálogo já lido (sem tocar em disco); null se ainda não foi carregado. */
    fun emCache(): List<MascotSpecies>? = cache

    fun load(context: Context): List<MascotSpecies> {
        cache?.let { return it }
        val parsed = try {
            val text = context.applicationContext.assets.open(CATALOG_PATH)
                .bufferedReader(Charsets.UTF_8)
                .use { it.readText() }
            parse(text)
        } catch (e: Exception) {
            emptyList()
        }
        if (parsed.isNotEmpty()) cache = parsed
        return parsed
    }

    internal fun parse(json: String): List<MascotSpecies> {
        val root = JSONObject(json)
        val especies = root.optJSONArray("especies") ?: return emptyList()
        val result = mutableListOf<MascotSpecies>()
        for (i in 0 until especies.length()) {
            val e = especies.optJSONObject(i) ?: continue
            val skinsJson = e.optJSONArray("skins")
            val skins = mutableListOf<MascotSkin>()
            if (skinsJson != null) {
                for (j in 0 until skinsJson.length()) {
                    val s = skinsJson.optJSONObject(j) ?: continue
                    val speciesId = e.optString("id")
                    val skinId = s.optString("id")
                    if (skinId.isBlank()) continue
                    val arquivo = MascotPaths.chave(speciesId, skinId)
                    val sprites = s.optString("sprite").trim('/').ifBlank { MascotPaths.defaultSpritesDir(speciesId, skinId) }
                    skins += MascotSkin(
                        id = skinId,
                        nome = s.optString("nome", skinId),
                        arquivo = arquivo,
                        descricao = s.optString("descricao"),
                        personalidade = s.optString("personalidade"),
                        sprites = sprites,
                        tema = s.optString("tema").ifBlank { arquivo },
                        perfil = s.optString("perfil", "quadrupede"),
                        voa = s.optBoolean("voa", false),
                    )
                }
            }
            if (skins.isEmpty()) continue
            result += MascotSpecies(
                id = e.optString("id"),
                nome = e.optString("nome", e.optString("id")),
                skins = skins,
            )
        }
        return result
    }

    /** Skin padrão: primeira skin do pato; senão a primeira do catálogo. */
    fun defaultSkin(catalog: List<MascotSpecies>): MascotSkin? =
        (catalog.firstOrNull { it.id == "pato" } ?: catalog.firstOrNull())?.skins?.firstOrNull()

    /** A skin pela chave (ou pela identidade antiga das preferências); null se não existe mais. */
    fun findSkin(catalog: List<MascotSpecies>, file: String?): MascotSkin? {
        val k = MascotPaths.chave(file) ?: return null
        return catalog.asSequence().flatMap { it.skins.asSequence() }.firstOrNull { it.arquivo == k }
    }

    fun findSpecies(catalog: List<MascotSpecies>, file: String?): MascotSpecies? {
        val k = MascotPaths.chave(file) ?: return null
        return catalog.firstOrNull { sp -> sp.skins.any { it.arquivo == k } }
    }

    /** Tema do cenário da skin [file] (preferência antiga ou chave); skin desconhecida = piloto. */
    fun temaFor(catalog: List<MascotSpecies>, file: String?): String =
        findSkin(catalog, file)?.tema ?: br.casal.gastos.cenario.TEMA_PADRAO

    /** Skin escolhida (se ainda existir no catálogo) ou a padrão. */
    fun resolve(catalog: List<MascotSpecies>, file: String?): MascotSkin? =
        findSkin(catalog, file) ?: defaultSkin(catalog)

    /** Pasta de sprites da skin [file] (o catálogo manda; sem catálogo, deduz do nome do arquivo). */
    fun spritesFor(catalog: List<MascotSpecies>, file: String?): String? =
        findSkin(catalog, file)?.sprites ?: MascotPaths.spritesDirFromFile(file)

    /** Aura padrão da skin [file] (dragao/negro = DRACONICA:CIANO; o resto, [MascotAura.DEFAULT]). */
    fun defaultAuraFor(catalog: List<MascotSpecies>, file: String?): MascotAura {
        val ps = PuppetPaths.speciesAndSkin(spritesFor(catalog, file)) ?: return MascotAura.DEFAULT
        return MascotAura.padraoPara(ps.first, ps.second)
    }

    /** Aura a mostrar: a que o usuário salvou ([saved], "TIPO:COR") ou, se nunca escolheu, o padrão da skin [file]. */
    fun auraFor(catalog: List<MascotSpecies>, file: String?, saved: String?): MascotAura =
        if (saved.isNullOrBlank()) defaultAuraFor(catalog, file) else MascotAura.parse(saved)

    /** Emoji de reserva para quando os sprites não puderem ser exibidos. */
    fun emojiFor(speciesId: String?): String = when (speciesId?.lowercase()) {
        "pato" -> "🦆"
        "cachorro" -> "🐶"
        "gato" -> "🐱"
        "dragao", "dragão" -> "🐲"
        "slime" -> "🟢"
        "unicornio", "unicórnio" -> "🦄"
        "pinguim" -> "🐧"
        "coelho" -> "🐰"
        "raposa" -> "🦊"
        "urso" -> "🐻"
        "panda" -> "🐼"
        "coruja" -> "🦉"
        "sapo" -> "🐸"
        "macaco" -> "🐵"
        "porco" -> "🐷"
        "robo", "robô" -> "🤖"
        "fantasma" -> "👻"
        else -> "🐾"
    }

    /** Deduz o id da espécie pela chave ("pato_detetive" -> "pato"). */
    fun speciesIdFromFile(file: String?): String? =
        MascotPaths.chave(file)?.substringBefore('_')?.takeIf { it.isNotBlank() }
}
