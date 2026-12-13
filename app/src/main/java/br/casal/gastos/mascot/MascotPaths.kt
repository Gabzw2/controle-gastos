package br.casal.gastos.mascot

/** Caminhos dos assets dos mascotes (lógica pura, testada em MascotPathsTest). */
object MascotPaths {
    const val SPRITES_ROOT = "mascotes/hd2d"
    const val SPRITE_JSON = "sprite.json"

    /** Pasta de sprites padrão de uma skin: "mascotes/hd2d/<especie>/<skin>". */
    fun defaultSpritesDir(speciesId: String, skinId: String): String = "$SPRITES_ROOT/$speciesId/$skinId"

    /** Tira de quadros do clipe: "<pasta>/<clipe>.png". */
    fun strip(dir: String, clip: String): String = "${dir.trimEnd('/')}/$clip.png"

    /** Máscara do rim do clipe: "<pasta>/<clipe>_rim.png". */
    fun rim(dir: String, clip: String): String = "${dir.trimEnd('/')}/${clip}_rim.png"

    fun spriteJson(dir: String): String = "${dir.trimEnd('/')}/$SPRITE_JSON"

    /**
     * Identidade antiga de uma skin ("mascotes/pato_detetive.glb") -> pasta de sprites, para quem só tem o nome do
     * arquivo (preferências antigas). Null se o nome não tem o formato "<especie>_<skin>.<ext>".
     */
    fun spritesDirFromFile(file: String?): String? {
        val name = file?.substringAfterLast('/')?.substringBeforeLast('.') ?: return null
        val species = name.substringBefore('_', "")
        val skin = name.substringAfter('_', "")
        if (species.isBlank() || skin.isBlank()) return null
        return defaultSpritesDir(species, skin)
    }

    /** Identidade ("arquivo") que uma skin sem o campo recebe: "mascotes/<especie>_<skin>.glb". */
    fun defaultFile(speciesId: String, skinId: String): String = "mascotes/${speciesId}_$skinId.glb"
}
