package br.casal.gastos.core.cenario

object ArquivosCenario {
    const val ESCRITORIO = "cenarios/escritorio.glb"
    const val CASA = "cenarios/casa.glb"

    /**
     * LAZER é específico de cada mascote/skin: tenta "lazer_{especie}_{skin}", depois
     * "lazer_{especie}_classico" e por fim cai em casa.glb. [existe] diz se o arquivo está no pacote.
     */
    fun arquivo(lugar: Lugar, especie: String?, skin: String?, existe: (String) -> Boolean): String = when (lugar) {
        Lugar.ESCRITORIO -> ESCRITORIO
        Lugar.CASA -> CASA
        Lugar.LAZER -> {
            if (especie.isNullOrBlank()) CASA
            else listOfNotNull(
                skin?.takeIf { it.isNotBlank() }?.let { "cenarios/lazer_${especie}_$it.glb" },
                "cenarios/lazer_${especie}_classico.glb",
            ).firstOrNull(existe) ?: CASA
        }
    }

    /** "mascotes/pato_psicopato.glb" -> ("pato", "psicopato"); separa no PRIMEIRO "_". */
    fun idsDoArquivoMascote(arquivo: String): Pair<String, String>? {
        val nome = arquivo.substringAfterLast('/').removeSuffix(".glb")
        val i = nome.indexOf('_')
        if (i <= 0 || i == nome.length - 1) return null
        return nome.substring(0, i) to nome.substring(i + 1)
    }
}
