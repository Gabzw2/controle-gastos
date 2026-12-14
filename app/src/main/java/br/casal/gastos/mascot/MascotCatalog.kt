package br.casal.gastos.mascot

import android.content.Context
import org.json.JSONObject

data class MascotSkin(
    val id: String,
    val nome: String,
    /** Identidade da skin (guardada nas preferências); era o caminho do .glb, hoje só a chave estável. */
    val arquivo: String,
    val descricao: String,
    val personalidade: String,
    /** Pasta dos sprites HD-2D ("mascotes/hd2d/<especie>/<skin>"): tiras <clipe>.png, <clipe>_rim.png e sprite.json. */
    val sprites: String,
)

data class MascotSpecies(
    val id: String,
    val nome: String,
    val skins: List<MascotSkin>,
)

/**
 * Lê assets/mascotes/catalogo.json (contrato em MASCOTES.md). Por skin: "id", "nome", "descricao", "personalidade",
 * "sprites" (pasta dos sprites; se faltar vira "mascotes/hd2d/<especie>/<id>") e "arquivo" (identidade antiga das
 * preferências; se faltar vira "mascotes/<especie>_<id>.glb").
 */
object MascotCatalog {
    private const val CATALOG_PATH = "mascotes/catalogo.json"

    @Volatile
    private var cache: List<MascotSpecies>? = null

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
                    val arquivo = s.optString("arquivo").ifBlank { MascotPaths.defaultFile(speciesId, skinId) }
                    val sprites = s.optString("sprites").trim('/').ifBlank { MascotPaths.defaultSpritesDir(speciesId, skinId) }
                    skins += MascotSkin(
                        id = skinId,
                        nome = s.optString("nome", skinId),
                        arquivo = arquivo,
                        descricao = s.optString("descricao"),
                        personalidade = s.optString("personalidade"),
                        sprites = sprites,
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

    fun findSkin(catalog: List<MascotSpecies>, file: String?): MascotSkin? {
        if (file == null) return null
        return catalog.asSequence().flatMap { it.skins.asSequence() }.firstOrNull { it.arquivo == file }
    }

    fun findSpecies(catalog: List<MascotSpecies>, file: String?): MascotSpecies? {
        if (file == null) return null
        return catalog.firstOrNull { sp -> sp.skins.any { it.arquivo == file } }
    }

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

    /** Deduz o id da espécie pelo nome do arquivo ("mascotes/pato_detetive.glb" -> "pato"). */
    fun speciesIdFromFile(file: String?): String? =
        file?.substringAfterLast('/')?.substringBefore('_')?.takeIf { it.isNotBlank() }
}
