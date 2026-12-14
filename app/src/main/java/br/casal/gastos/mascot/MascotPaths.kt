package br.casal.gastos.mascot

/** Caminhos dos assets dos mascotes (lógica pura, testada em MascotPathsTest). */
object MascotPaths {
    const val SPRITES_ROOT = "mascotes/sprites"
    const val SPRITE_JSON = "sprite.json"

    /** Pasta de sprites padrão de uma skin: "mascotes/sprites/<especie>/<skin>". */
    fun defaultSpritesDir(speciesId: String, skinId: String): String = "$SPRITES_ROOT/$speciesId/$skinId"

    /** Tira de quadros do clipe: "<pasta>/<clipe>.png". */
    fun strip(dir: String, clip: String): String = "${dir.trimEnd('/')}/$clip.png"

    /** Máscara do rim do clipe: "<pasta>/<clipe>_rim.png". */
    fun rim(dir: String, clip: String): String = "${dir.trimEnd('/')}/${clip}_rim.png"

    fun spriteJson(dir: String): String = "${dir.trimEnd('/')}/$SPRITE_JSON"

    /**
     * Chave estável da skin ("<especie>_<skin>", a mesma do tema do cenário). Aceita também a identidade antiga guardada
     * nas preferências ("mascotes/pato_detetive.<ext>"): tira a pasta e a extensão.
     */
    fun chave(raw: String?): String? {
        val nome = raw?.trim()?.substringAfterLast('/') ?: return null
        val k = if ('.' in nome) nome.substringBeforeLast('.') else nome
        return k.takeIf { it.isNotBlank() }
    }

    fun chave(speciesId: String, skinId: String): String = "${speciesId}_$skinId"

    /** Pasta de sprites a partir da chave ("pato_detetive") ou da identidade antiga; null se não tem o formato "<especie>_<skin>". */
    fun spritesDirFromFile(file: String?): String? {
        val name = chave(file) ?: return null
        val species = name.substringBefore('_', "")
        val skin = name.substringAfter('_', "")
        if (species.isBlank() || skin.isBlank()) return null
        return defaultSpritesDir(species, skin)
    }
}
