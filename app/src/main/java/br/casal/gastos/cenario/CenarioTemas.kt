// GERADO por tools/cenarios2d/gerar_kotlin.py a partir de tools/cenarios2d/meta/*.json. NAO EDITE A MAO.
package br.casal.gastos.cenario

import androidx.compose.ui.graphics.Color
import br.casal.gastos.core.cenario.Ambiente

private typealias P = Plano

private fun cc(v: Long) = Color(v)
private fun lz(x: Float, y: Float, r: Float, c: Long, f: Float, t: TipoLuz, p: Plano) = LuzCenario(x, y, r, cc(c), f, t, p)
private fun fl(x: Float, y: Float, c: Long, f: Float, r: Float, prof: Float, tr: Float, solar: Boolean, p: Plano) = FonteLuz(x, y, cc(c), f, r, prof, tr, solar, p)
private fun em(t: TipoParticula, n: Int, x0: Float, y0: Float, x1: Float, y1: Float, c: Long, c2: Long, tam: Float, per: Float, fr: Boolean, a: Float, p: Plano) =
    Emissor(t, n, x0, y0, x1, y1, cc(c), cc(c2), tam, per, fr, a, p)
private fun vv(t: TipoVivo, p: Plano, x: Float, y: Float, a: Float, b: Float, c: Long, c2: Long, n: Int, al: Float, seed: Int, per: Float, fr: Boolean, plus: Boolean) =
    Vivo(t, p, x, y, a, b, cc(c), cc(c2), n, al, seed, per, fr, plus)
private fun def(tema: String, a: Ambiente, pasta: String, topo: Long, base: Long, luz: Long, sombra: Long, paleta: List<Long>, luzes: List<LuzCenario>, fontes: List<FonteLuz>, ems: List<Emissor>, vivos: List<Vivo>) =
    CenarioDef(a, "cenarios2d/$tema/$pasta", cc(topo), cc(base), luzes, ems, fontes, tema, vivos, cc(luz), cc(sombra), paleta.map { cc(it) })

/** Cenários dos temas gerados (todos menos o piloto, que está em [CenarioCatalogo]). Criados sob demanda e guardados em cache. */
internal object CenarioTemas {
    val ids: Set<String> = setOf("cachorro_astronauta", "cachorro_caramelo", "cachorro_chef", "cachorro_copiador", "cachorro_cosmico", "cachorro_dalmata", "cachorro_javali", "cachorro_policial", "coruja_classico", "coruja_contadora", "coruja_cosmica", "coruja_feiticeira", "coruja_neve", "coruja_noturna", "dragao_bambu", "dragao_celestial", "dragao_classico", "dragao_cosmico", "dragao_fogo", "dragao_gelo", "dragao_safira", "dragao_sombrio", "dragao_tesouro", "gato_classico", "gato_corvo", "gato_cosmico", "gato_ghoul", "gato_mago", "gato_ninja", "gato_pirata", "gato_sorte", "gato_vendado", "pato_aventureiro", "pato_cacador", "pato_chapeu_palha", "pato_classico", "pato_cosmico", "pato_detetive", "pato_espadachim", "pato_jason", "pato_ninja_folha", "pato_pirata", "pato_psicopato", "pato_punho_fogo", "pato_ricaco", "pinguim_classico", "pinguim_cosmico", "pinguim_imperador", "pinguim_natal", "pinguim_nerd", "pinguim_surfista", "raposa_nove_caudas", "slime_azul", "slime_classico", "slime_cosmico", "slime_doce", "slime_metal", "slime_moedas", "slime_rei", "slime_trovao", "slime_vampiro", "unicornio_classico", "unicornio_cosmico", "unicornio_dourado", "unicornio_princesa", "unicornio_sombrio")

    private val cache = HashMap<String, CenarioDef>()

    fun def(tema: String, a: Ambiente): CenarioDef? {
        if (tema !in ids) return null
        val k = "$tema/${a.name}"
        synchronized(cache) { cache[k]?.let { return it } }
        val d = when (tema) {
            "cachorro_astronauta" -> when (a) {
                Ambiente.TRABALHO -> cachorro_astronauta_trabalho()
                Ambiente.LAZER -> cachorro_astronauta_lazer()
                Ambiente.CASA -> cachorro_astronauta_casa()
                Ambiente.COMER -> cachorro_astronauta_comer()
            }
            "cachorro_caramelo" -> when (a) {
                Ambiente.TRABALHO -> cachorro_caramelo_trabalho()
                Ambiente.LAZER -> cachorro_caramelo_lazer()
                Ambiente.CASA -> cachorro_caramelo_casa()
                Ambiente.COMER -> cachorro_caramelo_comer()
            }
            "cachorro_chef" -> when (a) {
                Ambiente.TRABALHO -> cachorro_chef_trabalho()
                Ambiente.LAZER -> cachorro_chef_lazer()
                Ambiente.CASA -> cachorro_chef_casa()
                Ambiente.COMER -> cachorro_chef_comer()
            }
            "cachorro_copiador" -> when (a) {
                Ambiente.TRABALHO -> cachorro_copiador_trabalho()
                Ambiente.LAZER -> cachorro_copiador_lazer()
                Ambiente.CASA -> cachorro_copiador_casa()
                Ambiente.COMER -> cachorro_copiador_comer()
            }
            "cachorro_cosmico" -> when (a) {
                Ambiente.TRABALHO -> cachorro_cosmico_trabalho()
                Ambiente.LAZER -> cachorro_cosmico_lazer()
                Ambiente.CASA -> cachorro_cosmico_casa()
                Ambiente.COMER -> cachorro_cosmico_comer()
            }
            "cachorro_dalmata" -> when (a) {
                Ambiente.TRABALHO -> cachorro_dalmata_trabalho()
                Ambiente.LAZER -> cachorro_dalmata_lazer()
                Ambiente.CASA -> cachorro_dalmata_casa()
                Ambiente.COMER -> cachorro_dalmata_comer()
            }
            "cachorro_javali" -> when (a) {
                Ambiente.TRABALHO -> cachorro_javali_trabalho()
                Ambiente.LAZER -> cachorro_javali_lazer()
                Ambiente.CASA -> cachorro_javali_casa()
                Ambiente.COMER -> cachorro_javali_comer()
            }
            "cachorro_policial" -> when (a) {
                Ambiente.TRABALHO -> cachorro_policial_trabalho()
                Ambiente.LAZER -> cachorro_policial_lazer()
                Ambiente.CASA -> cachorro_policial_casa()
                Ambiente.COMER -> cachorro_policial_comer()
            }
            "coruja_classico" -> when (a) {
                Ambiente.TRABALHO -> coruja_classico_trabalho()
                Ambiente.LAZER -> coruja_classico_lazer()
                Ambiente.CASA -> coruja_classico_casa()
                Ambiente.COMER -> coruja_classico_comer()
            }
            "coruja_contadora" -> when (a) {
                Ambiente.TRABALHO -> coruja_contadora_trabalho()
                Ambiente.LAZER -> coruja_contadora_lazer()
                Ambiente.CASA -> coruja_contadora_casa()
                Ambiente.COMER -> coruja_contadora_comer()
            }
            "coruja_cosmica" -> when (a) {
                Ambiente.TRABALHO -> coruja_cosmica_trabalho()
                Ambiente.LAZER -> coruja_cosmica_lazer()
                Ambiente.CASA -> coruja_cosmica_casa()
                Ambiente.COMER -> coruja_cosmica_comer()
            }
            "coruja_feiticeira" -> when (a) {
                Ambiente.TRABALHO -> coruja_feiticeira_trabalho()
                Ambiente.LAZER -> coruja_feiticeira_lazer()
                Ambiente.CASA -> coruja_feiticeira_casa()
                Ambiente.COMER -> coruja_feiticeira_comer()
            }
            "coruja_neve" -> when (a) {
                Ambiente.TRABALHO -> coruja_neve_trabalho()
                Ambiente.LAZER -> coruja_neve_lazer()
                Ambiente.CASA -> coruja_neve_casa()
                Ambiente.COMER -> coruja_neve_comer()
            }
            "coruja_noturna" -> when (a) {
                Ambiente.TRABALHO -> coruja_noturna_trabalho()
                Ambiente.LAZER -> coruja_noturna_lazer()
                Ambiente.CASA -> coruja_noturna_casa()
                Ambiente.COMER -> coruja_noturna_comer()
            }
            "dragao_bambu" -> when (a) {
                Ambiente.TRABALHO -> dragao_bambu_trabalho()
                Ambiente.LAZER -> dragao_bambu_lazer()
                Ambiente.CASA -> dragao_bambu_casa()
                Ambiente.COMER -> dragao_bambu_comer()
            }
            "dragao_celestial" -> when (a) {
                Ambiente.TRABALHO -> dragao_celestial_trabalho()
                Ambiente.LAZER -> dragao_celestial_lazer()
                Ambiente.CASA -> dragao_celestial_casa()
                Ambiente.COMER -> dragao_celestial_comer()
            }
            "dragao_classico" -> when (a) {
                Ambiente.TRABALHO -> dragao_classico_trabalho()
                Ambiente.LAZER -> dragao_classico_lazer()
                Ambiente.CASA -> dragao_classico_casa()
                Ambiente.COMER -> dragao_classico_comer()
            }
            "dragao_cosmico" -> when (a) {
                Ambiente.TRABALHO -> dragao_cosmico_trabalho()
                Ambiente.LAZER -> dragao_cosmico_lazer()
                Ambiente.CASA -> dragao_cosmico_casa()
                Ambiente.COMER -> dragao_cosmico_comer()
            }
            "dragao_fogo" -> when (a) {
                Ambiente.TRABALHO -> dragao_fogo_trabalho()
                Ambiente.LAZER -> dragao_fogo_lazer()
                Ambiente.CASA -> dragao_fogo_casa()
                Ambiente.COMER -> dragao_fogo_comer()
            }
            "dragao_gelo" -> when (a) {
                Ambiente.TRABALHO -> dragao_gelo_trabalho()
                Ambiente.LAZER -> dragao_gelo_lazer()
                Ambiente.CASA -> dragao_gelo_casa()
                Ambiente.COMER -> dragao_gelo_comer()
            }
            "dragao_safira" -> when (a) {
                Ambiente.TRABALHO -> dragao_safira_trabalho()
                Ambiente.LAZER -> dragao_safira_lazer()
                Ambiente.CASA -> dragao_safira_casa()
                Ambiente.COMER -> dragao_safira_comer()
            }
            "dragao_sombrio" -> when (a) {
                Ambiente.TRABALHO -> dragao_sombrio_trabalho()
                Ambiente.LAZER -> dragao_sombrio_lazer()
                Ambiente.CASA -> dragao_sombrio_casa()
                Ambiente.COMER -> dragao_sombrio_comer()
            }
            "dragao_tesouro" -> when (a) {
                Ambiente.TRABALHO -> dragao_tesouro_trabalho()
                Ambiente.LAZER -> dragao_tesouro_lazer()
                Ambiente.CASA -> dragao_tesouro_casa()
                Ambiente.COMER -> dragao_tesouro_comer()
            }
            "gato_classico" -> when (a) {
                Ambiente.TRABALHO -> gato_classico_trabalho()
                Ambiente.LAZER -> gato_classico_lazer()
                Ambiente.CASA -> gato_classico_casa()
                Ambiente.COMER -> gato_classico_comer()
            }
            "gato_corvo" -> when (a) {
                Ambiente.TRABALHO -> gato_corvo_trabalho()
                Ambiente.LAZER -> gato_corvo_lazer()
                Ambiente.CASA -> gato_corvo_casa()
                Ambiente.COMER -> gato_corvo_comer()
            }
            "gato_cosmico" -> when (a) {
                Ambiente.TRABALHO -> gato_cosmico_trabalho()
                Ambiente.LAZER -> gato_cosmico_lazer()
                Ambiente.CASA -> gato_cosmico_casa()
                Ambiente.COMER -> gato_cosmico_comer()
            }
            "gato_ghoul" -> when (a) {
                Ambiente.TRABALHO -> gato_ghoul_trabalho()
                Ambiente.LAZER -> gato_ghoul_lazer()
                Ambiente.CASA -> gato_ghoul_casa()
                Ambiente.COMER -> gato_ghoul_comer()
            }
            "gato_mago" -> when (a) {
                Ambiente.TRABALHO -> gato_mago_trabalho()
                Ambiente.LAZER -> gato_mago_lazer()
                Ambiente.CASA -> gato_mago_casa()
                Ambiente.COMER -> gato_mago_comer()
            }
            "gato_ninja" -> when (a) {
                Ambiente.TRABALHO -> gato_ninja_trabalho()
                Ambiente.LAZER -> gato_ninja_lazer()
                Ambiente.CASA -> gato_ninja_casa()
                Ambiente.COMER -> gato_ninja_comer()
            }
            "gato_pirata" -> when (a) {
                Ambiente.TRABALHO -> gato_pirata_trabalho()
                Ambiente.LAZER -> gato_pirata_lazer()
                Ambiente.CASA -> gato_pirata_casa()
                Ambiente.COMER -> gato_pirata_comer()
            }
            "gato_sorte" -> when (a) {
                Ambiente.TRABALHO -> gato_sorte_trabalho()
                Ambiente.LAZER -> gato_sorte_lazer()
                Ambiente.CASA -> gato_sorte_casa()
                Ambiente.COMER -> gato_sorte_comer()
            }
            "gato_vendado" -> when (a) {
                Ambiente.TRABALHO -> gato_vendado_trabalho()
                Ambiente.LAZER -> gato_vendado_lazer()
                Ambiente.CASA -> gato_vendado_casa()
                Ambiente.COMER -> gato_vendado_comer()
            }
            "pato_aventureiro" -> when (a) {
                Ambiente.TRABALHO -> pato_aventureiro_trabalho()
                Ambiente.LAZER -> pato_aventureiro_lazer()
                Ambiente.CASA -> pato_aventureiro_casa()
                Ambiente.COMER -> pato_aventureiro_comer()
            }
            "pato_cacador" -> when (a) {
                Ambiente.TRABALHO -> pato_cacador_trabalho()
                Ambiente.LAZER -> pato_cacador_lazer()
                Ambiente.CASA -> pato_cacador_casa()
                Ambiente.COMER -> pato_cacador_comer()
            }
            "pato_chapeu_palha" -> when (a) {
                Ambiente.TRABALHO -> pato_chapeu_palha_trabalho()
                Ambiente.LAZER -> pato_chapeu_palha_lazer()
                Ambiente.CASA -> pato_chapeu_palha_casa()
                Ambiente.COMER -> pato_chapeu_palha_comer()
            }
            "pato_classico" -> when (a) {
                Ambiente.TRABALHO -> pato_classico_trabalho()
                Ambiente.LAZER -> pato_classico_lazer()
                Ambiente.CASA -> pato_classico_casa()
                Ambiente.COMER -> pato_classico_comer()
            }
            "pato_cosmico" -> when (a) {
                Ambiente.TRABALHO -> pato_cosmico_trabalho()
                Ambiente.LAZER -> pato_cosmico_lazer()
                Ambiente.CASA -> pato_cosmico_casa()
                Ambiente.COMER -> pato_cosmico_comer()
            }
            "pato_detetive" -> when (a) {
                Ambiente.TRABALHO -> pato_detetive_trabalho()
                Ambiente.LAZER -> pato_detetive_lazer()
                Ambiente.CASA -> pato_detetive_casa()
                Ambiente.COMER -> pato_detetive_comer()
            }
            "pato_espadachim" -> when (a) {
                Ambiente.TRABALHO -> pato_espadachim_trabalho()
                Ambiente.LAZER -> pato_espadachim_lazer()
                Ambiente.CASA -> pato_espadachim_casa()
                Ambiente.COMER -> pato_espadachim_comer()
            }
            "pato_jason" -> when (a) {
                Ambiente.TRABALHO -> pato_jason_trabalho()
                Ambiente.LAZER -> pato_jason_lazer()
                Ambiente.CASA -> pato_jason_casa()
                Ambiente.COMER -> pato_jason_comer()
            }
            "pato_ninja_folha" -> when (a) {
                Ambiente.TRABALHO -> pato_ninja_folha_trabalho()
                Ambiente.LAZER -> pato_ninja_folha_lazer()
                Ambiente.CASA -> pato_ninja_folha_casa()
                Ambiente.COMER -> pato_ninja_folha_comer()
            }
            "pato_pirata" -> when (a) {
                Ambiente.TRABALHO -> pato_pirata_trabalho()
                Ambiente.LAZER -> pato_pirata_lazer()
                Ambiente.CASA -> pato_pirata_casa()
                Ambiente.COMER -> pato_pirata_comer()
            }
            "pato_psicopato" -> when (a) {
                Ambiente.TRABALHO -> pato_psicopato_trabalho()
                Ambiente.LAZER -> pato_psicopato_lazer()
                Ambiente.CASA -> pato_psicopato_casa()
                Ambiente.COMER -> pato_psicopato_comer()
            }
            "pato_punho_fogo" -> when (a) {
                Ambiente.TRABALHO -> pato_punho_fogo_trabalho()
                Ambiente.LAZER -> pato_punho_fogo_lazer()
                Ambiente.CASA -> pato_punho_fogo_casa()
                Ambiente.COMER -> pato_punho_fogo_comer()
            }
            "pato_ricaco" -> when (a) {
                Ambiente.TRABALHO -> pato_ricaco_trabalho()
                Ambiente.LAZER -> pato_ricaco_lazer()
                Ambiente.CASA -> pato_ricaco_casa()
                Ambiente.COMER -> pato_ricaco_comer()
            }
            "pinguim_classico" -> when (a) {
                Ambiente.TRABALHO -> pinguim_classico_trabalho()
                Ambiente.LAZER -> pinguim_classico_lazer()
                Ambiente.CASA -> pinguim_classico_casa()
                Ambiente.COMER -> pinguim_classico_comer()
            }
            "pinguim_cosmico" -> when (a) {
                Ambiente.TRABALHO -> pinguim_cosmico_trabalho()
                Ambiente.LAZER -> pinguim_cosmico_lazer()
                Ambiente.CASA -> pinguim_cosmico_casa()
                Ambiente.COMER -> pinguim_cosmico_comer()
            }
            "pinguim_imperador" -> when (a) {
                Ambiente.TRABALHO -> pinguim_imperador_trabalho()
                Ambiente.LAZER -> pinguim_imperador_lazer()
                Ambiente.CASA -> pinguim_imperador_casa()
                Ambiente.COMER -> pinguim_imperador_comer()
            }
            "pinguim_natal" -> when (a) {
                Ambiente.TRABALHO -> pinguim_natal_trabalho()
                Ambiente.LAZER -> pinguim_natal_lazer()
                Ambiente.CASA -> pinguim_natal_casa()
                Ambiente.COMER -> pinguim_natal_comer()
            }
            "pinguim_nerd" -> when (a) {
                Ambiente.TRABALHO -> pinguim_nerd_trabalho()
                Ambiente.LAZER -> pinguim_nerd_lazer()
                Ambiente.CASA -> pinguim_nerd_casa()
                Ambiente.COMER -> pinguim_nerd_comer()
            }
            "pinguim_surfista" -> when (a) {
                Ambiente.TRABALHO -> pinguim_surfista_trabalho()
                Ambiente.LAZER -> pinguim_surfista_lazer()
                Ambiente.CASA -> pinguim_surfista_casa()
                Ambiente.COMER -> pinguim_surfista_comer()
            }
            "raposa_nove_caudas" -> when (a) {
                Ambiente.TRABALHO -> raposa_nove_caudas_trabalho()
                Ambiente.LAZER -> raposa_nove_caudas_lazer()
                Ambiente.CASA -> raposa_nove_caudas_casa()
                Ambiente.COMER -> raposa_nove_caudas_comer()
            }
            "slime_azul" -> when (a) {
                Ambiente.TRABALHO -> slime_azul_trabalho()
                Ambiente.LAZER -> slime_azul_lazer()
                Ambiente.CASA -> slime_azul_casa()
                Ambiente.COMER -> slime_azul_comer()
            }
            "slime_classico" -> when (a) {
                Ambiente.TRABALHO -> slime_classico_trabalho()
                Ambiente.LAZER -> slime_classico_lazer()
                Ambiente.CASA -> slime_classico_casa()
                Ambiente.COMER -> slime_classico_comer()
            }
            "slime_cosmico" -> when (a) {
                Ambiente.TRABALHO -> slime_cosmico_trabalho()
                Ambiente.LAZER -> slime_cosmico_lazer()
                Ambiente.CASA -> slime_cosmico_casa()
                Ambiente.COMER -> slime_cosmico_comer()
            }
            "slime_doce" -> when (a) {
                Ambiente.TRABALHO -> slime_doce_trabalho()
                Ambiente.LAZER -> slime_doce_lazer()
                Ambiente.CASA -> slime_doce_casa()
                Ambiente.COMER -> slime_doce_comer()
            }
            "slime_metal" -> when (a) {
                Ambiente.TRABALHO -> slime_metal_trabalho()
                Ambiente.LAZER -> slime_metal_lazer()
                Ambiente.CASA -> slime_metal_casa()
                Ambiente.COMER -> slime_metal_comer()
            }
            "slime_moedas" -> when (a) {
                Ambiente.TRABALHO -> slime_moedas_trabalho()
                Ambiente.LAZER -> slime_moedas_lazer()
                Ambiente.CASA -> slime_moedas_casa()
                Ambiente.COMER -> slime_moedas_comer()
            }
            "slime_rei" -> when (a) {
                Ambiente.TRABALHO -> slime_rei_trabalho()
                Ambiente.LAZER -> slime_rei_lazer()
                Ambiente.CASA -> slime_rei_casa()
                Ambiente.COMER -> slime_rei_comer()
            }
            "slime_trovao" -> when (a) {
                Ambiente.TRABALHO -> slime_trovao_trabalho()
                Ambiente.LAZER -> slime_trovao_lazer()
                Ambiente.CASA -> slime_trovao_casa()
                Ambiente.COMER -> slime_trovao_comer()
            }
            "slime_vampiro" -> when (a) {
                Ambiente.TRABALHO -> slime_vampiro_trabalho()
                Ambiente.LAZER -> slime_vampiro_lazer()
                Ambiente.CASA -> slime_vampiro_casa()
                Ambiente.COMER -> slime_vampiro_comer()
            }
            "unicornio_classico" -> when (a) {
                Ambiente.TRABALHO -> unicornio_classico_trabalho()
                Ambiente.LAZER -> unicornio_classico_lazer()
                Ambiente.CASA -> unicornio_classico_casa()
                Ambiente.COMER -> unicornio_classico_comer()
            }
            "unicornio_cosmico" -> when (a) {
                Ambiente.TRABALHO -> unicornio_cosmico_trabalho()
                Ambiente.LAZER -> unicornio_cosmico_lazer()
                Ambiente.CASA -> unicornio_cosmico_casa()
                Ambiente.COMER -> unicornio_cosmico_comer()
            }
            "unicornio_dourado" -> when (a) {
                Ambiente.TRABALHO -> unicornio_dourado_trabalho()
                Ambiente.LAZER -> unicornio_dourado_lazer()
                Ambiente.CASA -> unicornio_dourado_casa()
                Ambiente.COMER -> unicornio_dourado_comer()
            }
            "unicornio_princesa" -> when (a) {
                Ambiente.TRABALHO -> unicornio_princesa_trabalho()
                Ambiente.LAZER -> unicornio_princesa_lazer()
                Ambiente.CASA -> unicornio_princesa_casa()
                Ambiente.COMER -> unicornio_princesa_comer()
            }
            "unicornio_sombrio" -> when (a) {
                Ambiente.TRABALHO -> unicornio_sombrio_trabalho()
                Ambiente.LAZER -> unicornio_sombrio_lazer()
                Ambiente.CASA -> unicornio_sombrio_casa()
                Ambiente.COMER -> unicornio_sombrio_comer()
            }
            else -> return null
        }
        synchronized(cache) { cache[k] = d }
        return d
    }
}

private fun cachorro_astronauta_trabalho(): CenarioDef = def(
    "cachorro_astronauta", Ambiente.TRABALHO, "trabalho", 0xFF1C2C5CL, 0xFF8A96AAL, 0xFFEAF4FFL, 0xFF10182AL,
    listOf(0xFFA8B4C8L, 0xFFDFE6F0L, 0xFF8A96AAL, 0xFF8A7A68L, 0xFFC8D0DCL, 0xFFF08030L, 0xFFEAF4FFL, 0xFFFFB050L),
    listOf(
                lz(500.0f, 120.0f, 360.0f, 0xFF58A8FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 10.0f, 160.0f, 0xFFEAF4FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 10.0f, 160.0f, 0xFFEAF4FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 130.0f, 130.0f, 0xFF9AB8E8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(500.0f, 100.0f, 160.0f, 0xFF58A8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(340.0f, 238.0f, 70.0f, 0xFFFF5A5A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 307.0f, 65.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(215.0f, 307.0f, 65.0f, 0xFFFFB050, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(275.0f, 310.0f, 52.0f, 0xFF58FFB0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(775.0f, 307.0f, 65.0f, 0xFF7AA8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(840.0f, 307.0f, 65.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(898.0f, 310.0f, 52.0f, 0xFFFF9A5A, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(500.0f, 120.0f, 0xFF58A8FF, 0.5f, 1980.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(150.0f, 130.0f, 0xFF9AB8E8, 0.3f, 715.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(500.0f, 100.0f, 0xFF58A8FF, 0.4f, 880.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(340.0f, 238.0f, 0xFFFF5A5A, 0.3f, 385.0f, 30.0f, 0.8f, false, P.FUNDO),
                fl(150.0f, 307.0f, 0xFF58D8FF, 0.3f, 357.5f, 30.0f, 0.1f, false, P.MEIO),
                fl(215.0f, 307.0f, 0xFFFFB050, 0.3f, 357.5f, 30.0f, 0.1f, false, P.MEIO),
                fl(275.0f, 310.0f, 0xFF58FFB0, 0.3f, 286.0f, 30.0f, 0.1f, false, P.MEIO),
                fl(775.0f, 307.0f, 0xFF7AA8FF, 0.3f, 357.5f, 30.0f, 0.1f, false, P.MEIO),
                fl(840.0f, 307.0f, 0xFF58D8FF, 0.3f, 357.5f, 30.0f, 0.1f, false, P.MEIO),
                fl(898.0f, 310.0f, 0xFFFF9A5A, 0.3f, 286.0f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFBFE0FF, 0xFFBFE0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 220.0f, 512.0f, 100.0f, 0xFFF8C8A0, 0xFFF8C8A0, 2, 0.5f, 5, 60.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 140.0f, 0xFFFFFFFF, 0xFFFFFFFF, 14, 0.8f, 2, 6.0f, false, false),
            ),
)

private fun cachorro_astronauta_lazer(): CenarioDef = def(
    "cachorro_astronauta", Ambiente.LAZER, "lazer", 0xFF7A4A5AL, 0xFFD88A5AL, 0xFFFFC890L, 0xFF3A1A1AL,
    listOf(0xFFA8B4C8L, 0xFFDFE6F0L, 0xFF8A96AAL, 0xFF8A7A68L, 0xFFC8D0DCL, 0xFFF08030L, 0xFFEAF4FFL, 0xFFFFB050L),
    listOf(
                lz(600.0f, 40.0f, 240.0f, 0xFFFFC890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 300.0f, 120.0f, 0xFFFFD8B0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 300.0f, 70.0f, 0xFFFF7A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(170.0f, 300.0f, 110.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 306.0f, 90.0f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 300.0f, 130.0f, 0xFFAEE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 300.0f, 60.0f, 0xFFFF4A4A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(301.0f, 352.0f, 60.0f, 0xFFFF4A4A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 90.0f, 210.0f, 0xFFFFC890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(850.0f, 330.0f, 90.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(600.0f, 40.0f, 0xFFFFC890, 0.4f, 1320.0f, 70.0f, 0.1f, true, P.FUNDO),
                fl(330.0f, 300.0f, 0xFFFFD8B0, 0.3f, 660.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(150.0f, 300.0f, 0xFFFF7A3A, 0.2f, 385.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(170.0f, 300.0f, 0xFF58D8FF, 0.3f, 605.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(300.0f, 306.0f, 0xFFFFCF70, 0.3f, 495.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(520.0f, 300.0f, 0xFFAEE8FF, 0.3f, 715.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(301.0f, 352.0f, 0xFFFF4A4A, 0.3f, 330.0f, 20.0f, 0.5f, false, P.MEIO),
                fl(880.0f, 90.0f, 0xFFFFC890, 0.5f, 1155.0f, 60.0f, 0.1f, true, P.MEIO),
                fl(850.0f, 330.0f, 0xFF58D8FF, 0.3f, 495.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VENTO, 26, 0.0f, 260.0f, 1024.0f, 400.0f, 0xFFE8A070, 0xFFF0C090, 1.6f, 7.0f, false, 0.7f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFD0A0, 0xFFFFD0A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 10, 0.0f, 250.0f, 1024.0f, 400.0f, 0xFFC8704A, 0xFFC8704A, 1.3f, 7.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 130.0f, 0xFFFFFFFF, 0xFFFFFFFF, 16, 0.8f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 220.0f, 512.0f, 100.0f, 0xFFF8C8A0, 0xFFF8C8A0, 3, 0.5f, 6, 50.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 160.0f, 0xFFFFE8D0, 0xFFFFE8D0, 14, 0.8f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 80.0f, 300.0f, 900.0f, 70.0f, 0xFFE8A070, 0xFFE8A070, 10, 0.5f, 6, 10.0f, false, false),
            ),
)

private fun cachorro_astronauta_casa(): CenarioDef = def(
    "cachorro_astronauta", Ambiente.CASA, "casa", 0xFF04061AL, 0xFF18285AL, 0xFFEAF4FFL, 0xFF10182AL,
    listOf(0xFFA8B4C8L, 0xFFDFE6F0L, 0xFF8A96AAL, 0xFF8A7A68L, 0xFFC8D0DCL, 0xFFF08030L, 0xFFEAF4FFL, 0xFFFFB050L),
    listOf(
                lz(400.0f, 10.0f, 160.0f, 0xFFEAF4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(135.0f, 140.0f, 130.0f, 0xFF58A8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(555.0f, 140.0f, 130.0f, 0xFF58A8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 175.0f, 80.0f, 0xFFFFB050, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(890.0f, 312.0f, 52.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(135.0f, 140.0f, 0xFF58A8FF, 0.3f, 715.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(555.0f, 140.0f, 0xFF58A8FF, 0.3f, 715.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(330.0f, 175.0f, 0xFFFFB050, 0.3f, 440.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(890.0f, 312.0f, 0xFF58D8FF, 0.3f, 286.0f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFBFE0FF, 0xFFBFE0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFF0FF, 0xFFDFF0FF, 26, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 60.0f, 40.0f, 220.0f, 80.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.8f, 2, 14.0f, false, false),
            ),
)

private fun cachorro_astronauta_comer(): CenarioDef = def(
    "cachorro_astronauta", Ambiente.COMER, "comer", 0xFF04061AL, 0xFF18285AL, 0xFFEAF4FFL, 0xFF10182AL,
    listOf(0xFFA8B4C8L, 0xFFDFE6F0L, 0xFF8A96AAL, 0xFF8A7A68L, 0xFFC8D0DCL, 0xFFF08030L, 0xFFEAF4FFL, 0xFFFFB050L),
    listOf(
                lz(400.0f, 10.0f, 160.0f, 0xFFEAF4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 100.0f, 200.0f, 0xFFBFE0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 280.0f, 90.0f, 0xFFFF7AD8, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 280.0f, 90.0f, 0xFFFF7AD8, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 301.0f, 136.0f, 0xFFFF7AD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 306.0f, 120.0f, 0xFFFF7AD8, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 100.0f, 0xFFBFE0FF, 0.3f, 1100.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(130.0f, 280.0f, 0xFFFF7AD8, 0.3f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(620.0f, 280.0f, 0xFFFF7AD8, 0.3f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(130.0f, 301.0f, 0xFFFF7AD8, 0.3f, 200.0f, 40.0f, 0.1f, false, P.MEIO),
                fl(900.0f, 306.0f, 0xFFFF7AD8, 0.3f, 200.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFB0E8, 0xFFFFB0E8, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFF0FF, 0xFFDFF0FF, 26, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 200.0f, 30.0f, 240.0f, 90.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.8f, 3, 12.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 60.0f, 220.0f, 240.0f, 140.0f, 0xFF9AFF9A, 0xFF9AFF9A, 10, 0.3f, 4, 7.0f, false, true),
            ),
)

private fun cachorro_caramelo_trabalho(): CenarioDef = def(
    "cachorro_caramelo", Ambiente.TRABALHO, "trabalho", 0xFF4A98D8L, 0xFFD4C4A0L, 0xFFFFE8B0L, 0xFF3A2A1AL,
    listOf(0xFFC8B898L, 0xFFE8D8B8L, 0xFFC8683AL, 0xFFA8683AL, 0xFF9AA0AAL, 0xFFF0C040L, 0xFFFFE8B0L, 0xFFFFCF70L),
    listOf(
                lz(250.0f, 70.0f, 35.2f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 70.0f, 35.2f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 110.0f, 170.0f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 24.0f, 110.0f, 0xFFFFFFFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 24.0f, 110.0f, 0xFFFFFFFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(250.0f, 70.0f, 0xFFFFF0C0, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 70.0f, 0xFFFFF0C0, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(400.0f, 110.0f, 0xFFFFF0C0, 0.4f, 935.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(150.0f, 24.0f, 0xFFFFFFFF, 0.2f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(610.0f, 24.0f, 0xFFFFFFFF, 0.2f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 40.0f, 100.0f, 300.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.7f, 5, 40.0f, false, false),
            ),
)

private fun cachorro_caramelo_lazer(): CenarioDef = def(
    "cachorro_caramelo", Ambiente.LAZER, "lazer", 0xFF4A98D8L, 0xFFE8D4A0L, 0xFFFFE8B0L, 0xFF3A2A1AL,
    listOf(0xFFC8B898L, 0xFFE8D8B8L, 0xFFC8683AL, 0xFFA8683AL, 0xFF9AA0AAL, 0xFFF0C040L, 0xFFFFE8B0L, 0xFFFFCF70L),
    listOf(
                lz(420.0f, 200.0f, 150.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 120.0f, 90.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(269.5f, 167.8f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(386.5f, 182.2f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(503.5f, 182.2f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(620.5f, 167.8f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(245.0f, 292.0f, 120.0f, 0xFFFFD060, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(348.0f, 250.0f, 70.0f, 0xFFFFE8A0, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(420.0f, 200.0f, 0xFFFFE8B0, 0.3f, 825.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(560.0f, 120.0f, 0xFFFFD890, 0.2f, 495.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(269.5f, 167.8f, 0xFFFFE8A0, 0.3f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(503.5f, 182.2f, 0xFFFFE8A0, 0.3f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(245.0f, 292.0f, 0xFFFFD060, 0.3f, 660.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(348.0f, 250.0f, 0xFFFFE8A0, 0.5f, 385.0f, 50.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 80.0f, 1024.0f, 330.0f, 0xFF6AB04A, 0xFFE8C040, 1.1f, 9.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A2A, 0xFF2A4A2A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 460.0f, 0.0f, 90.0f, 340.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 40.0f, 6.0f, 110.0f, 0xFF2A3A2A, 0xFF2A3A2A, 5, 0.8f, 5, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 430.0f, 10.0f, 90.0f, 300.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 3, 6.0f, false, false),
            ),
)

private fun cachorro_caramelo_casa(): CenarioDef = def(
    "cachorro_caramelo", Ambiente.CASA, "casa", 0xFFE8B878L, 0xFFA85A3AL, 0xFFFFD890L, 0xFF3A1A10L,
    listOf(0xFFC8B898L, 0xFFE8D8B8L, 0xFFC8683AL, 0xFFA8683AL, 0xFF9AA0AAL, 0xFFF0C040L, 0xFFFFE8B0L, 0xFFFFCF70L),
    listOf(
                lz(470.0f, 54.0f, 35.2f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 150.0f, 130.0f, 0xFFFFE8C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 120.0f, 90.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(470.0f, 54.0f, 0xFFFFD890, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(150.0f, 150.0f, 0xFFFFE8C0, 0.4f, 715.0f, 50.0f, 0.1f, true, P.FUNDO),
                fl(470.0f, 120.0f, 0xFFFFD890, 0.2f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 110.0f, 60.0f, 80.0f, 290.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 860.0f, 330.0f, 30.0f, 6.0f, 0xFFFFE8B0, 0xFFFFE8B0, 3, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun cachorro_caramelo_comer(): CenarioDef = def(
    "cachorro_caramelo", Ambiente.COMER, "comer", 0xFF4A98D8L, 0xFFE8D4A0L, 0xFFFFE8B0L, 0xFF3A2A1AL,
    listOf(0xFFC8B898L, 0xFFE8D8B8L, 0xFFC8683AL, 0xFFA8683AL, 0xFF9AA0AAL, 0xFFF0C040L, 0xFFFFE8B0L, 0xFFFFCF70L),
    listOf(
                lz(310.0f, 230.0f, 160.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 150.0f, 28.8f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(530.0f, 140.0f, 100.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(172.9f, 46.2f, 56.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(310.4f, 55.6f, 56.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(447.9f, 57.9f, 56.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(585.4f, 53.2f, 56.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 132.0f, 90.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(446.0f, 132.0f, 90.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(662.0f, 132.0f, 90.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(995.0f, 332.0f, 70.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(830.0f, 327.0f, 119.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(658.0f, 240.0f, 70.0f, 0xFFFFE8A0, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(310.0f, 230.0f, 0xFFFFD890, 0.4f, 880.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(700.0f, 150.0f, 0xFFFFD890, 0.2f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(530.0f, 140.0f, 0xFFFFD890, 0.3f, 550.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(172.9f, 46.2f, 0xFFFFE0A0, 0.3f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(447.9f, 57.9f, 0xFFFFE0A0, 0.3f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(150.0f, 132.0f, 0xFFFFD890, 0.3f, 495.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(446.0f, 132.0f, 0xFFFFD890, 0.3f, 495.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(662.0f, 132.0f, 0xFFFFD890, 0.3f, 495.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(995.0f, 332.0f, 0xFFFFD890, 0.2f, 385.0f, 30.0f, 0.4f, false, P.MEIO),
                fl(830.0f, 327.0f, 0xFFFFE8B0, 0.4f, 654.5f, 40.0f, 0.1f, false, P.MEIO),
                fl(658.0f, 240.0f, 0xFFFFE8A0, 0.5f, 385.0f, 50.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 8, 780.0f, 300.0f, 900.0f, 340.0f, 0xFFF4ECD8, 0xFFF4ECD8, 1.5f, 5.0f, false, 0.5f, P.MEIO),
                em(TipoParticula.BRILHO, 28, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A2A, 0xFF2A4A2A, 3, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 200.0f, 300.0f, 40.0f, 8.0f, 0xFFF4ECD8, 0xFFF4ECD8, 4, 0.1f, 7, 5.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 2, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 330.0f, 240.0f, 40.0f, 14.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.3f, 2, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 300.0f, 290.0f, 380.0f, 80.0f, 0xFFFFE8A0, 0xFFFFE8A0, 8, 0.6f, 7, 8.0f, false, true),
            ),
)

private fun cachorro_chef_trabalho(): CenarioDef = def(
    "cachorro_chef", Ambiente.TRABALHO, "trabalho", 0xFFDFE6EAL, 0xFF8A96A4L, 0xFFFFE0A0L, 0xFF202630L,
    listOf(0xFFAAB4BEL, 0xFFE8EEF2L, 0xFF8A94A0L, 0xFF7A4A2CL, 0xFFB8C0CCL, 0xFFD8A040L, 0xFFFFE0A0L, 0xFFFFB050L),
    listOf(
                lz(400.0f, 20.0f, 140.0f, 0xFFEAF4FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(585.0f, 135.0f, 140.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(95.0f, 16.0f, 110.0f, 0xFFEAF4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(395.0f, 16.0f, 110.0f, 0xFFEAF4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(635.0f, 16.0f, 110.0f, 0xFFEAF4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(250.0f, 332.0f, 70.0f, 0xFFFF9A40, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(202.0f, 317.0f, 18.0f, 0xFFFF9A40, 0.2f, TipoLuz.CHAMA, P.MEIO),
                lz(250.0f, 317.0f, 18.0f, 0xFFFF9A40, 0.2f, TipoLuz.CHAMA, P.MEIO),
                lz(298.0f, 317.0f, 18.0f, 0xFFFF9A40, 0.2f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(585.0f, 135.0f, 0xFFFFD890, 0.4f, 770.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(95.0f, 16.0f, 0xFFEAF4FF, 0.3f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(395.0f, 16.0f, 0xFFEAF4FF, 0.3f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(635.0f, 16.0f, 0xFFEAF4FF, 0.3f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(250.0f, 332.0f, 0xFFFF9A40, 0.3f, 385.0f, 30.0f, 0.8f, false, P.MEIO),
                fl(250.0f, 320.0f, 0xFFFF9A40, 0.5f, 220.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 200.0f, 250.0f, 300.0f, 330.0f, 0xFFFFC060, 0xFFFF8030, 1.0f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 250.0f, 320.0f, 70.0f, 12.0f, 0xFFF4F4F4, 0xFFF4F4F4, 6, 0.2f, 3, 4.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 640.0f, 330.0f, 40.0f, 8.0f, 0xFFF4F4F4, 0xFFF4F4F4, 3, 0.1f, 4, 5.0f, false, false),
            ),
)

private fun cachorro_chef_lazer(): CenarioDef = def(
    "cachorro_chef", Ambiente.LAZER, "lazer", 0xFF5A98D0L, 0xFFF0B878L, 0xFFFFD890L, 0xFF2A2010L,
    listOf(0xFFAAB4BEL, 0xFFE8EEF2L, 0xFF8A94A0L, 0xFF7A4A2CL, 0xFFB8C0CCL, 0xFFD8A040L, 0xFFFFE0A0L, 0xFFFFB050L),
    listOf(
                lz(420.0f, 280.0f, 90.0f, 0xFFFFB050, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 160.0f, 130.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 40.0f, 220.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(41.2f, 112.2f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(228.2f, 129.5f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(415.2f, 133.8f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(602.2f, 125.2f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 20.0f, 260.0f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 354.4f, 56.0f, 0xFFFF7A2A, 0.3f, TipoLuz.BRASA, P.MEIO),
                lz(250.0f, 328.0f, 34.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(420.0f, 280.0f, 0xFFFFB050, 0.3f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(420.0f, 160.0f, 0xFFFFD890, 0.3f, 715.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(150.0f, 40.0f, 0xFFFFE0A0, 0.3f, 1210.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(41.2f, 112.2f, 0xFFFFE8A0, 0.2f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(415.2f, 133.8f, 0xFFFFE8A0, 0.2f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(560.0f, 20.0f, 0xFFFFF0C0, 0.4f, 1430.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(250.0f, 328.0f, 0xFFFFB060, 0.2f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 10, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 28, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 60.0f, 1024.0f, 330.0f, 0xFF6AB04A, 0xFFE8C040, 1.1f, 9.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A3A2A, 0xFF2A3A2A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 230.0f, 0.0f, 90.0f, 340.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFE8C8, 0xFFFFE8C8, 2, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 30.0f, 6.0f, 110.0f, 0xFF2A3A2A, 0xFF2A3A2A, 5, 0.8f, 4, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 520.0f, 20.0f, 90.0f, 300.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 270.0f, 270.0f, 40.0f, 50.0f, 0xFFEEEEEE, 0xFFEEEEEE, 6, 0.5f, 3, 5.0f, false, false),
            ),
)

private fun cachorro_chef_casa(): CenarioDef = def(
    "cachorro_chef", Ambiente.CASA, "casa", 0xFF0A0E22L, 0xFF7A4A2CL, 0xFFFFC080L, 0xFF1A1008L,
    listOf(0xFFAAB4BEL, 0xFFE8EEF2L, 0xFF8A94A0L, 0xFF7A4A2CL, 0xFFB8C0CCL, 0xFFD8A040L, 0xFFFFE0A0L, 0xFFFFB050L),
    listOf(
                lz(460.0f, 40.0f, 38.4f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 125.0f, 120.0f, 0xFF7AA0D8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(670.0f, 190.0f, 90.0f, 0xFFFFB050, 0.2f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(460.0f, 40.0f, 0xFFFFCF70, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 125.0f, 0xFF7AA0D8, 0.3f, 660.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(670.0f, 190.0f, 0xFFFFB050, 0.2f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 160.0f, 0xFFDFF0FF, 0xFFDFF0FF, 14, 0.8f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 460.0f, 330.0f, 20.0f, 4.0f, 0xFFFFE8B0, 0xFFFFE8B0, 2, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun cachorro_chef_comer(): CenarioDef = def(
    "cachorro_chef", Ambiente.COMER, "comer", 0xFF6A1E26L, 0xFF3A2418L, 0xFFFFC890L, 0xFF1A0A08L,
    listOf(0xFFAAB4BEL, 0xFFE8EEF2L, 0xFF8A94A0L, 0xFF7A4A2CL, 0xFFB8C0CCL, 0xFFD8A040L, 0xFFFFE0A0L, 0xFFFFB050L),
    listOf(
                lz(30.0f, 120.0f, 36.0f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(250.0f, 120.0f, 36.0f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(500.0f, 120.0f, 36.0f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(720.0f, 120.0f, 36.0f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(430.0f, 100.0f, 150.0f, 0xFFFFC070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(226.0f, 303.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(516.0f, 303.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(806.0f, 303.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(488.3f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(501.0f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(513.7f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(526.3f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(539.0f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(551.7f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(206.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(218.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(230.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(242.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(254.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(786.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(798.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(810.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(822.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(834.0f, 57.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(30.0f, 120.0f, 0xFFFFB050, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(250.0f, 120.0f, 0xFFFFB050, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(500.0f, 120.0f, 0xFFFFB050, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(720.0f, 120.0f, 0xFFFFB050, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(430.0f, 100.0f, 0xFFFFC070, 0.3f, 825.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(226.0f, 311.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(516.0f, 311.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(806.0f, 311.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 500.0f, 280.0f, 540.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.0f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 160.0f, 0xFFDFF0FF, 0xFFDFF0FF, 14, 0.8f, 4, 6.0f, false, false),
            ),
)

private fun cachorro_copiador_trabalho(): CenarioDef = def(
    "cachorro_copiador", Ambiente.TRABALHO, "trabalho", 0xFF3A5A7AL, 0xFFB8C080L, 0xFFFFE8B0L, 0xFF1C1008L,
    listOf(0xFF6A6A70L, 0xFFAAAAB0L, 0xFFB8C080L, 0xFF6A4A2CL, 0xFF8A8A96L, 0xFFD8B050L, 0xFFFFE8B0L, 0xFFFFB050L),
    listOf(
                lz(200.0f, 64.0f, 41.6f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(570.0f, 64.0f, 41.6f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 175.0f, 170.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 100.0f, 90.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(280.0f, 330.0f, 24.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(200.0f, 64.0f, 0xFFFFCF70, 0.4f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(570.0f, 64.0f, 0xFFFFCF70, 0.4f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(385.0f, 175.0f, 0xFFFFE0A0, 0.3f, 935.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(150.0f, 100.0f, 0xFFFFD890, 0.2f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(280.0f, 330.0f, 0xFFFFA850, 0.3f, 160.0f, 30.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 6, 270.0f, 290.0f, 300.0f, 330.0f, 0xFFFFC060, 0xFFFF8030, 1.0f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 70.0f, 110.0f, 250.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1, 0.2f, 3, 6.0f, false, false),
            ),
)

private fun cachorro_copiador_lazer(): CenarioDef = def(
    "cachorro_copiador", Ambiente.LAZER, "lazer", 0xFF3A5A7AL, 0xFFA89870L, 0xFFFFD8A0L, 0xFF14301AL,
    listOf(0xFF6A6A70L, 0xFFAAAAB0L, 0xFFB8C080L, 0xFF6A4A2CL, 0xFF8A8A96L, 0xFFD8B050L, 0xFFFFE8B0L, 0xFFFFB050L),
    listOf(
                lz(423.0f, 300.0f, 32.0f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(423.0f, 300.0f, 100.0f, 0xFFFFCF70, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 20.0f, 240.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(423.0f, 300.0f, 0xFFFFCF70, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(423.0f, 300.0f, 0xFFFFCF70, 0.3f, 550.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(200.0f, 20.0f, 0xFFFFE0A0, 0.4f, 1320.0f, 70.0f, 0.1f, true, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF4A8A3A, 0xFF8AC858, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 10, 0.0f, 280.0f, 1024.0f, 400.0f, 0xFFD8C898, 0xFFD8C898, 1.3f, 8.0f, false, 0.5f, P.MEIO),
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 150.0f, 0.0f, 70.0f, 340.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1, 0.3f, 2, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 460.0f, 0.0f, 90.0f, 340.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFF8E0C0, 0xFFF8E0C0, 2, 0.6f, 5, 45.0f, false, false),
            ),
)

private fun cachorro_copiador_casa(): CenarioDef = def(
    "cachorro_copiador", Ambiente.CASA, "casa", 0xFF0A0E22L, 0xFFA8B078L, 0xFFFFD890L, 0xFF10080AL,
    listOf(0xFF6A6A70L, 0xFFAAAAB0L, 0xFFB8C080L, 0xFF6A4A2CL, 0xFF8A8A96L, 0xFFD8B050L, 0xFFFFE8B0L, 0xFFFFB050L),
    listOf(
                lz(330.0f, 40.0f, 38.4f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 40.0f, 38.4f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(340.0f, 180.0f, 130.0f, 0xFF7AA0D8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(85.0f, 180.0f, 110.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(475.0f, 180.0f, 110.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(705.0f, 190.0f, 90.0f, 0xFFFFE0A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(590.0f, 335.0f, 30.0f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 40.0f, 0xFFFFCF70, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(620.0f, 40.0f, 0xFFFFCF70, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(340.0f, 180.0f, 0xFF7AA0D8, 0.3f, 715.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(85.0f, 180.0f, 0xFFFFD890, 0.3f, 605.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(475.0f, 180.0f, 0xFFFFD890, 0.3f, 605.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(705.0f, 190.0f, 0xFFFFE0A0, 0.2f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(590.0f, 335.0f, 0xFFFFCF80, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 280.0f, 120.0f, 400.0f, 330.0f, 0xFFC8FF90, 0xFFFFF0A0, 1.3f, 10.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 170.0f, 0xFFDFF0FF, 0xFFDFF0FF, 18, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 60.0f, 80.0f, 250.0f, 0xFFC8D8FF, 0xFFC8D8FF, 1, 0.2f, 5, 6.0f, false, false),
            ),
)

private fun cachorro_copiador_comer(): CenarioDef = def(
    "cachorro_copiador", Ambiente.COMER, "comer", 0xFF0A0E22L, 0xFF4A3A2CL, 0xFFFFB878L, 0xFF10080AL,
    listOf(0xFF6A6A70L, 0xFFAAAAB0L, 0xFFB8C080L, 0xFF6A4A2CL, 0xFF8A8A96L, 0xFFD8B050L, 0xFFFFE8B0L, 0xFFFFB050L),
    listOf(
                lz(200.0f, 306.1f, 30.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(450.0f, 306.1f, 30.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(30.0f, 46.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 54.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(210.0f, 46.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 54.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(390.0f, 46.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 54.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(570.0f, 46.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(660.0f, 54.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(750.0f, 46.0f, 32.0f, 0xFFE83A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 300.0f, 110.0f, 0xFFFFE0A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 310.0f, 120.0f, 0xFFFFE0A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 300.0f, 110.0f, 0xFFFFE0A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(740.0f, 316.0f, 198.0f, 0xFFFFA050, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(280.0f, 130.0f, 44.8f, 0xFFE83A3A, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 306.1f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(450.0f, 306.1f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(30.0f, 46.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(120.0f, 54.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(210.0f, 46.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(300.0f, 54.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(390.0f, 46.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 54.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(570.0f, 46.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(660.0f, 54.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(750.0f, 46.0f, 0xFFE83A3A, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(150.0f, 300.0f, 0xFFFFE0A0, 0.2f, 605.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(420.0f, 310.0f, 0xFFFFE0A0, 0.2f, 660.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(650.0f, 300.0f, 0xFFFFE0A0, 0.2f, 605.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(740.0f, 316.0f, 0xFFFFA050, 0.4f, 1089.0f, 30.0f, 0.5f, false, P.MEIO),
                fl(280.0f, 130.0f, 0xFFE83A3A, 0.4f, 252.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 10, 720.0f, 280.0f, 800.0f, 340.0f, 0xFFF4ECD8, 0xFFF4ECD8, 1.6f, 5.0f, false, 0.5f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFE8A0, 0xFFC8FF90, 1.3f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 170.0f, 0xFFDFF0FF, 0xFFDFF0FF, 22, 0.9f, 6, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 720.0f, 320.0f, 90.0f, 12.0f, 0xFFF4ECD8, 0xFFF4ECD8, 6, 0.2f, 7, 4.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 280.0f, 142.0f, 10.0f, 14.0f, 0xFFFF5030, 0xFFFFB060, 1, 0.9f, 2, 6.0f, false, false),
            ),
)

private fun cachorro_cosmico_trabalho(): CenarioDef = def(
    "cachorro_cosmico", Ambiente.TRABALHO, "trabalho", 0xFF0A1236L, 0xFF3A4A6CL, 0xFFBFE8FFL, 0xFF0C1020L,
    listOf(0xFF3A4A6AL, 0xFF7A8AB0L, 0xFF8A90A8L, 0xFF7A5A48L, 0xFF9AA6C0L, 0xFFF0C040L, 0xFFBFE8FFL, 0xFF58D8FFL),
    listOf(
                lz(110.0f, 135.0f, 144.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(635.0f, 125.0f, 171.0f, 0xFF7AA8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(345.0f, 163.0f, 130.0f, 0xFF58A8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 118.0f, 90.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(635.0f, 105.0f, 90.0f, 0xFF7AA8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(670.0f, 252.0f, 60.0f, 0xFFFF5A5A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(990.0f, 355.0f, 50.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(170.0f, 303.0f, 72.8f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(238.0f, 305.0f, 67.6f, 0xFF7AA8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(298.0f, 308.0f, 52.0f, 0xFF58FFB0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 318.0f, 48.4f, 0xFF58D8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(110.0f, 135.0f, 0xFF58D8FF, 0.4f, 792.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(635.0f, 125.0f, 0xFF7AA8FF, 0.4f, 940.5f, 60.0f, 0.2f, false, P.FUNDO),
                fl(345.0f, 163.0f, 0xFF58A8FF, 0.4f, 715.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(110.0f, 118.0f, 0xFF58D8FF, 0.3f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(635.0f, 105.0f, 0xFF7AA8FF, 0.3f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(670.0f, 252.0f, 0xFFFF5A5A, 0.3f, 330.0f, 30.0f, 0.8f, false, P.FUNDO),
                fl(990.0f, 355.0f, 0xFF58FF9A, 0.2f, 275.0f, 20.0f, 0.5f, false, P.MEIO),
                fl(170.0f, 303.0f, 0xFF58D8FF, 0.3f, 400.4f, 30.0f, 0.1f, false, P.MEIO),
                fl(238.0f, 305.0f, 0xFF7AA8FF, 0.3f, 371.8f, 30.0f, 0.1f, false, P.MEIO),
                fl(298.0f, 308.0f, 0xFF58FFB0, 0.3f, 286.0f, 30.0f, 0.1f, false, P.MEIO),
                fl(760.0f, 318.0f, 0xFF58D8FF, 0.8f, 266.2f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFF0FF, 0xFFDFF0FF, 26, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 40.0f, 30.0f, 200.0f, 80.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.8f, 2, 14.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 120.0f, 300.0f, 240.0f, 70.0f, 0xFF58D8FF, 0xFF58D8FF, 12, 0.5f, 4, 6.0f, false, true),
            ),
)

private fun cachorro_cosmico_lazer(): CenarioDef = def(
    "cachorro_cosmico", Ambiente.LAZER, "lazer", 0xFF04061AL, 0xFF3A4A86L, 0xFFDDE6FFL, 0xFF0C1020L,
    listOf(0xFF3A4A6AL, 0xFF7A8AB0L, 0xFF8A90A8L, 0xFF7A5A48L, 0xFF9AA6C0L, 0xFFF0C040L, 0xFFBFE8FFL, 0xFF58D8FFL),
    listOf(
                lz(470.0f, 272.0f, 120.0f, 0xFFFFD86A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 270.0f, 90.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 272.0f, 90.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 300.0f, 90.0f, 0xFF9AE0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(410.0f, 334.0f, 60.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(384.0f, 230.0f, 70.0f, 0xFFFFE8A0, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(470.0f, 272.0f, 0xFFFFD86A, 0.3f, 660.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(200.0f, 270.0f, 0xFFFFE8A0, 0.3f, 495.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(700.0f, 272.0f, 0xFFFFE8A0, 0.3f, 495.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(600.0f, 300.0f, 0xFF9AE0FF, 0.2f, 495.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(410.0f, 334.0f, 0xFFFFE8A0, 0.2f, 330.0f, 30.0f, 0.4f, false, P.MEIO),
                fl(384.0f, 230.0f, 0xFFFFE8A0, 0.6f, 385.0f, 50.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFDDE6FF, 0xFFDDE6FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 10, 0.0f, 280.0f, 1024.0f, 390.0f, 0xFFAAB2CC, 0xFFAAB2CC, 1.2f, 9.0f, false, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFF0FF, 0xFFDFF0FF, 34, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 200.0f, 20.0f, 240.0f, 90.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.9f, 3, 11.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 400.0f, 230.0f, 140.0f, 120.0f, 0xFFFFF0A0, 0xFFFFF0A0, 10, 0.9f, 6, 6.0f, false, false),
            ),
)

private fun cachorro_cosmico_casa(): CenarioDef = def(
    "cachorro_cosmico", Ambiente.CASA, "casa", 0xFF0A1236L, 0xFF7A5A48L, 0xFFFFC890L, 0xFF1A1018L,
    listOf(0xFF3A4A6AL, 0xFF7A8AB0L, 0xFF8A90A8L, 0xFF7A5A48L, 0xFF9AA6C0L, 0xFFF0C040L, 0xFFBFE8FFL, 0xFF58D8FFL),
    listOf(
                lz(46.7f, 35.2f, 28.0f, 0xFFFF7A7A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(128.0f, 45.0f, 28.0f, 0xFFFFD86A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(209.3f, 35.2f, 28.0f, 0xFF9AFF8A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(539.0f, 39.2f, 28.0f, 0xFFFF7A7A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(617.0f, 50.8f, 28.0f, 0xFFFFD86A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(695.0f, 45.0f, 28.0f, 0xFF9AFF8A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 90.0f, 38.4f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 150.0f, 140.0f, 0xFF7AA8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 130.0f, 80.0f, 0xFF2A4A8A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 70.0f, 70.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(790.0f, 322.0f, 52.8f, 0xFFFFB050, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 311.0f, 104.5f, 0xFFFF9A50, 0.5f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(128.0f, 42.0f, 0xFFFFD86A, 0.4f, 240.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(630.0f, 48.0f, 0xFFFFD86A, 0.4f, 240.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(480.0f, 90.0f, 0xFFFFCF70, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(420.0f, 150.0f, 0xFF7AA8FF, 0.3f, 770.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(160.0f, 130.0f, 0xFF2A4A8A, 0.2f, 440.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(560.0f, 70.0f, 0xFFFFD890, 0.2f, 385.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(790.0f, 322.0f, 0xFFFFB050, 0.8f, 290.4f, 30.0f, 0.3f, false, P.MEIO),
                fl(640.0f, 311.0f, 0xFFFF9A50, 0.9f, 352.0f, 85.0f, 1.0f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0B0, 0xFFFFE0B0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 600.0f, 270.0f, 680.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFF0FF, 0xFFDFF0FF, 24, 0.9f, 7, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 900.0f, 340.0f, 40.0f, 6.0f, 0xFFFFE8B0, 0xFFFFE8B0, 4, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun cachorro_cosmico_comer(): CenarioDef = def(
    "cachorro_cosmico", Ambiente.COMER, "comer", 0xFF04061AL, 0xFF3A4A86L, 0xFFFFE8A0L, 0xFF0C1020L,
    listOf(0xFF3A4A6AL, 0xFF7A8AB0L, 0xFF8A90A8L, 0xFF7A5A48L, 0xFF9AA6C0L, 0xFFF0C040L, 0xFFBFE8FFL, 0xFF58D8FFL),
    listOf(
                lz(70.0f, 266.1f, 28.0f, 0xFFFF7A7A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(170.0f, 281.1f, 28.0f, 0xFFFFD86A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(270.0f, 281.1f, 28.0f, 0xFF9AFF8A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(370.0f, 266.1f, 28.0f, 0xFF7AD8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 330.0f, 100.0f, 0xFFFFD86A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 298.0f, 100.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 294.0f, 100.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(225.0f, 326.0f, 70.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(981.0f, 320.8f, 70.0f, 0xFFBFE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(183.6f, 204.3f, 28.0f, 0xFFFF7A7A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(270.9f, 216.2f, 28.0f, 0xFFFFD86A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(358.2f, 213.8f, 28.0f, 0xFF9AFF8A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(445.5f, 197.2f, 28.0f, 0xFF7AD8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(220.0f, 280.0f, 0xFFFFD86A, 0.4f, 240.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(300.0f, 330.0f, 0xFFFFD86A, 0.3f, 550.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(420.0f, 298.0f, 0xFFFFE8A0, 0.3f, 550.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(560.0f, 294.0f, 0xFFFFE8A0, 0.3f, 550.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(225.0f, 326.0f, 0xFF58FF9A, 0.2f, 385.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(981.0f, 320.8f, 0xFFBFE8FF, 0.3f, 385.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(300.0f, 214.0f, 0xFFFFD86A, 0.4f, 240.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 780.0f, 320.0f, 900.0f, 360.0f, 0xFFF4ECD8, 0xFFF4ECD8, 1.5f, 5.0f, false, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFF0FF, 0xFFDFF0FF, 30, 0.9f, 9, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 860.0f, 330.0f, 60.0f, 10.0f, 0xFFF4ECD8, 0xFFF4ECD8, 5, 0.2f, 7, 5.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 100.0f, 40.0f, 220.0f, 70.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.8f, 8, 15.0f, false, false),
            ),
)

private fun cachorro_dalmata_trabalho(): CenarioDef = def(
    "cachorro_dalmata", Ambiente.TRABALHO, "trabalho", 0xFF06081AL, 0xFF2E3652L, 0xFFBFE8FFL, 0xFF080C14L,
    listOf(0xFF1C2438L, 0xFF4A5A7AL, 0xFF2A3048L, 0xFF4A3226L, 0xFFAAB0BCL, 0xFFD8B050L, 0xFFBFE8FFL, 0xFFFFD890L),
    listOf(
                lz(385.0f, 106.0f, 567.0f, 0xFF58D8FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(90.0f, 260.0f, 126.0f, 0xFF4A8AFF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(680.0f, 260.0f, 126.0f, 0xFF4A8AFF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 80.0f, 200.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 85.0f, 200.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(90.0f, 240.0f, 110.0f, 0xFF4A8AFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(680.0f, 240.0f, 110.0f, 0xFF4AFF9A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 168.0f, 160.0f, 0xFFFFD05A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(40.0f, 70.0f, 120.0f, 0xFF4A8AFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 70.0f, 120.0f, 0xFF4AFF9A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 70.0f, 120.0f, 0xFFFFD05A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 70.0f, 120.0f, 0xFFFF7A7A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 214.0f, 100.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(930.0f, 214.0f, 100.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 184.0f, 100.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(200.0f, 302.0f, 110.0f, 0xFF4AFF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(840.0f, 302.0f, 110.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 352.0f, 60.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(134.0f, 307.0f, 62.4f, 0xFF4AFF9A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(200.0f, 307.0f, 62.4f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(266.0f, 307.0f, 62.4f, 0xFFFF7A7A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(774.0f, 307.0f, 62.4f, 0xFF4AFF9A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(840.0f, 307.0f, 62.4f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(906.0f, 307.0f, 62.4f, 0xFFFF7A7A, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(385.0f, 106.0f, 0xFF58D8FF, 0.6f, 3118.5f, 60.0f, 0.2f, false, P.FUNDO),
                fl(90.0f, 260.0f, 0xFF4A8AFF, 0.4f, 693.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(680.0f, 260.0f, 0xFF4A8AFF, 0.4f, 693.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(385.0f, 85.0f, 0xFF58D8FF, 0.4f, 1100.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(90.0f, 240.0f, 0xFF4A8AFF, 0.3f, 605.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(680.0f, 240.0f, 0xFF4AFF9A, 0.3f, 605.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(385.0f, 168.0f, 0xFFFFD05A, 0.3f, 880.0f, 40.0f, 0.5f, false, P.FUNDO),
                fl(40.0f, 70.0f, 0xFF4A8AFF, 0.3f, 660.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(240.0f, 70.0f, 0xFF4AFF9A, 0.3f, 660.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(470.0f, 70.0f, 0xFFFFD05A, 0.3f, 660.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(700.0f, 70.0f, 0xFFFF7A7A, 0.3f, 660.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(110.0f, 214.0f, 0xFFFFE8B0, 0.4f, 550.0f, 40.0f, 0.4f, false, P.MEIO),
                fl(930.0f, 214.0f, 0xFFFFE8B0, 0.4f, 550.0f, 40.0f, 0.4f, false, P.MEIO),
                fl(520.0f, 184.0f, 0xFFFFE8B0, 0.3f, 550.0f, 40.0f, 0.4f, false, P.MEIO),
                fl(200.0f, 302.0f, 0xFF4AFF9A, 0.2f, 605.0f, 30.0f, 0.5f, false, P.MEIO),
                fl(840.0f, 302.0f, 0xFF58D8FF, 0.2f, 605.0f, 30.0f, 0.5f, false, P.MEIO),
                fl(470.0f, 352.0f, 0xFFFFD890, 0.2f, 330.0f, 30.0f, 0.4f, false, P.MEIO),
                fl(134.0f, 307.0f, 0xFF4AFF9A, 0.3f, 343.2f, 30.0f, 0.1f, false, P.MEIO),
                fl(200.0f, 307.0f, 0xFF58D8FF, 0.3f, 343.2f, 30.0f, 0.1f, false, P.MEIO),
                fl(266.0f, 307.0f, 0xFFFF7A7A, 0.3f, 343.2f, 30.0f, 0.1f, false, P.MEIO),
                fl(774.0f, 307.0f, 0xFF4AFF9A, 0.3f, 343.2f, 30.0f, 0.1f, false, P.MEIO),
                fl(840.0f, 307.0f, 0xFF58D8FF, 0.3f, 343.2f, 30.0f, 0.1f, false, P.MEIO),
                fl(906.0f, 307.0f, 0xFFFF7A7A, 0.3f, 343.2f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 140.0f, 0xFFDFF0FF, 0xFFDFF0FF, 14, 0.8f, 2, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 90.0f, 80.0f, 600.0f, 90.0f, 0xFF7AFFC0, 0xFF7AFFC0, 12, 0.8f, 8, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 300.0f, 260.0f, 400.0f, 100.0f, 0xFFFFD890, 0xFFFFD890, 8, 0.6f, 2, 8.0f, false, true),
            ),
)

private fun cachorro_dalmata_lazer(): CenarioDef = def(
    "cachorro_dalmata", Ambiente.LAZER, "lazer", 0xFF4A98D8L, 0xFFC8E0C0L, 0xFFFFF0C0L, 0xFF14301AL,
    listOf(0xFF1C2438L, 0xFF4A5A7AL, 0xFF2A3048L, 0xFF4A3226L, 0xFFAAB0BCL, 0xFFD8B050L, 0xFFBFE8FFL, 0xFFFFD890L),
    listOf(
                lz(500.0f, 40.0f, 250.0f, 0xFFFFF0C0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(115.0f, 292.0f, 90.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(49.0f, 308.3f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(125.0f, 316.0f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(201.0f, 308.3f, 50.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 280.0f, 80.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 280.0f, 80.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(268.0f, 256.0f, 80.0f, 0xFFFFE8A0, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(818.0f, 256.0f, 80.0f, 0xFFFFE8A0, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 368.0f, 60.0f, 0xFFFFFFFF, 0.1f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(500.0f, 40.0f, 0xFFFFF0C0, 0.5f, 1375.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(115.0f, 292.0f, 0xFFFFE8A0, 0.3f, 495.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(49.0f, 308.3f, 0xFFFFE8A0, 0.3f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(201.0f, 308.3f, 0xFFFFE8A0, 0.3f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(300.0f, 280.0f, 0xFFFFE8A0, 0.2f, 440.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(600.0f, 280.0f, 0xFFFFE8A0, 0.2f, 440.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(268.0f, 256.0f, 0xFFFFE8A0, 0.5f, 440.0f, 50.0f, 0.1f, false, P.MEIO),
                fl(818.0f, 256.0f, 0xFFFFE8A0, 0.5f, 440.0f, 50.0f, 0.1f, false, P.MEIO),
                fl(560.0f, 368.0f, 0xFFFFFFFF, 0.1f, 330.0f, 20.0f, 0.4f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 8, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 80.0f, 1024.0f, 330.0f, 0xFF6AB04A, 0xFFE8C040, 1.1f, 9.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A2A, 0xFF2A4A2A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 0.0f, 80.0f, 340.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 40.0f, 6.0f, 110.0f, 0xFF2A3A2A, 0xFF2A3A2A, 4, 0.8f, 6, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 460.0f, 10.0f, 90.0f, 300.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 3, 6.0f, false, false),
            ),
)

private fun cachorro_dalmata_casa(): CenarioDef = def(
    "cachorro_dalmata", Ambiente.CASA, "casa", 0xFF141A3AL, 0xFF4A382AL, 0xFFFFD8A0L, 0xFF14100EL,
    listOf(0xFF1C2438L, 0xFF4A5A7AL, 0xFF2A3048L, 0xFF4A3226L, 0xFFAAB0BCL, 0xFFD8B050L, 0xFFBFE8FFL, 0xFFFFD890L),
    listOf(
                lz(355.0f, 150.0f, 220.0f, 0xFF7A8AD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(680.0f, 170.0f, 90.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(90.0f, 319.0f, 112.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(690.0f, 326.0f, 98.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(355.0f, 150.0f, 0xFF7A8AD8, 0.4f, 1210.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(680.0f, 170.0f, 0xFFFFD890, 0.2f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(90.0f, 319.0f, 0xFFFFD890, 0.5f, 616.0f, 40.0f, 0.1f, false, P.MEIO),
                fl(690.0f, 326.0f, 0xFFFFD890, 0.5f, 539.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0B0, 0xFFFFE0B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 160.0f, 0xFFDFF0FF, 0xFFDFF0FF, 16, 0.8f, 3, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 60.0f, 40.0f, 200.0f, 70.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.7f, 4, 16.0f, false, false),
            ),
)

private fun cachorro_dalmata_comer(): CenarioDef = def(
    "cachorro_dalmata", Ambiente.COMER, "comer", 0xFF8A4A8AL, 0xFFA86A5AL, 0xFFFFC0A0L, 0xFF1C1030L,
    listOf(0xFF1C2438L, 0xFF4A5A7AL, 0xFF2A3048L, 0xFF4A3226L, 0xFFAAB0BCL, 0xFFD8B050L, 0xFFBFE8FFL, 0xFFFFD890L),
    listOf(
                lz(47.5f, 40.1f, 28.0f, 0xFFFF7A7A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(142.5f, 55.1f, 28.0f, 0xFFFFD86A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(237.5f, 55.1f, 28.0f, 0xFF9AFF8A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(332.5f, 40.1f, 28.0f, 0xFF7AD8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(428.5f, 40.1f, 28.0f, 0xFFFF7A7A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(525.5f, 55.1f, 28.0f, 0xFFFFD86A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(622.5f, 55.1f, 28.0f, 0xFF9AFF8A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(719.5f, 40.1f, 28.0f, 0xFF7AD8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 120.0f, 130.0f, 0xFFFFA860, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 100.0f, 150.0f, 0xFFC870A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 130.0f, 120.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 328.0f, 40.0f, 0xFFFFA050, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(190.0f, 54.0f, 0xFFFFD86A, 0.4f, 240.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(574.0f, 54.0f, 0xFFFFD86A, 0.4f, 240.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(190.0f, 120.0f, 0xFFFFA860, 0.3f, 715.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(420.0f, 100.0f, 0xFFC870A0, 0.3f, 825.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(700.0f, 130.0f, 0xFFFFD890, 0.3f, 660.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(560.0f, 328.0f, 0xFFFFA050, 0.6f, 260.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 6, 540.0f, 300.0f, 580.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.0f, 3.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.MEIO, 556.0f, 316.0f, 12.0f, 20.0f, 0xFFFF9A40, 0xFFFFE080, 1, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 100.0f, 0xFF2A1A3A, 0xFF2A1A3A, 3, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 100.0f, 512.0f, 100.0f, 0xFFF8A8A0, 0xFFF8A8A0, 2, 0.6f, 5, 45.0f, false, false),
            ),
)

private fun cachorro_javali_trabalho(): CenarioDef = def(
    "cachorro_javali", Ambiente.TRABALHO, "trabalho", 0xFF4A7AA8L, 0xFF5A4028L, 0xFFFFC080L, 0xFF14100CL,
    listOf(0xFF5A5A60L, 0xFF8A8A90L, 0xFF5A4A32L, 0xFF5A3C28L, 0xFF7A7A84L, 0xFFC8A050L, 0xFFFFD890L, 0xFFFF9A40L),
    listOf(
                lz(250.0f, 50.0f, 35.2f, 0xFFFFB050, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 150.0f, 140.0f, 0xFFFFB868, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 150.0f, 150.0f, 0xFFFF8A30, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(830.0f, 294.0f, 180.5f, 0xFFFF9A40, 0.5f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(250.0f, 50.0f, 0xFFFFB050, 0.4f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(380.0f, 150.0f, 0xFFFFB868, 0.3f, 770.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(640.0f, 150.0f, 0xFFFF8A30, 0.3f, 825.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(830.0f, 294.0f, 0xFFFF9A40, 0.9f, 608.0f, 85.0f, 1.0f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 770.0f, 280.0f, 890.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.2f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 830.0f, 330.0f, 60.0f, 10.0f, 0xFF9A8A7A, 0xFF9A8A7A, 5, 0.2f, 3, 5.0f, false, false),
            ),
)

private fun cachorro_javali_lazer(): CenarioDef = def(
    "cachorro_javali", Ambiente.LAZER, "lazer", 0xFF4A7AA8L, 0xFFB8C0A8L, 0xFFFFF0D0L, 0xFF14301AL,
    listOf(0xFF5A5A60L, 0xFF8A8A90L, 0xFF5A4A32L, 0xFF5A3C28L, 0xFF7A7A84L, 0xFFC8A050L, 0xFFFFD890L, 0xFFFF9A40L),
    listOf(
                lz(386.0f, 260.0f, 190.0f, 0xFFBFE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 60.0f, 240.0f, 0xFFFFF0D0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 190.0f, 120.0f, 0xFFE8F4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(386.0f, 260.0f, 0xFFBFE8FF, 0.4f, 1045.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(120.0f, 60.0f, 0xFFFFF0D0, 0.4f, 1320.0f, 70.0f, 0.1f, true, P.FUNDO),
                fl(640.0f, 190.0f, 0xFFE8F4FF, 0.2f, 660.0f, 60.0f, 0.4f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.VENTO, 12, 0.0f, 120.0f, 1024.0f, 380.0f, 0xFFE8F0F4, 0xFFE8F0F4, 1.3f, 8.0f, false, 0.5f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF4A7A3A, 0xFF8AB858, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A3A4A, 0xFF2A3A4A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFF4F4F0, 0xFFF4F4F0, 3, 0.7f, 5, 45.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 560.0f, 0.0f, 80.0f, 340.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 3, 6.0f, false, false),
            ),
)

private fun cachorro_javali_casa(): CenarioDef = def(
    "cachorro_javali", Ambiente.CASA, "casa", 0xFF05071AL, 0xFF4A3E3AL, 0xFFFFA860L, 0xFF100A08L,
    listOf(0xFF5A5A60L, 0xFF8A8A90L, 0xFF5A4A32L, 0xFF5A3C28L, 0xFF7A7A84L, 0xFFC8A050L, 0xFFFFD890L, 0xFFFF9A40L),
    listOf(
                lz(560.0f, 200.0f, 150.0f, 0xFF5A78C8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 220.0f, 60.0f, 0xFFFFA850, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(300.0f, 130.0f, 100.0f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 200.0f, 100.0f, 0xFFFFB060, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 324.0f, 34.0f, 0xFFFF9A3A, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(620.0f, 368.0f, 56.0f, 0xFFFF9A40, 0.8f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(560.0f, 200.0f, 0xFF5A78C8, 0.3f, 825.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(240.0f, 220.0f, 0xFFFFA850, 0.2f, 330.0f, 30.0f, 0.8f, false, P.FUNDO),
                fl(300.0f, 130.0f, 0xFFFFB060, 0.4f, 550.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 200.0f, 0xFFFFB060, 0.4f, 550.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 324.0f, 0xFFFF9A3A, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
                fl(620.0f, 368.0f, 0xFFFF9A40, 0.9f, 392.0f, 15.0f, 0.9f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 10, 590.0f, 300.0f, 650.0f, 350.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 16, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFB070, 0xFFFFB070, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFF0FF, 0xFFDFF0FF, 24, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 620.0f, 320.0f, 70.0f, 10.0f, 0xFF9A8A7A, 0xFF9A8A7A, 5, 0.2f, 5, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 300.0f, 250.0f, 400.0f, 120.0f, 0xFFFFB060, 0xFFFFB060, 8, 0.7f, 51, 8.0f, false, true),
            ),
)

private fun cachorro_javali_comer(): CenarioDef = def(
    "cachorro_javali", Ambiente.COMER, "comer", 0xFF05071AL, 0xFF5A4630L, 0xFFFFA860L, 0xFF080C14L,
    listOf(0xFF5A5A60L, 0xFF8A8A90L, 0xFF5A4A32L, 0xFF5A3C28L, 0xFF7A7A84L, 0xFFC8A050L, 0xFFFFD890L, 0xFFFF9A40L),
    listOf(
                lz(400.0f, 300.0f, 220.0f, 0xFFFFA050, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 300.0f, 90.0f, 0xFFFFA050, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(620.0f, 300.0f, 100.0f, 0xFFFFA050, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(500.0f, 370.0f, 70.0f, 0xFFFF8A30, 0.9f, TipoLuz.BRASA, P.MEIO),
                lz(790.0f, 372.0f, 39.2f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(790.0f, 341.6f, 53.2f, 0xFFC8803A, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 300.0f, 0xFFFFA050, 0.3f, 1210.0f, 70.0f, 0.5f, false, P.FUNDO),
                fl(190.0f, 300.0f, 0xFFFFA050, 0.2f, 495.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(620.0f, 300.0f, 0xFFFFA050, 0.2f, 550.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(500.0f, 370.0f, 0xFFFF8A30, 0.9f, 490.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(790.0f, 341.6f, 0xFFC8803A, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 18, 470.0f, 290.0f, 540.0f, 350.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.2f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFE8A0, 0xFFC8FF90, 1.3f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFC080, 0xFFFFC080, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFF0FF, 0xFFDFF0FF, 30, 0.9f, 6, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 800.0f, 330.0f, 70.0f, 10.0f, 0xFFC8C8C0, 0xFFC8C8C0, 5, 0.2f, 6, 4.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 150.0f, 30.0f, 200.0f, 70.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.7f, 3, 18.0f, false, false),
            ),
)

private fun cachorro_policial_trabalho(): CenarioDef = def(
    "cachorro_policial", Ambiente.TRABALHO, "trabalho", 0xFF3A78C8L, 0xFFE8B878L, 0xFFEAF4FFL, 0xFF10182AL,
    listOf(0xFF34425EL, 0xFF7A8AA8L, 0xFF5A6A8AL, 0xFF6A5A48L, 0xFFAAB0BCL, 0xFFF0C040L, 0xFFFFE8B0L, 0xFFFFCF70L),
    listOf(
                lz(280.0f, 40.0f, 50.0f, 0xFFFF3A3A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(370.0f, 30.0f, 120.0f, 0xFFEAF4FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(390.0f, 100.0f, 150.0f, 0xFFBFD8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 18.0f, 110.0f, 0xFFEAF4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 18.0f, 110.0f, 0xFFEAF4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(280.0f, 44.0f, 100.0f, 0xFFFF3A3A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 310.0f, 62.4f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 303.0f, 57.2f, 0xFF7AFFC0, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(280.0f, 40.0f, 0xFFFF3A3A, 0.4f, 275.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(390.0f, 100.0f, 0xFFBFD8FF, 0.3f, 825.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(110.0f, 18.0f, 0xFFEAF4FF, 0.3f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(610.0f, 18.0f, 0xFFEAF4FF, 0.3f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(280.0f, 44.0f, 0xFFFF3A3A, 0.3f, 550.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(190.0f, 310.0f, 0xFF58D8FF, 0.3f, 343.2f, 30.0f, 0.1f, false, P.MEIO),
                fl(760.0f, 303.0f, 0xFF7AFFC0, 0.3f, 314.6f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFEAF4FF, 0xFFEAF4FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 350.0f, 50.0f, 90.0f, 290.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFF4E0, 0xFFFFF4E0, 2, 0.7f, 5, 40.0f, false, false),
            ),
)

private fun cachorro_policial_lazer(): CenarioDef = def(
    "cachorro_policial", Ambiente.LAZER, "lazer", 0xFF3A78C8L, 0xFFE8B878L, 0xFFFFE0A0L, 0xFF2A2010L,
    listOf(0xFF34425EL, 0xFF7A8AA8L, 0xFF5A6A8AL, 0xFF6A5A48L, 0xFFAAB0BCL, 0xFFF0C040L, 0xFFFFE8B0L, 0xFFFFCF70L),
    listOf(
                lz(652.0f, 202.0f, 100.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 40.0f, 200.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(142.0f, 314.0f, 40.0f, 0xFFFF3A3A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(158.0f, 314.0f, 40.0f, 0xFF3A6AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(652.0f, 202.0f, 0xFFFFE8A0, 0.3f, 550.0f, 60.0f, 0.4f, false, P.FUNDO),
                fl(600.0f, 40.0f, 0xFFFFD890, 0.3f, 1100.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(150.0f, 314.0f, 0xFFFF5A5A, 0.4f, 240.0f, 40.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 10, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A3A4A, 0xFF2A3A4A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFF4E0, 0xFFFFF4E0, 3, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 0.0f, 80.0f, 340.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.2f, 2, 6.0f, false, false),
            ),
)

private fun cachorro_policial_casa(): CenarioDef = def(
    "cachorro_policial", Ambiente.CASA, "casa", 0xFF0A0E22L, 0xFF6A5A48L, 0xFFFFC890L, 0xFF10101AL,
    listOf(0xFF34425EL, 0xFF7A8AA8L, 0xFF5A6A8AL, 0xFF6A5A48L, 0xFFAAB0BCL, 0xFFF0C040L, 0xFFFFE8B0L, 0xFFFFCF70L),
    listOf(
                lz(290.0f, 60.0f, 32.0f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(430.0f, 100.0f, 150.0f, 0xFF7AA0D8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 14.0f, 100.0f, 0xFFFFE8B0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(590.0f, 14.0f, 100.0f, 0xFFFFE8B0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(860.0f, 312.0f, 44.0f, 0xFFFFCF70, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(290.0f, 60.0f, 0xFFFFCF70, 0.2f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(430.0f, 100.0f, 0xFF7AA0D8, 0.3f, 825.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(130.0f, 14.0f, 0xFFFFE8B0, 0.2f, 550.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(590.0f, 14.0f, 0xFFFFE8B0, 0.2f, 550.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(860.0f, 312.0f, 0xFFFFCF70, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0B0, 0xFFFFE0B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 160.0f, 0xFFDFF0FF, 0xFFDFF0FF, 16, 0.8f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 350.0f, 50.0f, 70.0f, 290.0f, 0xFFBFD8FF, 0xFFBFD8FF, 1, 0.2f, 4, 6.0f, false, false),
            ),
)

private fun cachorro_policial_comer(): CenarioDef = def(
    "cachorro_policial", Ambiente.COMER, "comer", 0xFFC8789AL, 0xFF2A2A34L, 0xFFFFB0D0L, 0xFF201020L,
    listOf(0xFF34425EL, 0xFF7A8AA8L, 0xFF5A6A8AL, 0xFF6A5A48L, 0xFFAAB0BCL, 0xFFF0C040L, 0xFFFFE8B0L, 0xFFFFCF70L),
    listOf(
                lz(330.0f, 70.0f, 195.0f, 0xFFFF4A9A, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 120.0f, 130.0f, 0xFF58D8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(100.0f, 125.0f, 140.0f, 0xFFFFB0D0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(540.0f, 100.0f, 120.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(60.0f, 92.0f, 110.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 92.0f, 110.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 92.0f, 110.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 60.0f, 117.0f, 0xFF58F0FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 74.0f, 100.0f, 0xFF58F0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(750.0f, 302.0f, 90.0f, 0xFFFF9AC8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(80.0f, 318.2f, 108.0f, 0xFFFFD05A, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 70.0f, 0xFFFF4A9A, 0.6f, 1072.5f, 50.0f, 0.5f, false, P.FUNDO),
                fl(600.0f, 120.0f, 0xFF58D8FF, 0.4f, 715.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(100.0f, 125.0f, 0xFFFFB0D0, 0.3f, 770.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(540.0f, 100.0f, 0xFF58D8FF, 0.2f, 660.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(60.0f, 92.0f, 0xFFFFE8B0, 0.3f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(330.0f, 92.0f, 0xFFFFE8B0, 0.3f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(600.0f, 92.0f, 0xFFFFE8B0, 0.3f, 605.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(190.0f, 60.0f, 0xFF58F0FF, 0.5f, 643.5f, 50.0f, 0.5f, false, P.FUNDO),
                fl(190.0f, 74.0f, 0xFF58F0FF, 0.3f, 550.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(750.0f, 302.0f, 0xFFFF9AC8, 0.3f, 495.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(80.0f, 318.2f, 0xFFFFD05A, 0.4f, 594.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFB0D0, 0xFFFFB0D0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 860.0f, 300.0f, 900.0f, 330.0f, 0xFFF4ECD8, 0xFFF4ECD8, 1.4f, 5.0f, false, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 160.0f, 0xFFDFF0FF, 0xFFDFF0FF, 14, 0.8f, 5, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 880.0f, 300.0f, 40.0f, 8.0f, 0xFFF4ECD8, 0xFFF4ECD8, 4, 0.1f, 6, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 140.0f, 250.0f, 700.0f, 110.0f, 0xFFFF9AC8, 0xFFFF9AC8, 8, 0.7f, 31, 9.0f, false, true),
            ),
)

private fun coruja_classico_trabalho(): CenarioDef = def(
    "coruja_classico", Ambiente.TRABALHO, "trabalho", 0xFF1A1208L, 0xFF4A3420L, 0xFFFFD890L, 0xFF1A1008L,
    listOf(0xFF6A5A48L, 0xFFA89878L, 0xFF7A5A3AL, 0xFF6A4A30L, 0xFFC8A850L, 0xFFE8C060L, 0xFFFFD890L, 0xFFFFB060L),
    listOf(
                lz(330.0f, 96.0f, 48.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 96.0f, 48.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 240.0f, 150.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 160.0f, 150.0f, 0xFFFFB868, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(625.0f, 160.0f, 150.0f, 0xFFFFB868, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 332.0f, 60.0f, 0xFFFFD890, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(840.0f, 328.0f, 44.0f, 0xFFFFE8B0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(795.0f, 308.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(804.0f, 308.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(330.0f, 96.0f, 0xFFFFD890, 0.5f, 264.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(440.0f, 96.0f, 0xFFFFD890, 0.5f, 264.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(384.0f, 240.0f, 0xFFFFD890, 0.4f, 825.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(120.0f, 160.0f, 0xFFFFB868, 0.2f, 825.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(625.0f, 160.0f, 0xFFFFB868, 0.2f, 825.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(700.0f, 332.0f, 0xFFFFD890, 0.2f, 330.0f, 20.0f, 0.4f, false, P.MEIO),
                fl(840.0f, 328.0f, 0xFFFFE8B0, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(800.0f, 314.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 330.0f, 44.0f, 8.0f, 0xFFFFE8B0, 0xFFFFE8B0, 4, 0.1f, 3, 5.0f, false, false),
            ),
)

private fun coruja_classico_lazer(): CenarioDef = def(
    "coruja_classico", Ambiente.LAZER, "lazer", 0xFF1A1208L, 0xFF4A3420L, 0xFFFFC080L, 0xFF2A1A30L,
    listOf(0xFF6A5A48L, 0xFFA89878L, 0xFF7A5A3AL, 0xFF6A4A30L, 0xFFC8A850L, 0xFFE8C060L, 0xFFFFD890L, 0xFFFFB060L),
    listOf(
                lz(330.0f, 210.0f, 220.0f, 0xFFFFB868, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 270.0f, 130.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(100.0f, 130.0f, 80.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 336.0f, 30.0f, 0xFFFFE8B0, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 210.0f, 0xFFFFB868, 0.4f, 1210.0f, 70.0f, 0.1f, true, P.FUNDO),
                fl(400.0f, 270.0f, 0xFFFFD890, 0.3f, 715.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(100.0f, 130.0f, 0xFFFFD890, 0.2f, 440.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(160.0f, 336.0f, 0xFFFFE8B0, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 18, 0.0f, 0.0f, 1024.0f, 300.0f, 0xFF8AB84A, 0xFFE8C060, 1.6f, 14.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFE8A0, 0xFFFFB060, 1.3f, 12.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFF8C8A0, 0xFFF8C8A0, 3, 0.5f, 5, 50.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF3A2A40, 0xFF3A2A40, 4, 0.9f, 6, 6.0f, false, false),
            ),
)

private fun coruja_classico_casa(): CenarioDef = def(
    "coruja_classico", Ambiente.CASA, "casa", 0xFF1A1208L, 0xFF4A3420L, 0xFFFFD8A0L, 0xFF1A1008L,
    listOf(0xFF6A5A48L, 0xFFA89878L, 0xFF7A5A3AL, 0xFF6A4A30L, 0xFFC8A850L, 0xFFE8C060L, 0xFFFFD890L, 0xFFFFB060L),
    listOf(
                lz(560.0f, 150.0f, 180.0f, 0xFFFFB070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 240.0f, 90.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 336.8f, 78.4f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(560.0f, 150.0f, 0xFFFFB070, 0.4f, 990.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(330.0f, 240.0f, 0xFFFFD890, 0.2f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(420.0f, 336.8f, 0xFFFFD890, 0.5f, 431.2f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 560.0f, 330.0f, 44.0f, 8.0f, 0xFFFFE8B0, 0xFFFFE8B0, 4, 0.1f, 4, 5.0f, false, false),
            ),
)

private fun coruja_classico_comer(): CenarioDef = def(
    "coruja_classico", Ambiente.COMER, "comer", 0xFF1A1208L, 0xFF4A3420L, 0xFFFFC080L, 0xFF2A1A30L,
    listOf(0xFF6A5A48L, 0xFFA89878L, 0xFF7A5A3AL, 0xFF6A4A30L, 0xFFC8A850L, 0xFFE8C060L, 0xFFFFD890L, 0xFFFFB060L),
    listOf(
                lz(140.0f, 200.0f, 35.2f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 170.0f, 35.2f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 180.0f, 110.0f, 0xFFFFB060, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 150.0f, 110.0f, 0xFFFFB060, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 150.0f, 200.0f, 0xFFFFC080, 0.3f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(140.0f, 200.0f, 0xFFFFB060, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(600.0f, 170.0f, 0xFFFFB060, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(160.0f, 180.0f, 0xFFFFB060, 0.3f, 605.0f, 60.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 150.0f, 0xFFFFB060, 0.3f, 605.0f, 60.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 150.0f, 0xFFFFC080, 0.3f, 1100.0f, 70.0f, 0.4f, true, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 300.0f, 0xFF8AB84A, 0xFFE8C060, 1.6f, 14.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 460.0f, 300.0f, 580.0f, 340.0f, 0xFFFFF0D8, 0xFFFFF0D8, 1.8f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 100.0f, 0xFF3A2A40, 0xFF3A2A40, 3, 0.9f, 9, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFF8C8A0, 0xFFF8C8A0, 3, 0.5f, 8, 50.0f, false, false),
            ),
)

private fun coruja_contadora_trabalho(): CenarioDef = def(
    "coruja_contadora", Ambiente.TRABALHO, "trabalho", 0xFF0C1620L, 0xFF2A3A4AL, 0xFFCFE8FFL, 0xFF0C1620L,
    listOf(0xFF5A6A7AL, 0xFF9AAABBL, 0xFF6A7A88L, 0xFF6A5038L, 0xFFAAB4C0L, 0xFFD8B858L, 0xFFCFE8FFL, 0xFFFFE8A0L),
    listOf(
                lz(140.0f, 160.0f, 170.0f, 0xFFCFE8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(165.0f, 12.0f, 130.0f, 0xFFFFFFFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(565.0f, 12.0f, 130.0f, 0xFFFFFFFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(665.0f, 255.0f, 110.0f, 0xFF7AFFC0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 352.0f, 60.0f, 0xFF9AE8B0, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(740.0f, 312.0f, 52.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(140.0f, 160.0f, 0xFFCFE8FF, 0.4f, 935.0f, 50.0f, 0.1f, true, P.FUNDO),
                fl(165.0f, 12.0f, 0xFFFFFFFF, 0.3f, 715.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(565.0f, 12.0f, 0xFFFFFFFF, 0.3f, 715.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(665.0f, 255.0f, 0xFF7AFFC0, 0.2f, 605.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(240.0f, 352.0f, 0xFF9AE8B0, 0.2f, 330.0f, 20.0f, 0.4f, false, P.MEIO),
                fl(740.0f, 312.0f, 0xFF58D8FF, 0.3f, 286.0f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 16, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFCFE8FF, 0xFFCFE8FF, 1.2f, 7.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 2, 0.6f, 4, 60.0f, false, false),
            ),
)

private fun coruja_contadora_lazer(): CenarioDef = def(
    "coruja_contadora", Ambiente.LAZER, "lazer", 0xFF0C1620L, 0xFF2A3A4AL, 0xFFFFB878L, 0xFF2A2040L,
    listOf(0xFF5A6A7AL, 0xFF9AAABBL, 0xFF6A7A88L, 0xFF6A5038L, 0xFFAAB4C0L, 0xFFD8B858L, 0xFFCFE8FFL, 0xFFFFE8A0L),
    listOf(
                lz(330.0f, 250.0f, 220.0f, 0xFFFFB868, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 290.0f, 120.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(100.0f, 290.0f, 100.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(578.0f, 234.0f, 80.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 250.0f, 0xFFFFB868, 0.4f, 1210.0f, 70.0f, 0.1f, true, P.FUNDO),
                fl(380.0f, 290.0f, 0xFFFFE8A0, 0.3f, 660.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(100.0f, 290.0f, 0xFFFFE8A0, 0.2f, 550.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(578.0f, 234.0f, 0xFFFFD890, 0.6f, 440.0f, 50.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 6, 150.0f, 300.0f, 360.0f, 340.0f, 0xFFFFF0D8, 0xFFFFF0D8, 1.6f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFE8A0, 0xFFFFB060, 1.3f, 12.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 100.0f, 0xFF2A2A3A, 0xFF2A2A3A, 4, 1.0f, 5, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFF8C8A0, 0xFFF8C8A0, 2, 0.5f, 5, 50.0f, false, false),
            ),
)

private fun coruja_contadora_casa(): CenarioDef = def(
    "coruja_contadora", Ambiente.CASA, "casa", 0xFF0C1620L, 0xFF2A3A4AL, 0xFFFFF0D0L, 0xFF1A2030L,
    listOf(0xFF5A6A7AL, 0xFF9AAABBL, 0xFF6A7A88L, 0xFF6A5038L, 0xFFAAB4C0L, 0xFFD8B858L, 0xFFCFE8FFL, 0xFFFFE8A0L),
    listOf(
                lz(590.0f, 170.0f, 200.0f, 0xFFFFF0D0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 260.0f, 90.0f, 0xFFFFE8B0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 334.0f, 84.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(590.0f, 316.0f, 44.2f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(590.0f, 170.0f, 0xFFFFF0D0, 0.5f, 1100.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(200.0f, 260.0f, 0xFFFFE8B0, 0.2f, 495.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(130.0f, 334.0f, 0xFFFFD890, 0.5f, 462.0f, 40.0f, 0.1f, false, P.MEIO),
                fl(590.0f, 316.0f, 0xFF58D8FF, 0.3f, 243.1f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 14, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0D0, 0xFFFFF0D0, 1.2f, 7.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 440.0f, 40.0f, 200.0f, 300.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 2, 0.6f, 6, 60.0f, false, false),
            ),
)

private fun coruja_contadora_comer(): CenarioDef = def(
    "coruja_contadora", Ambiente.COMER, "comer", 0xFF0C1620L, 0xFF2A3A4AL, 0xFFE8F4FFL, 0xFF102018L,
    listOf(0xFF5A6A7AL, 0xFF9AAABBL, 0xFF6A7A88L, 0xFF6A5038L, 0xFFAAB4C0L, 0xFFD8B858L, 0xFFCFE8FFL, 0xFFFFE8A0L),
    listOf(
                lz(240.0f, 160.0f, 120.0f, 0xFFE8F4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 140.0f, 120.0f, 0xFFE8F4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(86.0f, 316.0f, 84.0f, 0xFFBFE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(240.0f, 160.0f, 0xFFE8F4FF, 0.3f, 660.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(560.0f, 140.0f, 0xFFE8F4FF, 0.3f, 660.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(86.0f, 316.0f, 0xFFBFE8FF, 0.3f, 462.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 6, 290.0f, 300.0f, 400.0f, 340.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 360.0f, 330.0f, 40.0f, 8.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.1f, 7, 5.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 2, 0.6f, 8, 60.0f, false, false),
            ),
)

private fun coruja_cosmica_trabalho(): CenarioDef = def(
    "coruja_cosmica", Ambiente.TRABALHO, "trabalho", 0xFF04021AL, 0xFF2A1A5AL, 0xFFCFA8FFL, 0xFF0C0620L,
    listOf(0xFF3A2A58L, 0xFF7A5AA8L, 0xFF4A3A6AL, 0xFF4A3050L, 0xFFA8A0D0L, 0xFFFFD878L, 0xFFCFA8FFL, 0xFF7FE8FFL),
    listOf(
                lz(30.0f, 120.0f, 32.0f, 0xFFFFD878, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 120.0f, 32.0f, 0xFFFFD878, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 130.0f, 32.0f, 0xFFFFD878, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(730.0f, 100.0f, 32.0f, 0xFFFFD878, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 150.0f, 170.0f, 0xFF8A78FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(95.0f, 180.0f, 120.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(675.0f, 180.0f, 120.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 352.0f, 60.0f, 0xFF7FE8FF, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(220.0f, 288.0f, 91.8f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 328.0f, 44.0f, 0xFFCFE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(940.0f, 324.0f, 52.0f, 0xFF7FE8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(90.0f, 302.0f, 64.0f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(442.0f, 354.0f, 24.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(462.0f, 360.0f, 24.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(30.0f, 120.0f, 0xFFFFD878, 0.3f, 176.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(150.0f, 120.0f, 0xFFFFD878, 0.3f, 176.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(640.0f, 130.0f, 0xFFFFD878, 0.3f, 176.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(730.0f, 100.0f, 0xFFFFD878, 0.3f, 176.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(384.0f, 150.0f, 0xFF8A78FF, 0.4f, 935.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(95.0f, 180.0f, 0xFFFFD878, 0.3f, 660.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(675.0f, 180.0f, 0xFF7FE8FF, 0.3f, 660.0f, 50.0f, 0.4f, false, P.FUNDO),
                fl(420.0f, 352.0f, 0xFF7FE8FF, 0.2f, 330.0f, 20.0f, 0.4f, false, P.MEIO),
                fl(220.0f, 288.0f, 0xFFFFD070, 0.6f, 504.9f, 30.0f, 0.3f, false, P.MEIO),
                fl(640.0f, 328.0f, 0xFFCFE8FF, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(940.0f, 324.0f, 0xFF7FE8FF, 0.6f, 286.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(90.0f, 302.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.RUNA, 14, 380.0f, 340.0f, 640.0f, 400.0f, 0xFF7FE8FF, 0xFFFFD878, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFCFA8FF, 0xFFCFA8FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 28, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 420.0f, 280.0f, 180.0f, 100.0f, 0xFF7FE8FF, 0xFF7FE8FF, 10, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 40.0f, 30.0f, 220.0f, 80.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.9f, 2, 13.0f, false, false),
            ),
)

private fun coruja_cosmica_lazer(): CenarioDef = def(
    "coruja_cosmica", Ambiente.LAZER, "lazer", 0xFF04021AL, 0xFF2A1A5AL, 0xFFCFA8FFL, 0xFF0C0620L,
    listOf(0xFF3A2A58L, 0xFF7A5AA8L, 0xFF4A3A6AL, 0xFF4A3050L, 0xFFA8A0D0L, 0xFFFFD878L, 0xFFCFA8FFL, 0xFF7FE8FFL),
    listOf(
                lz(250.0f, 150.0f, 48.0f, 0xFFFF7AD0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 98.0f, 40.0f, 0xFFFFD878, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 140.0f, 48.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(60.0f, 130.0f, 36.0f, 0xFFFFD878, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(690.0f, 130.0f, 40.0f, 0xFFFF7AD0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 250.0f, 32.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 270.0f, 36.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 240.0f, 28.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 150.0f, 160.0f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(90.0f, 120.0f, 150.0f, 0xFFFFE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 110.0f, 150.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(340.0f, 370.4f, 22.4f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(780.0f, 376.0f, 28.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(252.0f, 348.0f, 24.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(292.0f, 350.0f, 24.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(332.0f, 352.0f, 24.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(702.0f, 360.0f, 24.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(742.0f, 348.0f, 24.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(430.0f, 362.4f, 36.4f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(462.0f, 367.2f, 25.2f, 0xFFFF7AD0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 282.0f, 54.4f, 0xFFFF7AD0, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(250.0f, 150.0f, 0xFFFF7AD0, 0.3f, 264.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 98.0f, 0xFFFFD878, 0.3f, 220.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(600.0f, 140.0f, 0xFF7FE8FF, 0.3f, 264.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(60.0f, 130.0f, 0xFFFFD878, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(690.0f, 130.0f, 0xFFFF7AD0, 0.3f, 220.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(130.0f, 250.0f, 0xFF7FE8FF, 0.3f, 176.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 270.0f, 0xFFFF7AD0, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 240.0f, 0xFFFFD878, 0.3f, 154.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 150.0f, 0xFFA08AFF, 0.3f, 880.0f, 70.0f, 0.2f, false, P.FUNDO),
                fl(90.0f, 120.0f, 0xFFFFE8FF, 0.3f, 825.0f, 70.0f, 0.1f, false, P.FUNDO),
                fl(700.0f, 110.0f, 0xFF7FE8FF, 0.3f, 825.0f, 70.0f, 0.1f, false, P.FUNDO),
                fl(780.0f, 376.0f, 0xFFFFD878, 0.2f, 154.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(800.0f, 282.0f, 0xFFFF7AD0, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 16, 24.0f, 150.0f, 1000.0f, 390.0f, 0xFFFFD878, 0xFFFF7AD0, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 40, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFCFA8FF, 0xFFCFA8FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 34, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 200.0f, 20.0f, 240.0f, 90.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.9f, 3, 11.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFFCFA8FF, 0xFFCFA8FF, 14, 0.5f, 6, 8.0f, false, true),
            ),
)

private fun coruja_cosmica_casa(): CenarioDef = def(
    "coruja_cosmica", Ambiente.CASA, "casa", 0xFF04021AL, 0xFF2A1A5AL, 0xFFFFD8A0L, 0xFF14082AL,
    listOf(0xFF3A2A58L, 0xFF7A5AA8L, 0xFF4A3A6AL, 0xFF4A3050L, 0xFFA8A0D0L, 0xFFFFD878L, 0xFFCFA8FFL, 0xFF7FE8FFL),
    listOf(
                lz(250.0f, 96.0f, 72.0f, 0xFFFFE8A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 160.0f, 180.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(250.0f, 100.0f, 100.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(900.0f, 364.0f, 40.0f, 0xFFFF7AD0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(462.0f, 356.0f, 24.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(250.0f, 96.0f, 0xFFFFE8A0, 0.5f, 396.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(384.0f, 160.0f, 0xFFFFE8B0, 0.4f, 990.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(250.0f, 100.0f, 0xFFFFE8A0, 0.3f, 550.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(900.0f, 364.0f, 0xFFFF7AD0, 0.3f, 220.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 24, 0.9f, 7, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 200.0f, 60.0f, 380.0f, 240.0f, 0xFFFFD878, 0xFFFFD878, 10, 0.9f, 8, 6.0f, false, false),
            ),
)

private fun coruja_cosmica_comer(): CenarioDef = def(
    "coruja_cosmica", Ambiente.COMER, "comer", 0xFF04021AL, 0xFF2A1A5AL, 0xFFCFA8FFL, 0xFF0C0620L,
    listOf(0xFF3A2A58L, 0xFF7A5AA8L, 0xFF4A3A6AL, 0xFF4A3050L, 0xFFA8A0D0L, 0xFFFFD878L, 0xFFCFA8FFL, 0xFF7FE8FFL),
    listOf(
                lz(90.0f, 110.0f, 48.0f, 0xFFFF7AD0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 90.0f, 40.0f, 0xFFFFD878, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 120.0f, 48.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 100.0f, 44.0f, 0xFFFF7AD0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(530.0f, 84.0f, 40.0f, 0xFFFFD878, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 110.0f, 52.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 90.0f, 40.0f, 0xFFFF7AD0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(60.0f, 250.0f, 32.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 280.0f, 36.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 260.0f, 32.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 150.0f, 200.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 100.0f, 150.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 110.0f, 150.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 334.0f, 32.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 334.0f, 32.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(580.0f, 334.0f, 32.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(630.0f, 334.0f, 32.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 120.0f, 88.0f, 0xFFFFE8A0, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(822.0f, 354.0f, 24.0f, 0xFFFF7AD0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(852.0f, 360.0f, 24.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(882.0f, 356.0f, 24.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(930.0f, 362.4f, 36.4f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(90.0f, 110.0f, 0xFFFF7AD0, 0.3f, 264.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(190.0f, 90.0f, 0xFFFFD878, 0.3f, 220.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(300.0f, 120.0f, 0xFF7FE8FF, 0.3f, 264.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(420.0f, 100.0f, 0xFFFF7AD0, 0.3f, 242.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(530.0f, 84.0f, 0xFFFFD878, 0.3f, 220.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(640.0f, 110.0f, 0xFF7FE8FF, 0.3f, 286.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(720.0f, 90.0f, 0xFFFF7AD0, 0.3f, 220.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(60.0f, 250.0f, 0xFFFFD878, 0.3f, 176.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(400.0f, 280.0f, 0xFF7FE8FF, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(720.0f, 260.0f, 0xFFFF7AD0, 0.3f, 176.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 150.0f, 0xFFFFE8A0, 0.3f, 1100.0f, 70.0f, 0.1f, false, P.FUNDO),
                fl(150.0f, 100.0f, 0xFFFF7AD0, 0.3f, 825.0f, 70.0f, 0.4f, false, P.FUNDO),
                fl(640.0f, 110.0f, 0xFF7FE8FF, 0.3f, 825.0f, 70.0f, 0.4f, false, P.FUNDO),
                fl(420.0f, 334.0f, 0xFFFF7AD0, 0.3f, 176.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(470.0f, 334.0f, 0xFFFFD878, 0.3f, 176.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(580.0f, 334.0f, 0xFF7FE8FF, 0.3f, 176.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(630.0f, 334.0f, 0xFFFF7AD0, 0.3f, 176.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(520.0f, 120.0f, 0xFFFFE8A0, 0.5f, 484.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 14, 24.0f, 150.0f, 1000.0f, 390.0f, 0xFFFF7AD0, 0xFF7FE8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFD878, 0xFFFFD878, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 30, 0.9f, 9, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 100.0f, 40.0f, 220.0f, 70.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.8f, 8, 15.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 320.0f, 40.0f, 8.0f, 0xFFE8D8FF, 0xFFE8D8FF, 4, 0.1f, 7, 5.0f, false, false),
            ),
)

private fun coruja_feiticeira_trabalho(): CenarioDef = def(
    "coruja_feiticeira", Ambiente.TRABALHO, "trabalho", 0xFF0A0614L, 0xFF2A1A44L, 0xFFC8A0FFL, 0xFF0A0614L,
    listOf(0xFF3A2E4AL, 0xFF7A68A0L, 0xFF4A3A5AL, 0xFF3A2A22L, 0xFFA08AC8L, 0xFFE8C060L, 0xFFC8A0FFL, 0xFF80FFB0L),
    listOf(
                lz(366.0f, 27.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(378.0f, 27.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(390.0f, 27.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(402.0f, 27.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(565.0f, 160.0f, 140.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(195.0f, 140.0f, 120.0f, 0xFF80FFB0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 60.0f, 120.0f, 0xFFA08AC8, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(115.3f, 371.2f, 19.1f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(132.3f, 371.9f, 17.7f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(142.8f, 370.7f, 21.3f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(220.0f, 370.0f, 39.2f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(220.0f, 339.6f, 53.2f, 0xFF80FFB0, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(730.0f, 326.0f, 40.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 326.0f, 48.4f, 0xFFC8A0FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(940.0f, 326.0f, 48.0f, 0xFFC8A0FF, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(565.0f, 160.0f, 0xFFC8A0FF, 0.4f, 770.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(195.0f, 140.0f, 0xFF80FFB0, 0.3f, 660.0f, 40.0f, 0.5f, false, P.FUNDO),
                fl(384.0f, 60.0f, 0xFFA08AC8, 0.3f, 660.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(220.0f, 339.6f, 0xFF80FFB0, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
                fl(730.0f, 326.0f, 0xFFC8A0FF, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(800.0f, 326.0f, 0xFFC8A0FF, 0.6f, 266.2f, 30.0f, 0.3f, false, P.MEIO),
                fl(940.0f, 326.0f, 0xFFC8A0FF, 0.6f, 264.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.RUNA, 12, 380.0f, 340.0f, 640.0f, 400.0f, 0xFFC8A0FF, 0xFF80FFB0, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFC8A0FF, 0xFFC8A0FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFE8E0FF, 0xFFE8E0FF, 26, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 220.0f, 340.0f, 60.0f, 10.0f, 0xFF80FFB0, 0xFF80FFB0, 4, 0.2f, 4, 4.0f, false, false),
            ),
)

private fun coruja_feiticeira_lazer(): CenarioDef = def(
    "coruja_feiticeira", Ambiente.LAZER, "lazer", 0xFF0A0614L, 0xFF2A1A44L, 0xFFC8A0FFL, 0xFF0A0614L,
    listOf(0xFF3A2E4AL, 0xFF7A68A0L, 0xFF4A3A5AL, 0xFF3A2A22L, 0xFFA08AC8L, 0xFFE8C060L, 0xFFC8A0FFL, 0xFF80FFB0L),
    listOf(
                lz(330.0f, 120.0f, 220.0f, 0xFFE8E0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(90.0f, 270.0f, 90.0f, 0xFFFFD870, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 250.0f, 90.0f, 0xFFFFD870, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(32.0f, 198.5f, 56.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(224.0f, 217.1f, 56.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(416.0f, 221.8f, 56.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(608.0f, 212.5f, 56.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 330.0f, 80.0f, 0xFFA0FFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(60.0f, 250.0f, 110.0f, 0xFFFFCF70, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 250.0f, 110.0f, 0xFFFFCF70, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 248.0f, 40.0f, 0xFFFFD890, 0.2f, TipoLuz.CHAMA, P.MEIO),
                lz(760.0f, 298.0f, 40.0f, 0xFFFFD890, 0.2f, TipoLuz.CHAMA, P.MEIO),
                lz(80.0f, 369.2f, 77.0f, 0xFFFFD060, 0.2f, TipoLuz.BRASA, P.MEIO),
                lz(110.0f, 371.6f, 56.0f, 0xFFFFD060, 0.2f, TipoLuz.BRASA, P.MEIO),
                lz(760.0f, 372.0f, 36.4f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(760.0f, 344.2f, 49.4f, 0xFF7AD040, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(300.0f, 363.0f, 34.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(403.5f, 370.9f, 20.6f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(421.8f, 372.1f, 20.6f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(439.9f, 368.3f, 27.6f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(929.9f, 370.2f, 18.1f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(938.0f, 373.4f, 13.8f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(954.6f, 372.3f, 11.9f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(140.0f, 333.4f, 30.0f, 0xFFC8A0FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 333.4f, 30.0f, 0xFFC8A0FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 347.4f, 41.8f, 0xFF80FFB0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(332.0f, 358.0f, 24.0f, 0xFF80FFB0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(362.0f, 358.0f, 24.0f, 0xFFC8A0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(702.0f, 358.0f, 24.0f, 0xFF80FFB0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(732.0f, 358.0f, 24.0f, 0xFFC8A0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 120.0f, 0xFFE8E0FF, 0.4f, 1210.0f, 70.0f, 0.1f, false, P.FUNDO),
                fl(90.0f, 270.0f, 0xFFFFD870, 0.3f, 495.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 250.0f, 0xFFFFD870, 0.3f, 495.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(32.0f, 198.5f, 0xFFD8A0FF, 0.3f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(416.0f, 221.8f, 0xFFD8A0FF, 0.3f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(330.0f, 330.0f, 0xFFA0FFD8, 0.3f, 440.0f, 30.0f, 0.3f, false, P.FUNDO),
                fl(60.0f, 250.0f, 0xFFFFCF70, 0.3f, 605.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(650.0f, 250.0f, 0xFFFFCF70, 0.3f, 605.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(760.0f, 344.2f, 0xFF7AD040, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
                fl(300.0f, 363.0f, 0xFFC8A0FF, 0.3f, 187.0f, 40.0f, 0.1f, false, P.MEIO),
                fl(140.0f, 333.4f, 0xFFC8A0FF, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(880.0f, 333.4f, 0xFFC8A0FF, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(800.0f, 347.4f, 0xFF80FFB0, 0.3f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.RUNA, 16, 360.0f, 340.0f, 660.0f, 400.0f, 0xFFC8A0FF, 0xFFE8C060, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 150.0f, 1000.0f, 390.0f, 0xFF80FFB0, 0xFFC8A0FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 0.0f, 200.0f, 1024.0f, 380.0f, 0xFFD0A0FF, 0xFFD0A0FF, 1.1f, 8.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFE8E0FF, 0xFFE8E0FF, 30, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 90.0f, 3.0f, 90.0f, 0xFF0A0614, 0xFF0A0614, 3, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 200.0f, 30.0f, 220.0f, 80.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.9f, 3, 13.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 6.0f, 80.0f, 0xFF05050F, 0xFF05050F, 4, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 120.0f, 180.0f, 800.0f, 190.0f, 0xFFD8A0FF, 0xFFD8A0FF, 14, 0.8f, 41, 10.0f, false, true),
            ),
)

private fun coruja_feiticeira_casa(): CenarioDef = def(
    "coruja_feiticeira", Ambiente.CASA, "casa", 0xFF0A0614L, 0xFF2A1A44L, 0xFFE8C8FFL, 0xFF14061EL,
    listOf(0xFF3A2E4AL, 0xFF7A68A0L, 0xFF4A3A5AL, 0xFF3A2A22L, 0xFFA08AC8L, 0xFFE8C060L, 0xFFC8A0FFL, 0xFF80FFB0L),
    listOf(
                lz(140.0f, 72.0f, 28.8f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 86.0f, 28.8f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 74.0f, 28.8f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 98.0f, 28.8f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(370.0f, 160.0f, 150.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(54.4f, 370.9f, 19.4f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(65.0f, 370.2f, 20.8f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(110.0f, 351.0f, 24.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(330.0f, 351.0f, 24.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(700.0f, 352.6f, 34.2f, 0xFF80FFB0, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(140.0f, 72.0f, 0xFFC8A0FF, 0.2f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(200.0f, 86.0f, 0xFFC8A0FF, 0.2f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 74.0f, 0xFFC8A0FF, 0.2f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(620.0f, 98.0f, 0xFFC8A0FF, 0.2f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(370.0f, 160.0f, 0xFFC8A0FF, 0.4f, 825.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(110.0f, 351.0f, 0xFFFFA850, 0.3f, 160.0f, 30.0f, 0.7f, false, P.MEIO),
                fl(330.0f, 351.0f, 0xFFFFA850, 0.3f, 160.0f, 30.0f, 0.7f, false, P.MEIO),
                fl(700.0f, 352.6f, 0xFF80FFB0, 0.3f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFE8C060, 0xFFE8C060, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFE8E0FF, 0xFFE8E0FF, 24, 0.9f, 7, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 105.0f, 320.0f, 8.0f, 14.0f, 0xFFFFD870, 0xFFFFD870, 1, 0.9f, 2, 6.0f, false, false),
            ),
)

private fun coruja_feiticeira_comer(): CenarioDef = def(
    "coruja_feiticeira", Ambiente.COMER, "comer", 0xFF0A0614L, 0xFF2A1A44L, 0xFF80FFB0L, 0xFF0A0412L,
    listOf(0xFF3A2E4AL, 0xFF7A68A0L, 0xFF4A3A5AL, 0xFF3A2A22L, 0xFFA08AC8L, 0xFFE8C060L, 0xFFC8A0FFL, 0xFF80FFB0L),
    listOf(
                lz(384.0f, 287.2f, 180.5f, 0xFF80FFB0, 0.5f, TipoLuz.BRASA, P.FUNDO),
                lz(384.0f, 270.0f, 180.0f, 0xFF80FFB0, 0.4f, TipoLuz.BRASA, P.FUNDO),
                lz(130.0f, 110.0f, 80.0f, 0xFFA08AC8, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(690.0f, 110.0f, 80.0f, 0xFFA08AC8, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(465.1f, 371.0f, 16.3f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(479.9f, 374.1f, 12.5f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(495.1f, 369.7f, 17.3f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(200.0f, 370.0f, 44.8f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(200.0f, 334.4f, 60.8f, 0xFF80FFB0, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 287.2f, 0xFF80FFB0, 0.8f, 608.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(384.0f, 270.0f, 0xFF80FFB0, 0.4f, 990.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(130.0f, 110.0f, 0xFFA08AC8, 0.2f, 440.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(690.0f, 110.0f, 0xFFA08AC8, 0.2f, 440.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(200.0f, 334.4f, 0xFF80FFB0, 0.5f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 8, 170.0f, 280.0f, 260.0f, 340.0f, 0xFF80FFB0, 0xFF80FFB0, 1.8f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 340.0f, 320.0f, 430.0f, 360.0f, 0xFF80FFB0, 0xFFFFD870, 1.2f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 200.0f, 340.0f, 80.0f, 12.0f, 0xFF80FFB0, 0xFF80FFB0, 4, 0.2f, 8, 4.0f, false, false),
            ),
)

private fun coruja_neve_trabalho(): CenarioDef = def(
    "coruja_neve", Ambiente.TRABALHO, "trabalho", 0xFF08121EL, 0xFF2A4A6AL, 0xFFFFD890L, 0xFF1A1008L,
    listOf(0xFF6A7A8AL, 0xFFC8D8E8L, 0xFFE8F0FAL, 0xFF6A4A32L, 0xFFA8B8C8L, 0xFFE8C060L, 0xFFFFD890L, 0xFF9AD8FFL),
    listOf(
                lz(570.0f, 170.0f, 220.0f, 0xFFBFE0FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 140.0f, 100.0f, 0xFF7AFFC0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(900.0f, 352.0f, 90.0f, 0xFFFF9A40, 0.3f, TipoLuz.BRASA, P.MEIO),
                lz(190.0f, 318.0f, 46.8f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 338.0f, 34.0f, 0xFF9AD8FF, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(570.0f, 170.0f, 0xFFBFE0FF, 0.5f, 1210.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(240.0f, 140.0f, 0xFF7AFFC0, 0.2f, 550.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(900.0f, 352.0f, 0xFFFF9A40, 0.3f, 495.0f, 30.0f, 0.6f, false, P.MEIO),
                fl(190.0f, 318.0f, 0xFF58D8FF, 0.3f, 257.4f, 30.0f, 0.1f, false, P.MEIO),
                fl(900.0f, 338.0f, 0xFF9AD8FF, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 8, 880.0f, 320.0f, 930.0f, 360.0f, 0xFFFFB060, 0xFFFF6A1C, 1.2f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.FUNDO, 400.0f, 60.0f, 340.0f, 220.0f, 0xFFFFFFFF, 0xFFFFFFFF, 26, 0.7f, 3, 8.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 2, 0.6f, 4, 60.0f, false, false),
            ),
)

private fun coruja_neve_lazer(): CenarioDef = def(
    "coruja_neve", Ambiente.LAZER, "lazer", 0xFF08121EL, 0xFF2A4A6AL, 0xFF9AD8FFL, 0xFF08121EL,
    listOf(0xFF6A7A8AL, 0xFFC8D8E8L, 0xFFE8F0FAL, 0xFF6A4A32L, 0xFFA8B8C8L, 0xFFE8C060L, 0xFFFFD890L, 0xFF9AD8FFL),
    listOf(
                lz(330.0f, 90.0f, 260.0f, 0xFF58FFB0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 298.0f, 100.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 294.0f, 100.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(800.0f, 346.0f, 120.0f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 60.0f, 200.0f, 0xFF9AD8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(251.0f, 333.0f, 120.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(701.0f, 333.0f, 120.0f, 0xFF9AD8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 90.0f, 0xFF58FFB0, 0.4f, 1430.0f, 80.0f, 0.1f, false, P.FUNDO),
                fl(120.0f, 298.0f, 0xFFFFE8A0, 0.3f, 550.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(640.0f, 294.0f, 0xFFFFE8A0, 0.3f, 550.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(800.0f, 346.0f, 0xFFFFCF70, 0.3f, 660.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(330.0f, 60.0f, 0xFF9AD8FF, 0.3f, 1100.0f, 70.0f, 0.1f, false, P.MEIO),
                fl(251.0f, 333.0f, 0xFFFFD890, 0.4f, 660.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(701.0f, 333.0f, 0xFF9AD8FF, 0.4f, 660.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VENTO, 14, 0.0f, 200.0f, 1024.0f, 380.0f, 0xFFE8F4FF, 0xFFE8F4FF, 1.4f, 8.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 18, 0.0f, 300.0f, 1024.0f, 390.0f, 0xFF9AD8FF, 0xFF9AD8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 28, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.NEVE, P.LONGE, 0.0f, 0.0f, 512.0f, 420.0f, 0xFFFFFFFF, 0xFFFFFFFF, 34, 0.8f, 6, 9.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 220.0f, 30.0f, 220.0f, 80.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.9f, 3, 14.0f, false, false),
            ),
)

private fun coruja_neve_casa(): CenarioDef = def(
    "coruja_neve", Ambiente.CASA, "casa", 0xFF08121EL, 0xFF2A4A6AL, 0xFFFFC080L, 0xFF1A2A40L,
    listOf(0xFF6A7A8AL, 0xFFC8D8E8L, 0xFFE8F0FAL, 0xFF6A4A32L, 0xFFA8B8C8L, 0xFFE8C060L, 0xFFFFD890L, 0xFF9AD8FFL),
    listOf(
                lz(560.0f, 150.0f, 160.0f, 0xFF58FFB0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 130.0f, 100.0f, 0xFFFFC080, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 96.0f, 100.0f, 0xFFFFC070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 190.0f, 90.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(740.0f, 170.0f, 90.0f, 0xFFFFB060, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(784.0f, 336.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(330.0f, 356.0f, 70.0f, 0xFFFFB060, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 348.0f, 90.0f, 0xFFFF9A40, 0.3f, TipoLuz.BRASA, P.MEIO),
                lz(470.0f, 336.0f, 34.0f, 0xFF9AD8FF, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(560.0f, 150.0f, 0xFF58FFB0, 0.3f, 880.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(200.0f, 130.0f, 0xFFFFC080, 0.2f, 550.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(190.0f, 96.0f, 0xFFFFC070, 0.4f, 550.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(420.0f, 190.0f, 0xFFFFD890, 0.4f, 495.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(740.0f, 170.0f, 0xFFFFB060, 0.4f, 495.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 356.0f, 0xFFFFB060, 0.2f, 385.0f, 30.0f, 0.4f, false, P.MEIO),
                fl(470.0f, 348.0f, 0xFFFF9A40, 0.3f, 495.0f, 30.0f, 0.6f, false, P.MEIO),
                fl(470.0f, 336.0f, 0xFF9AD8FF, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 10, 450.0f, 330.0f, 500.0f, 365.0f, 0xFFFFB060, 0xFFFF6A1C, 1.2f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.MEIO, 458.0f, 336.0f, 24.0f, 28.0f, 0xFFFFB060, 0xFFFF6A1C, 1, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.FUNDO, 490.0f, 80.0f, 140.0f, 140.0f, 0xFFDFE8FF, 0xFFDFE8FF, 10, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.FUNDO, 420.0f, 150.0f, 240.0f, 170.0f, 0xFFFFD890, 0xFFFFD890, 10, 0.7f, 11, 9.0f, false, true),
            ),
)

private fun coruja_neve_comer(): CenarioDef = def(
    "coruja_neve", Ambiente.COMER, "comer", 0xFF08121EL, 0xFF2A4A6AL, 0xFFFFB878L, 0xFF08121EL,
    listOf(0xFF6A7A8AL, 0xFFC8D8E8L, 0xFFE8F0FAL, 0xFF6A4A32L, 0xFFA8B8C8L, 0xFFE8C060L, 0xFFFFD890L, 0xFF9AD8FFL),
    listOf(
                lz(656.8f, 303.0f, 60.0f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 90.0f, 260.0f, 0xFF58FFB0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 298.0f, 100.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 298.0f, 100.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 368.0f, 56.0f, 0xFFFFB060, 0.8f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(656.8f, 303.0f, 0xFFFFCF70, 0.5f, 330.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 90.0f, 0xFF58FFB0, 0.4f, 1430.0f, 80.0f, 0.1f, false, P.FUNDO),
                fl(120.0f, 298.0f, 0xFFFFE8A0, 0.3f, 550.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 298.0f, 0xFFFFE8A0, 0.3f, 550.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 368.0f, 0xFFFFB060, 0.9f, 392.0f, 15.0f, 0.9f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 14, 410.0f, 300.0f, 480.0f, 370.0f, 0xFFFFB060, 0xFFFF6A1C, 1.3f, 4.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 410.0f, 280.0f, 480.0f, 360.0f, 0xFFFFD890, 0xFFFF8A30, 1.1f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.LONGE, 0.0f, 0.0f, 512.0f, 420.0f, 0xFFFFFFFF, 0xFFFFFFFF, 30, 0.8f, 8, 9.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 26, 0.9f, 9, 6.0f, false, false),
            ),
)

private fun coruja_noturna_trabalho(): CenarioDef = def(
    "coruja_noturna", Ambiente.TRABALHO, "trabalho", 0xFF040A14L, 0xFF14243AL, 0xFFBFD8FFL, 0xFF040A14L,
    listOf(0xFF2A3A4AL, 0xFF6A8AA8L, 0xFF2A3A38L, 0xFF3A2A22L, 0xFF8AA0B8L, 0xFFE8E0A0L, 0xFFBFD8FFL, 0xFF8AFFD8L),
    listOf(
                lz(200.0f, 270.0f, 28.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 268.0f, 28.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 120.0f, 200.0f, 0xFFDFE8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(64.0f, 258.0f, 90.0f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(364.0f, 258.0f, 90.0f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(704.0f, 258.0f, 90.0f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(467.0f, 368.2f, 22.0f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(482.1f, 367.4f, 22.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(492.8f, 369.8f, 20.3f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(480.0f, 362.0f, 60.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(740.0f, 330.0f, 40.0f, 0xFFBFD8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(810.0f, 322.0f, 25.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(920.0f, 326.0f, 48.0f, 0xFF8AFFD8, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(62.0f, 356.0f, 24.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(332.0f, 356.0f, 24.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 270.0f, 0xFF8AFFD8, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 268.0f, 0xFF8AFFD8, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 120.0f, 0xFFDFE8FF, 0.4f, 1100.0f, 70.0f, 0.1f, false, P.FUNDO),
                fl(64.0f, 258.0f, 0xFF8AFFD8, 0.3f, 495.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(364.0f, 258.0f, 0xFF8AFFD8, 0.3f, 495.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(704.0f, 258.0f, 0xFF8AFFD8, 0.3f, 495.0f, 50.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 362.0f, 0xFF8AFFD8, 0.3f, 330.0f, 20.0f, 0.3f, false, P.MEIO),
                fl(740.0f, 330.0f, 0xFFBFD8FF, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(810.0f, 322.0f, 0xFF8AFFD8, 0.3f, 144.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(920.0f, 326.0f, 0xFF8AFFD8, 0.6f, 264.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 14, 24.0f, 150.0f, 1000.0f, 390.0f, 0xFF8AFFD8, 0xFFBFD8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 30, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 60.0f, 30.0f, 220.0f, 80.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1, 0.9f, 2, 14.0f, false, false),
            ),
)

private fun coruja_noturna_lazer(): CenarioDef = def(
    "coruja_noturna", Ambiente.LAZER, "lazer", 0xFF040A14L, 0xFF14243AL, 0xFFBFD8FFL, 0xFF040A14L,
    listOf(0xFF2A3A4AL, 0xFF6A8AA8L, 0xFF2A3A38L, 0xFF3A2A22L, 0xFF8AA0B8L, 0xFFE8E0A0L, 0xFFBFD8FFL, 0xFF8AFFD8L),
    listOf(
                lz(384.0f, 350.0f, 220.0f, 0xFFDFE8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 290.0f, 90.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 296.0f, 90.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(209.9f, 301.0f, 60.0f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(39.4f, 238.1f, 50.0f, 0xFFA8FFE0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(155.6f, 257.6f, 50.0f, 0xFFA8FFE0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(271.9f, 247.8f, 50.0f, 0xFFA8FFE0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(459.4f, 223.2f, 50.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(575.6f, 239.7f, 50.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(691.9f, 231.4f, 50.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(297.4f, 337.8f, 31.9f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(320.1f, 337.7f, 33.1f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(343.4f, 335.0f, 36.7f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(362.5f, 333.9f, 37.5f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(621.1f, 337.0f, 30.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(639.1f, 341.5f, 19.6f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(659.8f, 340.7f, 21.8f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 328.0f, 80.0f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(180.0f, 300.0f, 100.0f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 282.0f, 50.0f, 0xFFA8FFE0, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(920.0f, 282.0f, 50.0f, 0xFFC8A0FF, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(239.1f, 366.0f, 30.9f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(261.4f, 372.3f, 21.3f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(277.0f, 370.7f, 22.3f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(662.0f, 366.9f, 31.2f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(687.6f, 365.5f, 38.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(713.5f, 369.7f, 23.2f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(736.8f, 365.0f, 36.7f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(260.0f, 362.0f, 70.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 362.0f, 70.0f, 0xFFD8A0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(504.4f, 373.5f, 15.1f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(520.5f, 373.2f, 13.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(531.4f, 373.9f, 12.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(883.5f, 368.7f, 22.1f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(898.5f, 368.1f, 21.9f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 364.8f, 30.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 360.6f, 40.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 364.8f, 30.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(782.0f, 358.0f, 24.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(812.0f, 358.0f, 24.0f, 0xFFBFD8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(852.0f, 358.0f, 24.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 350.0f, 0xFFDFE8FF, 0.4f, 1210.0f, 70.0f, 0.1f, false, P.FUNDO),
                fl(330.0f, 290.0f, 0xFF8AFFD8, 0.2f, 495.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(620.0f, 296.0f, 0xFF8AFFD8, 0.2f, 495.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(209.9f, 301.0f, 0xFFFFCF70, 0.5f, 330.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(39.4f, 238.1f, 0xFFA8FFE0, 0.2f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(271.9f, 247.8f, 0xFFA8FFE0, 0.2f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(459.4f, 223.2f, 0xFFC8A0FF, 0.2f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(691.9f, 231.4f, 0xFFC8A0FF, 0.2f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(520.0f, 328.0f, 0xFF8AFFD8, 0.3f, 440.0f, 30.0f, 0.3f, false, P.FUNDO),
                fl(180.0f, 300.0f, 0xFFFFCF70, 0.3f, 550.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(110.0f, 282.0f, 0xFFA8FFE0, 0.4f, 275.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(920.0f, 282.0f, 0xFFC8A0FF, 0.4f, 275.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(260.0f, 362.0f, 0xFF8AFFD8, 0.3f, 385.0f, 30.0f, 0.5f, false, P.MEIO),
                fl(700.0f, 362.0f, 0xFFD8A0FF, 0.3f, 385.0f, 30.0f, 0.5f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 18, 24.0f, 150.0f, 1000.0f, 390.0f, 0xFF8AFFD8, 0xFFBFD8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 100.0f, 360.0f, 700.0f, 400.0f, 0xFFBFD8FF, 0xFFBFD8FF, 2.0f, 7.0f, false, 0.4f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 0.0f, 200.0f, 1024.0f, 380.0f, 0xFFC8FFB0, 0xFFC8FFB0, 1.1f, 8.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 34, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 100.0f, 3.0f, 100.0f, 0xFF0A1626, 0xFF0A1626, 3, 1.0f, 7, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 6.0f, 80.0f, 0xFF05080F, 0xFF05080F, 4, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 200.0f, 800.0f, 190.0f, 0xFFA8FFE0, 0xFFA8FFE0, 14, 0.8f, 14, 10.0f, false, true),
            ),
)

private fun coruja_noturna_casa(): CenarioDef = def(
    "coruja_noturna", Ambiente.CASA, "casa", 0xFF040A14L, 0xFF14243AL, 0xFF8AFFD8L, 0xFF060C14L,
    listOf(0xFF2A3A4AL, 0xFF6A8AA8L, 0xFF2A3A38L, 0xFF3A2A22L, 0xFF8AA0B8L, 0xFFE8E0A0L, 0xFFBFD8FFL, 0xFF8AFFD8L),
    listOf(
                lz(120.0f, 90.0f, 48.0f, 0xFF8AFFD8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 140.0f, 190.0f, 0xFFBFD8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 92.0f, 100.0f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(568.3f, 369.6f, 21.0f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(579.2f, 369.3f, 21.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(595.5f, 373.8f, 14.3f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(140.0f, 341.0f, 70.0f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(460.0f, 364.8f, 30.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(490.0f, 360.6f, 40.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(902.0f, 356.0f, 24.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(932.0f, 362.0f, 24.0f, 0xFFBFD8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(120.0f, 90.0f, 0xFF8AFFD8, 0.5f, 264.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(560.0f, 140.0f, 0xFFBFD8FF, 0.4f, 1045.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(120.0f, 92.0f, 0xFF8AFFD8, 0.3f, 550.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(140.0f, 341.0f, 0xFF8AFFD8, 0.4f, 385.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFF8AFFD8, 0xFF8AFFD8, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 480.0f, 20.0f, 160.0f, 320.0f, 0xFFBFD8FF, 0xFFBFD8FF, 1, 0.2f, 4, 6.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.FUNDO, 470.0f, 60.0f, 180.0f, 170.0f, 0xFFDFE8FF, 0xFFDFE8FF, 10, 0.9f, 5, 6.0f, false, false),
            ),
)

private fun coruja_noturna_comer(): CenarioDef = def(
    "coruja_noturna", Ambiente.COMER, "comer", 0xFF040A14L, 0xFF14243AL, 0xFFBFD8FFL, 0xFF040A14L,
    listOf(0xFF2A3A4AL, 0xFF6A8AA8L, 0xFF2A3A38L, 0xFF3A2A22L, 0xFF8AA0B8L, 0xFFE8E0A0L, 0xFFBFD8FFL, 0xFF8AFFD8L),
    listOf(
                lz(182.0f, 325.1f, 27.4f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(199.3f, 328.7f, 17.1f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(215.8f, 325.1f, 25.7f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(430.8f, 323.8f, 26.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(448.0f, 328.1f, 21.4f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(468.0f, 326.4f, 21.5f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 100.0f, 200.0f, 0xFFDFE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 290.0f, 90.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 296.0f, 90.0f, 0xFF8AFFD8, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(35.2f, 372.3f, 16.3f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(43.9f, 373.5f, 14.9f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(430.0f, 329.6f, 19.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(480.0f, 329.6f, 19.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 329.6f, 19.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(610.0f, 329.6f, 19.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(150.0f, 364.8f, 30.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(190.0f, 360.6f, 40.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 364.8f, 30.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(930.0f, 360.6f, 40.6f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(970.0f, 364.8f, 30.8f, 0xFF8AFFD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 130.0f, 38.4f, 0xFF8AFFD8, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 100.0f, 0xFFDFE8FF, 0.4f, 1100.0f, 70.0f, 0.1f, false, P.FUNDO),
                fl(330.0f, 290.0f, 0xFF8AFFD8, 0.2f, 495.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(620.0f, 296.0f, 0xFF8AFFD8, 0.2f, 495.0f, 50.0f, 0.5f, false, P.FUNDO),
                fl(520.0f, 130.0f, 0xFF8AFFD8, 0.3f, 216.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 16, 24.0f, 150.0f, 1000.0f, 390.0f, 0xFF8AFFD8, 0xFFBFD8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 300.0f, 1024.0f, 390.0f, 0xFF8AFFD8, 0xFF8AFFD8, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 30, 0.9f, 9, 6.0f, false, false),
            ),
)

private fun dragao_bambu_trabalho(): CenarioDef = def(
    "dragao_bambu", Ambiente.TRABALHO, "trabalho", 0xFF8AC0C8L, 0xFFE8ECC0L, 0xFFFFF0B0L, 0xFF1A3A1EL,
    listOf(0xFF7A8A6AL, 0xFFAAB890L, 0xFF8AA050L, 0xFF8A6A3AL, 0xFFA8A070L, 0xFFD8B858L, 0xFFFFF0B0L, 0xFFA8FF90L),
    listOf(
                lz(200.0f, 60.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 60.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 336.0f, 44.0f, 0xFFFFF0B0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(950.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(100.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 60.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(470.0f, 60.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(290.0f, 336.0f, 0xFFFFF0B0, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(950.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(100.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFF5AA04A, 0xFFB8E070, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 80.0f, 0xFFFFFFF0, 0xFFFFFFF0, 3, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFD0FFB0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 90.0f, 3.0f, 110.0f, 0xFF303040, 0xFF303040, 3, 1.0f, 41, 6.0f, false, false),
            ),
)

private fun dragao_bambu_lazer(): CenarioDef = def(
    "dragao_bambu", Ambiente.LAZER, "lazer", 0xFF8AC0C8L, 0xFFE8ECC0L, 0xFFFFF0B0L, 0xFF1A3A1EL,
    listOf(0xFF7A8A6AL, 0xFFAAB890L, 0xFF8AA050L, 0xFF8A6A3AL, 0xFFA8A070L, 0xFFD8B858L, 0xFFFFF0B0L, 0xFFA8FF90L),
    listOf(
                lz(300.0f, 329.4f, 30.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(240.0f, 339.2f, 30.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(300.0f, 329.4f, 0xFFFFD890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(240.0f, 339.2f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFF5AA04A, 0xFFB8E070, 2.0f, 10.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 12, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 200.0f, 0.0f, 70.0f, 340.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.3f, 2, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 520.0f, 0.0f, 80.0f, 340.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFF0, 0xFFFFFFF0, 3, 0.7f, 2, 35.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 110.0f, 0xFF2A4A3A, 0xFF2A4A3A, 4, 1.0f, 4, 6.0f, false, false),
            ),
)

private fun dragao_bambu_casa(): CenarioDef = def(
    "dragao_bambu", Ambiente.CASA, "casa", 0xFF8AC0C8L, 0xFFE8ECC0L, 0xFFFFF0B0L, 0xFF1A3A1EL,
    listOf(0xFF7A8A6AL, 0xFFAAB890L, 0xFF8AA050L, 0xFF8A6A3AL, 0xFFA8A070L, 0xFFD8B858L, 0xFFFFF0B0L, 0xFFA8FF90L),
    listOf(
                lz(420.0f, 70.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(462.7f, 148.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(970.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 360.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(420.0f, 70.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(970.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFF5AA04A, 0xFFB8E070, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 540.0f, 60.0f, 50.0f, 280.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFD0FFB0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 90.0f, 3.0f, 110.0f, 0xFF303040, 0xFF303040, 3, 1.0f, 41, 6.0f, false, false),
            ),
)

private fun dragao_bambu_comer(): CenarioDef = def(
    "dragao_bambu", Ambiente.COMER, "comer", 0xFF8AC0C8L, 0xFFE8ECC0L, 0xFFFFF0B0L, 0xFF1A3A1EL,
    listOf(0xFF7A8A6AL, 0xFFAAB890L, 0xFF8AA050L, 0xFF8A6A3AL, 0xFFA8A070L, 0xFFD8B858L, 0xFFFFF0B0L, 0xFFA8FF90L),
    listOf(
                lz(150.0f, 50.0f, 35.2f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 50.0f, 35.2f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(630.0f, 50.0f, 35.2f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 104.0f, 35.2f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 80.0f, 35.2f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 80.0f, 35.2f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 104.0f, 35.2f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(720.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(740.0f, 362.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(150.0f, 50.0f, 0xFFFFCF70, 0.4f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(400.0f, 50.0f, 0xFFFFCF70, 0.4f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(630.0f, 50.0f, 0xFFFFCF70, 0.4f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(110.0f, 104.0f, 0xFFFFCF70, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(300.0f, 80.0f, 0xFFFFCF70, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 80.0f, 0xFFFFCF70, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(650.0f, 104.0f, 0xFFFFCF70, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(720.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFF5AA04A, 0xFFB8E070, 2.0f, 10.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 330.0f, 70.0f, 10.0f, 0xFFF0F0E0, 0xFFF0F0E0, 5, 0.2f, 6, 4.8f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 0.0f, 70.0f, 340.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFD0FFB0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_celestial_trabalho(): CenarioDef = def(
    "dragao_celestial", Ambiente.TRABALHO, "trabalho", 0xFF4A3A8AL, 0xFFF8C8B0L, 0xFFFFD0A0L, 0xFF2A1030L,
    listOf(0xFF8A7A8AL, 0xFFC8B8C0L, 0xFFE8D0C0L, 0xFF7A3A2AL, 0xFFC89A3AL, 0xFFE0B050L, 0xFFFFD0A0L, 0xFFFF9A7AL),
    listOf(
                lz(170.0f, 112.0f, 38.4f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(386.0f, 112.0f, 38.4f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(626.0f, 112.0f, 38.4f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 334.0f, 44.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(100.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(950.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(830.0f, 340.8f, 30.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(170.0f, 112.0f, 0xFFFFCF70, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(386.0f, 112.0f, 0xFFFFCF70, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(626.0f, 112.0f, 0xFFFFCF70, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(290.0f, 334.0f, 0xFFFFD890, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(100.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(950.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(830.0f, 340.8f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFFFE0C0, 0xFFFFE0C0, 1.4f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 16, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFF0A0B8, 0xFFFFC8D8, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 320.0f, 512.0f, 90.0f, 0xFFFFE8E0, 0xFFFFE8E0, 4, 0.8f, 5, 40.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFF0C0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 90.0f, 3.0f, 110.0f, 0xFF303040, 0xFF303040, 3, 1.0f, 41, 6.0f, false, false),
            ),
)

private fun dragao_celestial_lazer(): CenarioDef = def(
    "dragao_celestial", Ambiente.LAZER, "lazer", 0xFF4A3A8AL, 0xFFF8C8B0L, 0xFFFFD0A0L, 0xFF2A1030L,
    listOf(0xFF8A7A8AL, 0xFFC8B8C0L, 0xFFE8D0C0L, 0xFF7A3A2AL, 0xFFC89A3AL, 0xFFE0B050L, 0xFFFFD0A0L, 0xFFFF9A7AL),
    listOf(
                lz(330.0f, 329.4f, 30.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 329.4f, 30.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(220.0f, 339.2f, 30.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 329.4f, 0xFFFFD890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(700.0f, 329.4f, 0xFFFFD890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(220.0f, 339.2f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 40.0f, 1024.0f, 380.0f, 0xFFFFE0C0, 0xFFFFE0C0, 1.4f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 16, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFF0A0B8, 0xFFFFC8D8, 2.0f, 10.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 300.0f, 0xFFF0A0B8, 0xFFFFC8D8, 2.2f, 12.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 300.0f, 512.0f, 110.0f, 0xFFFFE8E0, 0xFFFFE8E0, 5, 0.8f, 2, 35.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 100.0f, 3.0f, 110.0f, 0xFF4A2A4A, 0xFF4A2A4A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 160.0f, 1024.0f, 240.0f, 0xFFFFD0A0, 0xFFFFFFFF, 16, 0.6f, 5, 8.0f, false, true),
            ),
)

private fun dragao_celestial_casa(): CenarioDef = def(
    "dragao_celestial", Ambiente.CASA, "casa", 0xFF4A3A8AL, 0xFFF8C8B0L, 0xFFFFD0A0L, 0xFF2A1030L,
    listOf(0xFF8A7A8AL, 0xFFC8B8C0L, 0xFFE8D0C0L, 0xFF7A3A2AL, 0xFFC89A3AL, 0xFFE0B050L, 0xFFFFD0A0L, 0xFFFF9A7AL),
    listOf(
                lz(200.0f, 70.0f, 35.2f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 70.0f, 35.2f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(651.7f, 158.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(970.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 360.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(200.0f, 70.0f, 0xFFFFCF80, 0.4f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(650.0f, 70.0f, 0xFFFFCF80, 0.4f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(970.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFFFE0C0, 0xFFFFE0C0, 1.4f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 16, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFF0A0B8, 0xFFFFC8D8, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 320.0f, 512.0f, 90.0f, 0xFFFFE8E0, 0xFFFFE8E0, 3, 0.8f, 6, 40.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFF0C0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 90.0f, 3.0f, 110.0f, 0xFF303040, 0xFF303040, 3, 1.0f, 41, 6.0f, false, false),
            ),
)

private fun dragao_celestial_comer(): CenarioDef = def(
    "dragao_celestial", Ambiente.COMER, "comer", 0xFF4A3A8AL, 0xFFF8C8B0L, 0xFFFFD0A0L, 0xFF2A1030L,
    listOf(0xFF8A7A8AL, 0xFFC8B8C0L, 0xFFE8D0C0L, 0xFF7A3A2AL, 0xFFC89A3AL, 0xFFE0B050L, 0xFFFFD0A0L, 0xFFFF9A7AL),
    listOf(
                lz(240.0f, 80.0f, 38.4f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 80.0f, 38.4f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 114.0f, 35.2f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 90.0f, 35.2f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 90.0f, 35.2f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 114.0f, 35.2f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(720.0f, 331.0f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(740.0f, 362.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(240.0f, 80.0f, 0xFFFFCF80, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 80.0f, 0xFFFFCF80, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(110.0f, 114.0f, 0xFFFFCF70, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(300.0f, 90.0f, 0xFFFFCF70, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 90.0f, 0xFFFFCF70, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(650.0f, 114.0f, 0xFFFFCF70, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(720.0f, 331.0f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFFFE0C0, 0xFFFFE0C0, 1.4f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 16, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFF0A0B8, 0xFFFFC8D8, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 330.0f, 70.0f, 10.0f, 0xFFFFF0E8, 0xFFFFF0E8, 5, 0.2f, 6, 4.8f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 320.0f, 512.0f, 90.0f, 0xFFFFE8E0, 0xFFFFE8E0, 3, 0.8f, 7, 40.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFF0C0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_classico_trabalho(): CenarioDef = def(
    "dragao_classico", Ambiente.TRABALHO, "trabalho", 0xFF6AA8C8L, 0xFF6A4A2CL, 0xFFFFE8A0L, 0xFF14301AL,
    listOf(0xFF5A5A4AL, 0xFF8A8A6AL, 0xFF4A6A30L, 0xFF4A3322L, 0xFF8A8A6AL, 0xFFD8B04AL, 0xFFFFE8A0L, 0xFFA0FF80L),
    listOf(
                lz(140.0f, 120.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 120.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(163.3f, 138.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(300.0f, 326.0f, 44.0f, 0xFFFFE8A0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 322.0f, 48.0f, 0xFFA0FF80, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 316.0f, 52.8f, 0xFFA0FF80, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(91.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(100.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(109.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(140.0f, 120.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(600.0f, 120.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(300.0f, 326.0f, 0xFFFFE8A0, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(560.0f, 322.0f, 0xFFA0FF80, 0.6f, 264.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(700.0f, 316.0f, 0xFFA0FF80, 0.8f, 290.4f, 30.0f, 0.3f, false, P.MEIO),
                fl(100.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 100.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 40.0f, 90.0f, 290.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 300.0f, 330.0f, 50.0f, 10.0f, 0xFFFFE8B0, 0xFFFFE8B0, 5, 0.1f, 5, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFE0A0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_classico_lazer(): CenarioDef = def(
    "dragao_classico", Ambiente.LAZER, "lazer", 0xFF6AA8C8L, 0xFFD8E8B0L, 0xFFFFE8A0L, 0xFF14301AL,
    listOf(0xFF5A5A4AL, 0xFF8A8A6AL, 0xFF4A6A30L, 0xFF4A3322L, 0xFF8A8A6AL, 0xFFD8B04AL, 0xFFFFE8A0L, 0xFFA0FF80L),
    listOf(
                lz(800.0f, 364.0f, 46.0f, 0xFFFFB050, 0.7f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(800.0f, 364.0f, 0xFFFFB050, 0.9f, 322.0f, 15.0f, 0.9f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 18, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 14, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 40, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 200.0f, 0.0f, 70.0f, 340.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.3f, 2, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 460.0f, 0.0f, 90.0f, 340.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 640.0f, 0.0f, 60.0f, 340.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.2f, 4, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A2A, 0xFF2A4A2A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFF4F8E8, 0xFFF4F8E8, 3, 0.7f, 5, 40.0f, false, false),
            ),
)

private fun dragao_classico_casa(): CenarioDef = def(
    "dragao_classico", Ambiente.CASA, "casa", 0xFF6AA8C8L, 0xFF6A4A2CL, 0xFFFFE8A0L, 0xFF14301AL,
    listOf(0xFF5A5A4AL, 0xFF8A8A6AL, 0xFF4A6A30L, 0xFF4A3322L, 0xFF8A8A6AL, 0xFFD8B04AL, 0xFFFFE8A0L, 0xFFA0FF80L),
    listOf(
                lz(300.0f, 110.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 90.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(654.0f, 138.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(480.0f, 297.4f, 152.0f, 0xFFFF9040, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(790.0f, 360.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(300.0f, 110.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(420.0f, 90.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 297.4f, 0xFFFF9040, 0.9f, 512.0f, 85.0f, 1.0f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 12, 420.0f, 270.0f, 540.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 570.0f, 50.0f, 60.0f, 290.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFE0A0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 90.0f, 3.0f, 110.0f, 0xFF303040, 0xFF303040, 3, 1.0f, 41, 6.0f, false, false),
            ),
)

private fun dragao_classico_comer(): CenarioDef = def(
    "dragao_classico", Ambiente.COMER, "comer", 0xFF6AA8C8L, 0xFFD8E8B0L, 0xFFFFE8A0L, 0xFF14301AL,
    listOf(0xFF5A5A4AL, 0xFF8A8A6AL, 0xFF4A6A30L, 0xFF4A3322L, 0xFF8A8A6AL, 0xFFD8B04AL, 0xFFFFE8A0L, 0xFFA0FF80L),
    listOf(
                lz(200.0f, 60.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(500.0f, 60.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(860.0f, 364.0f, 46.0f, 0xFFFFB050, 0.7f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(200.0f, 60.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(500.0f, 60.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(860.0f, 364.0f, 0xFFFFB050, 0.9f, 322.0f, 15.0f, 0.9f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 14, 860.0f, 280.0f, 940.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 12, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 0.0f, 80.0f, 340.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.3f, 2, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 900.0f, 340.0f, 90.0f, 12.0f, 0xFF9A9A8A, 0xFF9A9A8A, 6, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFE0A0, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_cosmico_trabalho(): CenarioDef = def(
    "dragao_cosmico", Ambiente.TRABALHO, "trabalho", 0xFF05021AL, 0xFF2C2268L, 0xFFCFA8FFL, 0xFF0A0620L,
    listOf(0xFF2A2060L, 0xFF5A4AA0L, 0xFF2C2268L, 0xFF3A2A6AL, 0xFF8A8AC8L, 0xFFFFD878L, 0xFFCFA8FFL, 0xFF7FE8FFL),
    listOf(
                lz(200.0f, 230.0f, 32.4f, 0xFF7FE8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(570.0f, 230.0f, 32.4f, 0xFF7FE8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(110.0f, 88.0f, 28.8f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(660.0f, 88.0f, 28.8f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(170.0f, 213.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(571.7f, 193.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(260.0f, 322.0f, 48.0f, 0xFF7FE8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(430.0f, 324.0f, 44.0f, 0xFF7FE8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 292.0f, 78.2f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 326.0f, 40.0f, 0xFFCFA8FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 317.0f, 60.5f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 302.0f, 54.4f, 0xFFA08AFF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(460.0f, 365.0f, 24.0f, 0xFFFF8A6A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 365.0f, 24.0f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 230.0f, 0xFF7FE8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(570.0f, 230.0f, 0xFF7FE8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(110.0f, 88.0f, 0xFFA08AFF, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(660.0f, 88.0f, 0xFFA08AFF, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(260.0f, 322.0f, 0xFF7FE8FF, 0.6f, 264.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(430.0f, 324.0f, 0xFF7FE8FF, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(600.0f, 292.0f, 0xFFFFD070, 0.6f, 430.1f, 30.0f, 0.3f, false, P.MEIO),
                fl(760.0f, 326.0f, 0xFFCFA8FF, 0.4f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(880.0f, 317.0f, 0xFF7FE8FF, 0.5f, 260.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(960.0f, 302.0f, 0xFFA08AFF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.RUNA, 24, 40.0f, 120.0f, 984.0f, 372.0f, 0xFF7FE8FF, 0xFFFFD878, 7.0f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 70, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFDFD0FF, 0xFFDFD0FF, 1.4f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 14, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFCFA8FF, 0xFFCFA8FF, 4.0f, 8.0f, true, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 330.0f, 0xFFDFE8FF, 0xFFFFE8FF, 40, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 40.0f, 30.0f, 300.0f, 140.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1, 0.9f, 5, 10.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 0.0f, 40.0f, 768.0f, 260.0f, 0xFFCFA8FF, 0xFFFFFFFF, 8, 0.9f, 2, 4.0f, false, false),
            ),
)

private fun dragao_cosmico_lazer(): CenarioDef = def(
    "dragao_cosmico", Ambiente.LAZER, "lazer", 0xFF05021AL, 0xFF241660L, 0xFFCFA8FFL, 0xFF0A0620L,
    listOf(0xFF2A2060L, 0xFF5A4AA0L, 0xFF2C2268L, 0xFF3A2A6AL, 0xFF8A8AC8L, 0xFFFFD878L, 0xFFCFA8FFL, 0xFF7FE8FFL),
    listOf(
                lz(300.0f, 244.0f, 44.8f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 202.0f, 44.8f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 271.0f, 84.0f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 312.0f, 66.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 286.0f, 72.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(430.0f, 324.0f, 48.0f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(150.0f, 365.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 365.0f, 24.0f, 0xFFFF8A6A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 332.0f, 34.0f, 0xFF7FE8FF, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(300.0f, 244.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(520.0f, 202.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(300.0f, 271.0f, 0xFFA08AFF, 0.5f, 300.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(560.0f, 312.0f, 0xFF7FE8FF, 0.5f, 260.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(760.0f, 286.0f, 0xFF7FE8FF, 0.5f, 300.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(430.0f, 324.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(600.0f, 332.0f, 0xFF7FE8FF, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 60, 0.0f, 100.0f, 1024.0f, 390.0f, 0xFFDFD0FF, 0xFFDFD0FF, 1.3f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 20, 24.0f, 150.0f, 1000.0f, 380.0f, 0xFFCFA8FF, 0xFF7FE8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 330.0f, 0xFFDFE8FF, 0xFFFFE8FF, 46, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 20.0f, 20.0f, 330.0f, 160.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1, 0.9f, 5, 9.0f, false, false),
                vv(TipoVivo.COMETA, P.FUNDO, 100.0f, 40.0f, 400.0f, 120.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1, 0.8f, 8, 14.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 200.0f, 200.0f, 640.0f, 160.0f, 0xFFCFA8FF, 0xFFFFFFFF, 10, 0.9f, 4, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 100.0f, 1024.0f, 300.0f, 0xFFCFA8FF, 0xFF7FE8FF, 24, 0.7f, 6, 9.0f, false, true),
            ),
)

private fun dragao_cosmico_casa(): CenarioDef = def(
    "dragao_cosmico", Ambiente.CASA, "casa", 0xFF05021AL, 0xFF2C2268L, 0xFFCFA8FFL, 0xFF0A0620L,
    listOf(0xFF2A2060L, 0xFF5A4AA0L, 0xFF2C2268L, 0xFF3A2A6AL, 0xFF8A8AC8L, 0xFFFFD878L, 0xFFCFA8FFL, 0xFF7FE8FFL),
    listOf(
                lz(600.0f, 200.0f, 32.4f, 0xFFCFA8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(30.0f, 240.0f, 32.4f, 0xFFCFA8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(300.0f, 60.0f, 32.0f, 0xFFCFA8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 60.0f, 32.0f, 0xFFCFA8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(75.0f, 153.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(98.3f, 148.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(120.0f, 308.0f, 39.6f, 0xFF7FE8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(660.0f, 298.0f, 68.0f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 292.0f, 54.4f, 0xFFCFA8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(981.0f, 303.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(990.0f, 299.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(999.0f, 303.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(40.0f, 354.0f, 40.0f, 0xFFA08AFF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 332.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(880.0f, 357.0f, 24.0f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(600.0f, 200.0f, 0xFFCFA8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(30.0f, 240.0f, 0xFFCFA8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(300.0f, 60.0f, 0xFFCFA8FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(460.0f, 60.0f, 0xFFCFA8FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(120.0f, 308.0f, 0xFF7FE8FF, 0.8f, 217.8f, 30.0f, 0.3f, false, P.MEIO),
                fl(660.0f, 298.0f, 0xFFFFD070, 0.6f, 374.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(800.0f, 292.0f, 0xFFCFA8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(990.0f, 304.0f, 0xFFCFA8FF, 0.5f, 220.0f, 40.0f, 0.5f, false, P.MEIO),
                fl(40.0f, 354.0f, 0xFFA08AFF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 60, 8.0f, 80.0f, 1016.0f, 380.0f, 0xFFDFD0FF, 0xFFDFD0FF, 1.3f, 4.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 18, 24.0f, 150.0f, 1000.0f, 380.0f, 0xFFCFA8FF, 0xFF7FE8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 330.0f, 0xFFDFE8FF, 0xFFFFE8FF, 36, 1.0f, 2, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 640.0f, 220.0f, 300.0f, 150.0f, 0xFFCFA8FF, 0xFFFFFFFF, 8, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFC8A0FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_cosmico_comer(): CenarioDef = def(
    "dragao_cosmico", Ambiente.COMER, "comer", 0xFF05021AL, 0xFF2C2268L, 0xFFCFA8FFL, 0xFF0A0620L,
    listOf(0xFF2A2060L, 0xFF5A4AA0L, 0xFF2C2268L, 0xFF3A2A6AL, 0xFF8A8AC8L, 0xFFFFD878L, 0xFFCFA8FFL, 0xFF7FE8FFL),
    listOf(
                lz(180.0f, 190.0f, 32.4f, 0xFF7FE8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(580.0f, 190.0f, 32.4f, 0xFF7FE8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(246.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(258.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(270.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(282.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(294.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(476.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(488.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(500.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(512.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(524.0f, 23.0f, 20.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(308.3f, 133.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(351.0f, 289.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(360.0f, 285.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(369.0f, 289.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(671.0f, 289.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(680.0f, 285.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(689.0f, 289.0f, 24.0f, 0xFFCFA8FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(880.0f, 302.0f, 54.4f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 327.0f, 49.5f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(130.0f, 304.0f, 57.8f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 365.0f, 24.0f, 0xFFA08AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(180.0f, 190.0f, 0xFF7FE8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(580.0f, 190.0f, 0xFF7FE8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(360.0f, 290.0f, 0xFFCFA8FF, 0.5f, 220.0f, 40.0f, 0.5f, false, P.MEIO),
                fl(680.0f, 290.0f, 0xFFCFA8FF, 0.5f, 220.0f, 40.0f, 0.5f, false, P.MEIO),
                fl(880.0f, 302.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(960.0f, 327.0f, 0xFF7FE8FF, 0.5f, 260.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(130.0f, 304.0f, 0xFFFFD070, 0.6f, 317.9f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 50, 0.0f, 100.0f, 1024.0f, 380.0f, 0xFFDFD0FF, 0xFFDFD0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFCFA8FF, 0xFFCFA8FF, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 330.0f, 0xFFDFE8FF, 0xFFFFE8FF, 36, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 360.0f, 230.0f, 330.0f, 100.0f, 0xFFFFD878, 0xFFFFFFFF, 8, 0.9f, 5, 4.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 470.0f, 330.0f, 60.0f, 8.0f, 0xFFEFE0FF, 0xFFEFE0FF, 5, 0.2f, 6, 4.8f, false, false),
            ),
)

private fun dragao_fogo_trabalho(): CenarioDef = def(
    "dragao_fogo", Ambiente.TRABALHO, "trabalho", 0xFF2A0C12L, 0xFF5A2418L, 0xFFFF8A3AL, 0xFF1A0608L,
    listOf(0xFF3A2428L, 0xFF5E3832L, 0xFF3C2A2CL, 0xFF4A2C20L, 0xFF3A3236L, 0xFFE0A040L, 0xFFFFB060L, 0xFFFF7A30L),
    listOf(
                lz(268.0f, 170.0f, 39.6f, 0xFFFF8A3A, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(502.0f, 170.0f, 39.6f, 0xFFFF8A3A, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(170.0f, 334.4f, 117.0f, 0xFFFF6A1C, 0.8f, TipoLuz.BRASA, P.MEIO),
                lz(820.0f, 368.0f, 42.0f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(820.0f, 335.0f, 57.0f, 0xFFFFB040, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(590.0f, 322.0f, 34.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(990.0f, 322.0f, 34.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(360.0f, 328.0f, 34.0f, 0xFFFF9A3A, 0.4f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(268.0f, 170.0f, 0xFFFF8A3A, 0.5f, 286.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(502.0f, 170.0f, 0xFFFF8A3A, 0.5f, 286.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(170.0f, 334.4f, 0xFFFF6A1C, 0.9f, 845.0f, 40.0f, 0.9f, false, P.MEIO),
                fl(820.0f, 335.0f, 0xFFFFB040, 0.5f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
                fl(590.0f, 322.0f, 0xFFFF7A30, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(990.0f, 322.0f, 0xFFFF7A30, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(360.0f, 328.0f, 0xFFFF9A3A, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 18, 120.0f, 280.0f, 230.0f, 340.0f, 0xFFFFC060, 0xFFFF6A20, 1.2f, 3.2f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRASA, 40, 20.0f, 100.0f, 1000.0f, 380.0f, 0xFFFFB050, 0xFFFF5A20, 1.1f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFFF9A50, 0xFFFF9A50, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 170.0f, 270.0f, 150.0f, 22.0f, 0xFF3A2A30, 0xFF3A2A30, 8, 0.3f, 4, 6.5f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 20.0f, 120.0f, 984.0f, 260.0f, 0xFFFF8A3A, 0xFFFFD890, 26, 0.7f, 9, 7.0f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFB060, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_fogo_lazer(): CenarioDef = def(
    "dragao_fogo", Ambiente.LAZER, "lazer", 0xFF2C0C14L, 0xFFFF8A3AL, 0xFFFF7A30L, 0xFF1A0608L,
    listOf(0xFF3A2428L, 0xFF5E3832L, 0xFF3C2A2CL, 0xFF4A2C20L, 0xFF3A3236L, 0xFFE0A040L, 0xFFFFB060L, 0xFFFF7A30L),
    listOf(
                lz(430.0f, 378.0f, 117.0f, 0xFFFF6A1C, 0.6f, TipoLuz.BRASA, P.MEIO),
                lz(760.0f, 376.0f, 78.0f, 0xFFFF6A1C, 0.6f, TipoLuz.BRASA, P.MEIO),
                lz(590.0f, 328.0f, 34.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(215.0f, 324.0f, 34.0f, 0xFFFF9A3A, 0.5f, TipoLuz.CHAMA, P.MEIO),
                lz(850.0f, 324.0f, 34.0f, 0xFFFF9A3A, 0.5f, TipoLuz.CHAMA, P.MEIO),
                lz(170.0f, 380.0f, 28.6f, 0xFFFF6A1C, 0.4f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(430.0f, 378.0f, 0xFFFF6A1C, 0.5f, 630.0f, 15.0f, 0.8f, false, P.MEIO),
                fl(760.0f, 376.0f, 0xFFFF6A1C, 0.5f, 420.0f, 15.0f, 0.8f, false, P.MEIO),
                fl(590.0f, 328.0f, 0xFFFF7A30, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(215.0f, 324.0f, 0xFFFF9A3A, 0.4f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
                fl(850.0f, 324.0f, 0xFFFF9A3A, 0.4f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
                fl(170.0f, 380.0f, 0xFFFF6A1C, 0.4f, 154.0f, 15.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 50, 0.0f, 120.0f, 1024.0f, 380.0f, 0xFFFFB050, 0xFFFF5A20, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 14, 340.0f, 330.0f, 520.0f, 380.0f, 0xFFFFC060, 0xFFFF6A20, 1.1f, 3.5f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 40, 0.0f, 120.0f, 1024.0f, 380.0f, 0xFFFFD890, 0xFFFFD890, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 14, -20.0f, 60.0f, 1044.0f, 380.0f, 0xFFFFC8A0, 0xFFFFC8A0, 1.0f, 3.2f, true, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 150.0f, 372.0f, 120.0f, 18.0f, 0xFF4A3038, 0xFF4A3038, 7, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 900.0f, 372.0f, 140.0f, 22.0f, 0xFF4A3038, 0xFF4A3038, 7, 0.3f, 5, 7.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 90.0f, 170.0f, 0xFF7A3A3A, 0xFF2A1018, 5, 0.6f, 2, 11.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFF8A3A, 0xFFFFD890, 30, 0.7f, 7, 6.0f, false, true),
            ),
)

private fun dragao_fogo_casa(): CenarioDef = def(
    "dragao_fogo", Ambiente.CASA, "casa", 0xFF1A0A0EL, 0xFF5A1C10L, 0xFFFF7A30L, 0xFF12060AL,
    listOf(0xFF3A2428L, 0xFF5E3832L, 0xFF3C2A2CL, 0xFF4A2C20L, 0xFF3A3236L, 0xFFE0A040L, 0xFFFFB060L, 0xFFFF7A30L),
    listOf(
                lz(80.0f, 220.0f, 90.0f, 0xFFFF6A1C, 0.5f, TipoLuz.BRASA, P.FUNDO),
                lz(640.0f, 220.0f, 90.0f, 0xFFFF6A1C, 0.5f, TipoLuz.BRASA, P.FUNDO),
                lz(230.0f, 190.0f, 36.0f, 0xFFFF8A3A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(500.0f, 190.0f, 36.0f, 0xFFFF8A3A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(630.0f, 208.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(512.0f, 396.0f, 220.0f, 0xFFFF6A1C, 0.3f, TipoLuz.BRASA, P.MEIO),
                lz(240.0f, 354.4f, 36.0f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(60.0f, 308.0f, 34.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(700.0f, 324.0f, 34.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(360.0f, 328.0f, 34.0f, 0xFFFF9A3A, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(760.0f, 360.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(80.0f, 220.0f, 0xFFFF6A1C, 0.8f, 380.0f, 80.0f, 0.8f, false, P.FUNDO),
                fl(640.0f, 220.0f, 0xFFFF6A1C, 0.8f, 380.0f, 80.0f, 0.8f, false, P.FUNDO),
                fl(230.0f, 190.0f, 0xFFFF8A3A, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(500.0f, 190.0f, 0xFFFF8A3A, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(512.0f, 396.0f, 0xFFFF6A1C, 0.8f, 460.0f, 10.0f, 0.8f, false, P.MEIO),
                fl(60.0f, 308.0f, 0xFFFF7A30, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(700.0f, 324.0f, 0xFFFF7A30, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(360.0f, 328.0f, 0xFFFF9A3A, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 36, 40.0f, 80.0f, 990.0f, 380.0f, 0xFFFFB050, 0xFFFF5A20, 1.1f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 40, 0.0f, 120.0f, 1024.0f, 380.0f, 0xFFFFD890, 0xFFFFD890, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFFF9A50, 0xFFFF9A50, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 280.0f, 280.0f, 640.0f, 80.0f, 0xFFFF8A5A, 0xFFFFE8D0, 10, 0.9f, 4, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 340.0f, 200.0f, 340.0f, 190.0f, 0xFFFF8A3A, 0xFFFFD890, 18, 0.8f, 2, 5.5f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFB060, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_fogo_comer(): CenarioDef = def(
    "dragao_fogo", Ambiente.COMER, "comer", 0xFF1C0C10L, 0xFF7A3A20L, 0xFFFF8A3AL, 0xFF12060AL,
    listOf(0xFF3A2428L, 0xFF5E3832L, 0xFF3C2A2CL, 0xFF4A2C20L, 0xFF3A3236L, 0xFFE0A040L, 0xFFFFB060L, 0xFFFF7A30L),
    listOf(
                lz(385.0f, 200.0f, 170.0f, 0xFFFF6A1C, 0.6f, TipoLuz.BRASA, P.FUNDO),
                lz(70.0f, 176.0f, 36.0f, 0xFFFF8A3A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(240.0f, 176.0f, 36.0f, 0xFFFF8A3A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(720.0f, 176.0f, 36.0f, 0xFFFF8A3A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(850.0f, 368.0f, 72.0f, 0xFFFF6A1C, 0.7f, TipoLuz.BRASA, P.MEIO),
                lz(40.0f, 318.0f, 34.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(1000.0f, 318.0f, 34.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(240.0f, 328.0f, 34.0f, 0xFFFF9A3A, 0.4f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(385.0f, 200.0f, 0xFFFF6A1C, 0.9f, 520.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(70.0f, 176.0f, 0xFFFF8A3A, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(240.0f, 176.0f, 0xFFFF8A3A, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(720.0f, 176.0f, 0xFFFF8A3A, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(850.0f, 368.0f, 0xFFFF6A1C, 0.9f, 630.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(40.0f, 318.0f, 0xFFFF7A30, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(1000.0f, 318.0f, 0xFFFF7A30, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(240.0f, 328.0f, 0xFFFF9A3A, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 18, 300.0f, 150.0f, 470.0f, 330.0f, 0xFFFFC060, 0xFFFF6A20, 1.1f, 3.5f, false, 1.0f, P.FUNDO),
                em(TipoParticula.BRASA, 30, 20.0f, 100.0f, 1000.0f, 380.0f, 0xFFFFB050, 0xFFFF5A20, 1.1f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFFF9A50, 0xFFFF9A50, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 500.0f, 330.0f, 80.0f, 10.0f, 0xFFFFF1E0, 0xFFFFF1E0, 6, 0.2f, 6, 4.8f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 850.0f, 340.0f, 70.0f, 10.0f, 0xFFFFE0C0, 0xFFFFE0C0, 5, 0.2f, 8, 4.2f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 20.0f, 120.0f, 984.0f, 260.0f, 0xFFFF8A3A, 0xFFFFD890, 22, 0.7f, 3, 7.0f, false, true),
            ),
)

private fun dragao_gelo_trabalho(): CenarioDef = def(
    "dragao_gelo", Ambiente.TRABALHO, "trabalho", 0xFF0C2456L, 0xFF4A6A9AL, 0xFF9FE8FFL, 0xFF0A1C40L,
    listOf(0xFF4A6A9AL, 0xFF8AB8E8L, 0xFF9CC4E8L, 0xFF5A6A8AL, 0xFF7A9AC0L, 0xFFCFEAFFL, 0xFFCFEAFFL, 0xFF6FD8FFL),
    listOf(
                lz(230.0f, 200.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(466.0f, 200.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(702.0f, 200.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(238.3f, 123.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(46.0f, 298.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(190.0f, 322.0f, 48.0f, 0xFF6FD8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(380.0f, 324.0f, 39.6f, 0xFF6FD8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 318.0f, 52.8f, 0xFF6FD8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 348.0f, 52.0f, 0xFF7FD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(990.0f, 356.0f, 36.0f, 0xFF7FD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(920.0f, 304.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(430.0f, 330.0f, 34.0f, 0xFF6FD8FF, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(700.0f, 365.0f, 24.0f, 0xFF9FE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(230.0f, 200.0f, 0xFF6FD8FF, 0.5f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(466.0f, 200.0f, 0xFF6FD8FF, 0.5f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(702.0f, 200.0f, 0xFF6FD8FF, 0.5f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(46.0f, 298.0f, 0xFF6FD8FF, 0.6f, 234.0f, 20.0f, 0.6f, false, P.MEIO),
                fl(190.0f, 322.0f, 0xFF6FD8FF, 0.6f, 264.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(380.0f, 324.0f, 0xFF6FD8FF, 0.8f, 217.8f, 30.0f, 0.3f, false, P.MEIO),
                fl(560.0f, 318.0f, 0xFF6FD8FF, 0.8f, 290.4f, 30.0f, 0.3f, false, P.MEIO),
                fl(880.0f, 348.0f, 0xFF7FD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(990.0f, 356.0f, 0xFF7FD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(920.0f, 304.0f, 0xFF6FD8FF, 0.6f, 234.0f, 20.0f, 0.6f, false, P.MEIO),
                fl(430.0f, 330.0f, 0xFF6FD8FF, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.RUNA, 22, 40.0f, 120.0f, 984.0f, 372.0f, 0xFF6FD8FF, 0xFFE8F6FF, 7.0f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 70, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFDFF0FF, 0xFFDFF0FF, 1.4f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 14, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFBFE8FF, 0xFFBFE8FF, 4.0f, 8.0f, true, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 1024.0f, 420.0f, 0xFFFFFFFF, 0xFFBFE8FF, 26, 0.6f, 3, 9.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 220.0f, 0xFFDFF0FF, 0xFFFFFFFF, 26, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFC0F0FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_gelo_lazer(): CenarioDef = def(
    "dragao_gelo", Ambiente.LAZER, "lazer", 0xFF0C2456L, 0xFFBFE0F8L, 0xFFBFE8FFL, 0xFF0A1C40L,
    listOf(0xFF4A6A9AL, 0xFF8AB8E8L, 0xFF9CC4E8L, 0xFF5A6A8AL, 0xFF7A9AC0L, 0xFFCFEAFFL, 0xFFCFEAFFL, 0xFF6FD8FFL),
    listOf(
                lz(700.0f, 350.0f, 48.0f, 0xFF7FD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(480.0f, 358.0f, 32.0f, 0xFF7FD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(380.0f, 368.0f, 46.0f, 0xFF6FD8FF, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(880.0f, 356.0f, 32.0f, 0xFF7FD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(300.0f, 364.0f, 20.0f, 0xFF7FD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(100.0f, 328.0f, 34.0f, 0xFF6FD8FF, 0.4f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(700.0f, 350.0f, 0xFF7FD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(480.0f, 358.0f, 0xFF7FD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(380.0f, 368.0f, 0xFF6FD8FF, 0.9f, 322.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(880.0f, 356.0f, 0xFF7FD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(300.0f, 364.0f, 0xFF7FD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(100.0f, 328.0f, 0xFF6FD8FF, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 60, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFEAF6FF, 0xFFEAF6FF, 1.3f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 20, -20.0f, 40.0f, 1044.0f, 380.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.0f, 3.2f, true, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 1024.0f, 420.0f, 0xFFFFFFFF, 0xFFBFE8FF, 34, 0.8f, 2, 8.0f, false, false),
                vv(TipoVivo.NEVE, P.FUNDO, 0.0f, 0.0f, 768.0f, 360.0f, 0xFFEAF6FF, 0xFFFFFFFF, 22, 0.5f, 4, 10.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 230.0f, 0xFFDFF0FF, 0xFFFFFFFF, 40, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 60.0f, 20.0f, 240.0f, 110.0f, 0xFFCFF0FF, 0xFFCFF0FF, 1, 0.9f, 7, 12.0f, false, false),
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 320.0f, 320.0f, 0xFFFFFFFF, 0xFFBFE8FF, 10, 0.7f, 8, 6.0f, true, false),
            ),
)

private fun dragao_gelo_casa(): CenarioDef = def(
    "dragao_gelo", Ambiente.CASA, "casa", 0xFF0C2456L, 0xFF4A6A9AL, 0xFF7FE0FFL, 0xFF0A1C40L,
    listOf(0xFF4A6A9AL, 0xFF8AB8E8L, 0xFF9CC4E8L, 0xFF5A6A8AL, 0xFF7A9AC0L, 0xFFCFEAFFL, 0xFFCFEAFFL, 0xFF6FD8FFL),
    listOf(
                lz(330.0f, 287.2f, 180.5f, 0xFF6FD8FF, 0.5f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(495.0f, 200.0f, 34.2f, 0xFF6FD8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(175.0f, 200.0f, 34.2f, 0xFF6FD8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(165.0f, 118.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(680.0f, 348.0f, 52.0f, 0xFF7FD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 312.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(951.0f, 303.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(960.0f, 299.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(969.0f, 303.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(770.0f, 360.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(580.0f, 332.0f, 34.0f, 0xFF6FD8FF, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(330.0f, 287.2f, 0xFF6FD8FF, 0.9f, 608.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(495.0f, 200.0f, 0xFF6FD8FF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(175.0f, 200.0f, 0xFF6FD8FF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(680.0f, 348.0f, 0xFF7FD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(760.0f, 312.0f, 0xFF6FD8FF, 0.6f, 234.0f, 20.0f, 0.6f, false, P.MEIO),
                fl(960.0f, 304.0f, 0xFF7FE0FF, 0.5f, 220.0f, 40.0f, 0.5f, false, P.MEIO),
                fl(580.0f, 332.0f, 0xFF6FD8FF, 0.2f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 50, 8.0f, 80.0f, 1016.0f, 380.0f, 0xFFBFF0FF, 0xFFBFF0FF, 1.3f, 4.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 12, 270.0f, 190.0f, 400.0f, 330.0f, 0xFF9FE8FF, 0xFF6FD8FF, 1.1f, 3.5f, false, 1.0f, P.FUNDO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFBFE8FF, 0xFFBFE8FF, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 640.0f, 290.0f, 140.0f, 80.0f, 0xFF6FD8FF, 0xFFE8FBFF, 6, 0.9f, 4, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.FUNDO, 260.0f, 220.0f, 140.0f, 120.0f, 0xFF9FE8FF, 0xFFE8FBFF, 14, 0.8f, 2, 5.0f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFC0F0FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_gelo_comer(): CenarioDef = def(
    "dragao_gelo", Ambiente.COMER, "comer", 0xFF0C2456L, 0xFF4A6A9AL, 0xFF9FE8FFL, 0xFF0A1C40L,
    listOf(0xFF4A6A9AL, 0xFF8AB8E8L, 0xFF9CC4E8L, 0xFF5A6A8AL, 0xFF7A9AC0L, 0xFFCFEAFFL, 0xFFCFEAFFL, 0xFF6FD8FFL),
    listOf(
                lz(384.0f, 283.8f, 190.0f, 0xFF6FD8FF, 0.5f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(210.0f, 190.0f, 34.2f, 0xFF6FD8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(560.0f, 190.0f, 34.2f, 0xFF6FD8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(224.4f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(237.2f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(250.0f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(262.8f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(275.6f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(494.4f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(507.2f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(520.0f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(532.8f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(545.6f, 27.0f, 20.0f, 0xFF9FE8FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(578.3f, 188.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(451.0f, 291.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(460.0f, 287.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(469.0f, 291.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(571.0f, 291.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(580.0f, 287.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(589.0f, 291.0f, 24.0f, 0xFF7FE0FF, 0.3f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(40.0f, 308.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(1000.0f, 308.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(700.0f, 328.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(240.0f, 332.0f, 34.0f, 0xFF6FD8FF, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(384.0f, 283.8f, 0xFF6FD8FF, 0.9f, 640.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(210.0f, 190.0f, 0xFF6FD8FF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(560.0f, 190.0f, 0xFF6FD8FF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(460.0f, 292.0f, 0xFF7FE0FF, 0.5f, 220.0f, 40.0f, 0.5f, false, P.MEIO),
                fl(580.0f, 292.0f, 0xFF7FE0FF, 0.5f, 220.0f, 40.0f, 0.5f, false, P.MEIO),
                fl(40.0f, 308.0f, 0xFF6FD8FF, 0.6f, 234.0f, 20.0f, 0.6f, false, P.MEIO),
                fl(1000.0f, 308.0f, 0xFF6FD8FF, 0.6f, 234.0f, 20.0f, 0.6f, false, P.MEIO),
                fl(240.0f, 332.0f, 0xFF6FD8FF, 0.2f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 16, 290.0f, 140.0f, 480.0f, 330.0f, 0xFF9FE8FF, 0xFF6FD8FF, 1.1f, 3.5f, false, 1.0f, P.FUNDO),
                em(TipoParticula.BRILHO, 40, 0.0f, 100.0f, 1024.0f, 380.0f, 0xFFBFF0FF, 0xFFBFF0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFBFE8FF, 0xFFBFE8FF, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 460.0f, 330.0f, 60.0f, 8.0f, 0xFFE8F6FF, 0xFFE8F6FF, 5, 0.2f, 6, 4.8f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 580.0f, 330.0f, 60.0f, 8.0f, 0xFFE8F6FF, 0xFFE8F6FF, 5, 0.2f, 7, 4.4f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFC0F0FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_safira_trabalho(): CenarioDef = def(
    "dragao_safira", Ambiente.TRABALHO, "trabalho", 0xFF0E2A78L, 0xFF7AA8F0L, 0xFFFFE8A0L, 0xFF0A1A50L,
    listOf(0xFF2A4AA0L, 0xFF6A8AE0L, 0xFF8AAAF0L, 0xFF3A3A7AL, 0xFFD8B04AL, 0xFFD8B04AL, 0xFFCFE0FFL, 0xFFFFE8A0L),
    listOf(
                lz(502.5f, 193.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(270.0f, 326.0f, 44.0f, 0xFFFFE8A0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 316.0f, 52.8f, 0xFF7AA8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(820.0f, 322.0f, 48.0f, 0xFF7AA8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(91.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(100.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(109.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(941.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(950.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(959.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(440.0f, 332.0f, 34.0f, 0xFFFFE8A0, 0.4f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(270.0f, 326.0f, 0xFFFFE8A0, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(700.0f, 316.0f, 0xFF7AA8FF, 0.8f, 290.4f, 30.0f, 0.3f, false, P.MEIO),
                fl(820.0f, 322.0f, 0xFF7AA8FF, 0.6f, 264.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(100.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(950.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(440.0f, 332.0f, 0xFFFFE8A0, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 50, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.5f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFCFE0FF, 0xFFCFE0FF, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 330.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.8f, 5, 40.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 120.0f, 50.0f, 60.0f, 290.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFA0C8FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_safira_casa(): CenarioDef = def(
    "dragao_safira", Ambiente.CASA, "casa", 0xFF0E2A78L, 0xFF7AA8F0L, 0xFFFFE8A0L, 0xFF0A1A50L,
    listOf(0xFF2A4AA0L, 0xFF6A8AE0L, 0xFF8AAAF0L, 0xFF3A3A7AL, 0xFFD8B04AL, 0xFFD8B04AL, 0xFFCFE0FFL, 0xFFFFE8A0L),
    listOf(
                lz(534.4f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(547.2f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(560.0f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(572.8f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(585.6f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(466.2f, 138.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(215.0f, 130.0f, 120.0f, 0xFFCFE0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(660.0f, 316.0f, 44.0f, 0xFF7AA8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 312.0f, 54.4f, 0xFF7AA8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(911.0f, 292.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(920.0f, 288.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(929.0f, 292.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(740.0f, 332.0f, 34.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(190.0f, 330.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(215.0f, 130.0f, 0xFFCFE0FF, 0.4f, 660.0f, 60.0f, 0.4f, true, P.FUNDO),
                fl(660.0f, 316.0f, 0xFF7AA8FF, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(800.0f, 312.0f, 0xFF7AA8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(920.0f, 296.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(740.0f, 332.0f, 0xFFFFE8A0, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.4f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 330.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.8f, 6, 40.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 760.0f, 230.0f, 80.0f, 100.0f, 0xFF7AA8FF, 0xFFFFFFFF, 5, 1.0f, 4, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFA0C8FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_safira_comer(): CenarioDef = def(
    "dragao_safira", Ambiente.COMER, "comer", 0xFF0E2A78L, 0xFF7AA8F0L, 0xFFFFE8A0L, 0xFF0A1A50L,
    listOf(0xFF2A4AA0L, 0xFF6A8AE0L, 0xFF8AAAF0L, 0xFF3A3A7AL, 0xFFD8B04AL, 0xFFD8B04AL, 0xFFCFE0FFL, 0xFFFFE8A0L),
    listOf(
                lz(224.4f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(237.2f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(250.0f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(262.8f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(275.6f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(494.4f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(507.2f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(520.0f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(532.8f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(545.6f, 23.0f, 20.0f, 0xFFFFE8A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(734.3f, 238.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(511.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(520.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(529.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(351.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(360.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(369.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(671.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(680.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(689.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(900.0f, 316.0f, 44.0f, 0xFF7AA8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(520.0f, 290.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(360.0f, 290.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(680.0f, 290.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(900.0f, 316.0f, 0xFF7AA8FF, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.4f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 330.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.8f, 7, 40.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 330.0f, 70.0f, 10.0f, 0xFFFFFFFF, 0xFFFFFFFF, 5, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFA0C8FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_safira_lazer(): CenarioDef = def(
    "dragao_safira", Ambiente.LAZER, "lazer", 0xFF0E2A78L, 0xFF7AA8F0L, 0xFFFFE8A0L, 0xFF0A1A50L,
    listOf(0xFF2A4AA0L, 0xFF6A8AE0L, 0xFF8AAAF0L, 0xFF3A3A7AL, 0xFFD8B04AL, 0xFFD8B04AL, 0xFFCFE0FFL, 0xFFFFE8A0L),
    listOf(
                lz(384.0f, 100.0f, 80.0f, 0xFFFFF0B0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(101.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(110.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(119.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(921.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(930.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(939.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(320.0f, 362.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(700.0f, 362.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(384.0f, 100.0f, 0xFFFFF0B0, 0.3f, 440.0f, 40.0f, 0.4f, false, P.FUNDO),
                fl(110.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(930.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 50, 0.0f, 40.0f, 1024.0f, 380.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.5f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 14, 24.0f, 150.0f, 1000.0f, 380.0f, 0xFFFFF0B0, 0xFFCFE0FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.NUVEM, 6, -60.0f, 380.0f, 1100.0f, 440.0f, 0xFFFFFFFF, 0xFFCFE0FF, 1.0f, 26.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 300.0f, 512.0f, 120.0f, 0xFFFFFFFF, 0xFFFFFFFF, 5, 0.8f, 2, 35.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 100.0f, 3.0f, 120.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 160.0f, 1024.0f, 240.0f, 0xFFFFE8A0, 0xFFFFFFFF, 20, 0.7f, 5, 8.0f, false, true),
            ),
)

private fun dragao_sombrio_trabalho(): CenarioDef = def(
    "dragao_sombrio", Ambiente.TRABALHO, "trabalho", 0xFF05030EL, 0xFF363048L, 0xFFC8A0FFL, 0xFF0A0618L,
    listOf(0xFF2E2A40L, 0xFF5A5470L, 0xFF363048L, 0xFF2E2028L, 0xFF5A5870L, 0xFFA88A50L, 0xFFC8A0FFL, 0xFFA06AFFL),
    listOf(
                lz(212.0f, 200.0f, 36.0f, 0xFFA06AFF, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(468.0f, 200.0f, 36.0f, 0xFFA06AFF, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(250.0f, 326.0f, 44.0f, 0xFFC8A0FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(430.0f, 316.0f, 52.8f, 0xFFA06AFF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 348.0f, 52.0f, 0xFFA06AFF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(580.0f, 358.0f, 32.0f, 0xFFC07AFF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(681.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(690.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(699.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(148.0f, 326.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(420.0f, 330.0f, 34.0f, 0xFFA06AFF, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(740.0f, 365.0f, 24.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(212.0f, 200.0f, 0xFFA06AFF, 0.5f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(468.0f, 200.0f, 0xFFA06AFF, 0.5f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(250.0f, 326.0f, 0xFFC8A0FF, 0.4f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(430.0f, 316.0f, 0xFFA06AFF, 0.8f, 290.4f, 30.0f, 0.3f, false, P.MEIO),
                fl(520.0f, 348.0f, 0xFFA06AFF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(580.0f, 358.0f, 0xFFC07AFF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(690.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(420.0f, 330.0f, 0xFFA06AFF, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.RUNA, 22, 40.0f, 120.0f, 984.0f, 372.0f, 0xFFA06AFF, 0xFFD8C0FF, 7.0f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 50, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFD8C8FF, 0xFFD8C8FF, 1.4f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFA06AFF, 0xFFA06AFF, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 220.0f, 0xFFD8C8FF, 0xFFFFFFFF, 26, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 90.0f, 0xFF0A0618, 0xFF0A0618, 3, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 372.0f, 70.0f, 12.0f, 0xFFB8A0E0, 0xFFB8A0E0, 6, 0.2f, 6, 5.0f, false, false),
            ),
)

private fun dragao_sombrio_lazer(): CenarioDef = def(
    "dragao_sombrio", Ambiente.LAZER, "lazer", 0xFF05030EL, 0xFF4A2A6AL, 0xFFC8A0FFL, 0xFF0A0618L,
    listOf(0xFF2E2A40L, 0xFF5A5470L, 0xFF363048L, 0xFF2E2028L, 0xFF5A5870L, 0xFFA88A50L, 0xFFC8A0FFL, 0xFFA06AFFL),
    listOf(
                lz(200.0f, 342.0f, 50.0f, 0xFFA06AFF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 344.0f, 50.0f, 0xFFC07AFF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 316.0f, 34.0f, 0xFFA06AFF, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(800.0f, 362.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(215.0f, 324.0f, 34.0f, 0xFFA06AFF, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(880.0f, 324.0f, 34.0f, 0xFFA06AFF, 0.4f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(200.0f, 342.0f, 0xFFA06AFF, 0.5f, 260.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(900.0f, 344.0f, 0xFFC07AFF, 0.5f, 260.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(330.0f, 316.0f, 0xFFA06AFF, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(215.0f, 324.0f, 0xFFA06AFF, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
                fl(880.0f, 324.0f, 0xFFA06AFF, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 120.0f, 1024.0f, 380.0f, 0xFFD8C8FF, 0xFFD8C8FF, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 16, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFC07AFF, 0xFFA06AFF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.NUVEM, 6, -60.0f, 300.0f, 1100.0f, 380.0f, 0xFF6A4A8A, 0xFF3A2A5A, 1.0f, 24.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFD8C8FF, 0xFFFFFFFF, 34, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.2f, 110.0f, 0xFF0A0618, 0xFF0A0618, 4, 1.0f, 7, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 392.0f, 60.0f, 14.0f, 0xFF6A4A8A, 0xFF6A4A8A, 8, 0.2f, 3, 8.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 220.0f, 392.0f, 50.0f, 12.0f, 0xFF6A4A8A, 0xFF6A4A8A, 7, 0.2f, 4, 7.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 160.0f, 1024.0f, 220.0f, 0xFFC07AFF, 0xFFE8D8FF, 18, 0.7f, 5, 8.0f, false, true),
            ),
)

private fun dragao_sombrio_casa(): CenarioDef = def(
    "dragao_sombrio", Ambiente.CASA, "casa", 0xFF05030EL, 0xFF363048L, 0xFFC8A0FFL, 0xFF0A0618L,
    listOf(0xFF2E2A40L, 0xFF5A5470L, 0xFF363048L, 0xFF2E2028L, 0xFF5A5870L, 0xFFA88A50L, 0xFFC8A0FFL, 0xFFA06AFFL),
    listOf(
                lz(230.0f, 200.0f, 34.2f, 0xFFA06AFF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(400.0f, 200.0f, 34.2f, 0xFFA06AFF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(700.0f, 200.0f, 34.2f, 0xFFA06AFF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(673.0f, 108.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(640.0f, 302.0f, 54.4f, 0xFFA06AFF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(851.0f, 292.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(860.0f, 288.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(869.0f, 292.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(400.0f, 336.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(690.0f, 365.0f, 24.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 330.0f, 34.0f, 0xFFA06AFF, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(230.0f, 200.0f, 0xFFA06AFF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(400.0f, 200.0f, 0xFFA06AFF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(700.0f, 200.0f, 0xFFA06AFF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(640.0f, 302.0f, 0xFFA06AFF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(860.0f, 296.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(470.0f, 330.0f, 0xFFA06AFF, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 8.0f, 80.0f, 1016.0f, 380.0f, 0xFFD8C8FF, 0xFFD8C8FF, 1.3f, 4.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 14, 24.0f, 150.0f, 1000.0f, 380.0f, 0xFFC07AFF, 0xFFA06AFF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 600.0f, 240.0f, 120.0f, 100.0f, 0xFFA06AFF, 0xFFE8D8FF, 6, 1.0f, 4, 4.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 280.0f, 240.0f, 120.0f, 100.0f, 0xFFA06AFF, 0xFFE8D8FF, 6, 1.0f, 5, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFB080FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_sombrio_comer(): CenarioDef = def(
    "dragao_sombrio", Ambiente.COMER, "comer", 0xFF05030EL, 0xFF363048L, 0xFFC8A0FFL, 0xFF0A0618L,
    listOf(0xFF2E2A40L, 0xFF5A5470L, 0xFF363048L, 0xFF2E2028L, 0xFF5A5870L, 0xFFA88A50L, 0xFFC8A0FFL, 0xFFA06AFFL),
    listOf(
                lz(384.0f, 287.2f, 190.0f, 0xFFA06AFF, 0.5f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(224.4f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(237.2f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(250.0f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(262.8f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(275.6f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(494.4f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(507.2f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(520.0f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(532.8f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(545.6f, 23.0f, 20.0f, 0xFFC8A0FF, 0.3f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(688.3f, 228.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(511.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(520.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(529.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(351.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(360.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(369.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(671.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(680.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(689.0f, 286.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(160.0f, 348.0f, 44.0f, 0xFFA06AFF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(240.0f, 330.0f, 34.0f, 0xFFA06AFF, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(384.0f, 287.2f, 0xFFA06AFF, 0.9f, 640.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(520.0f, 290.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(360.0f, 290.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(680.0f, 290.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(160.0f, 348.0f, 0xFFA06AFF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(240.0f, 330.0f, 0xFFA06AFF, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 14, 290.0f, 140.0f, 480.0f, 330.0f, 0xFFC07AFF, 0xFFA06AFF, 1.1f, 3.5f, false, 1.0f, P.FUNDO),
                em(TipoParticula.BRILHO, 40, 0.0f, 100.0f, 1024.0f, 380.0f, 0xFFD8C8FF, 0xFFD8C8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFA06AFF, 0xFFA06AFF, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 330.0f, 70.0f, 10.0f, 0xFFB8A0E0, 0xFFB8A0E0, 6, 0.2f, 6, 4.8f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 140.0f, 280.0f, 60.0f, 80.0f, 0xFFA06AFF, 0xFFE8D8FF, 4, 1.0f, 4, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFB080FF, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_tesouro_trabalho(): CenarioDef = def(
    "dragao_tesouro", Ambiente.TRABALHO, "trabalho", 0xFF2A1A10L, 0xFF6A3C1AL, 0xFFFFC050L, 0xFF140A04L,
    listOf(0xFF4A3A3AL, 0xFF8A6A4AL, 0xFF5A4030L, 0xFF5A3A22L, 0xFF6A6A7AL, 0xFFE0B050L, 0xFFFFD070L, 0xFFFFB040L),
    listOf(
                lz(230.0f, 170.0f, 37.8f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(500.0f, 170.0f, 37.8f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(130.0f, 322.0f, 71.5f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 183.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 322.0f, 71.5f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 183.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(668.0f, 322.0f, 71.5f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(668.0f, 183.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(850.0f, 354.4f, 39.6f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(340.0f, 308.0f, 34.0f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(690.0f, 318.0f, 34.0f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(990.0f, 330.0f, 34.0f, 0xFFFFC070, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(230.0f, 170.0f, 0xFFFFB040, 0.5f, 273.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(500.0f, 170.0f, 0xFFFFB040, 0.5f, 273.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(130.0f, 322.0f, 0xFFFFC050, 0.5f, 234.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(400.0f, 322.0f, 0xFFFFC050, 0.5f, 234.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(668.0f, 322.0f, 0xFFFFC050, 0.5f, 234.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(340.0f, 308.0f, 0xFFFFB040, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(690.0f, 318.0f, 0xFFFFB040, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(990.0f, 330.0f, 0xFFFFC070, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 60, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFD890, 0xFFFFD890, 1.3f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRASA, 14, 330.0f, 280.0f, 350.0f, 330.0f, 0xFFFFB050, 0xFFFF8A20, 1.0f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFFFC070, 0xFFFFC070, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 40.0f, 280.0f, 980.0f, 100.0f, 0xFFFFD070, 0xFFFFF4C0, 16, 1.0f, 3, 3.5f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 60.0f, 280.0f, 640.0f, 60.0f, 0xFFFFD070, 0xFFFFF4C0, 8, 0.9f, 5, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFD060, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_tesouro_lazer(): CenarioDef = def(
    "dragao_tesouro", Ambiente.LAZER, "lazer", 0xFF2A1A10L, 0xFFC8802AL, 0xFFFFC050L, 0xFF140A04L,
    listOf(0xFF4A3A3AL, 0xFF8A6A4AL, 0xFF5A4030L, 0xFF5A3A22L, 0xFF6A6A7AL, 0xFFE0B050L, 0xFFFFD070L, 0xFFFFB040L),
    listOf(
                lz(384.0f, 185.0f, 96.0f, 0xFFFFB040, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(100.0f, 286.0f, 121.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 276.0f, 143.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(60.0f, 315.0f, 82.5f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 310.0f, 88.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(230.0f, 200.0f, 36.0f, 0xFFFFC070, 0.4f, TipoLuz.CHAMA, P.FUNDO),
                lz(560.0f, 200.0f, 36.0f, 0xFFFFC070, 0.4f, TipoLuz.CHAMA, P.FUNDO),
                lz(240.0f, 333.0f, 110.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 323.0f, 132.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 355.8f, 36.0f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 365.0f, 24.0f, 0xFFFF6A8A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(905.0f, 365.0f, 24.0f, 0xFF7AD8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 330.0f, 34.0f, 0xFFFFC070, 0.4f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(384.0f, 185.0f, 0xFFFFC050, 0.6f, 320.0f, 60.0f, 0.3f, false, P.FUNDO),
                fl(100.0f, 286.0f, 0xFFFFC050, 0.5f, 396.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(560.0f, 276.0f, 0xFFFFC050, 0.5f, 468.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(60.0f, 315.0f, 0xFFFFC050, 0.5f, 270.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(640.0f, 310.0f, 0xFFFFC050, 0.5f, 288.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(230.0f, 200.0f, 0xFFFFC070, 0.3f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(560.0f, 200.0f, 0xFFFFC070, 0.3f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(240.0f, 333.0f, 0xFFFFC050, 0.5f, 360.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(800.0f, 323.0f, 0xFFFFC050, 0.5f, 432.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(600.0f, 330.0f, 0xFFFFC070, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 70, 0.0f, 80.0f, 1024.0f, 390.0f, 0xFFFFD890, 0xFFFFD890, 1.3f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 16, 24.0f, 150.0f, 1000.0f, 380.0f, 0xFFFFD070, 0xFFFFB040, 1.3f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 40.0f, 230.0f, 980.0f, 150.0f, 0xFFFFD070, 0xFFFFF4C0, 24, 1.0f, 3, 3.5f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 384.0f, 330.0f, 40.0f, 14.0f, 0xFFFFD890, 0xFFFFD890, 6, 0.2f, 2, 4.0f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 140.0f, 1024.0f, 240.0f, 0xFFFFD070, 0xFFFFF4C0, 20, 0.7f, 6, 8.0f, false, true),
            ),
)

private fun dragao_tesouro_casa(): CenarioDef = def(
    "dragao_tesouro", Ambiente.CASA, "casa", 0xFF2A1A10L, 0xFF6A3C1AL, 0xFFFFC050L, 0xFF140A04L,
    listOf(0xFF4A3A3AL, 0xFF8A6A4AL, 0xFF5A4030L, 0xFF5A3A22L, 0xFF6A6A7AL, 0xFFE0B050L, 0xFFFFD070L, 0xFFFFB040L),
    listOf(
                lz(384.0f, 273.0f, 83.2f, 0xFFFFB040, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(180.0f, 190.0f, 37.8f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(590.0f, 190.0f, 37.8f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(90.0f, 318.0f, 82.5f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(680.0f, 316.0f, 88.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(140.0f, 183.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(638.8f, 188.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(200.0f, 343.0f, 154.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(850.0f, 343.0f, 121.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 354.4f, 39.6f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(340.0f, 308.0f, 34.0f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(770.0f, 314.0f, 34.0f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(760.0f, 360.0f, 22.0f, 0xFFFFB050, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(384.0f, 273.0f, 0xFFFFC050, 0.7f, 384.0f, 70.0f, 0.2f, false, P.FUNDO),
                fl(180.0f, 190.0f, 0xFFFFB040, 0.5f, 273.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(590.0f, 190.0f, 0xFFFFB040, 0.5f, 273.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(90.0f, 318.0f, 0xFFFFC050, 0.5f, 270.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(680.0f, 316.0f, 0xFFFFC050, 0.5f, 288.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(200.0f, 343.0f, 0xFFFFC050, 0.5f, 504.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(850.0f, 343.0f, 0xFFFFC050, 0.5f, 396.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(340.0f, 308.0f, 0xFFFFB040, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(770.0f, 314.0f, 0xFFFFB040, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 60, 0.0f, 80.0f, 1024.0f, 380.0f, 0xFFFFD890, 0xFFFFD890, 1.3f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRASA, 14, 330.0f, 280.0f, 350.0f, 330.0f, 0xFFFFB050, 0xFFFF8A20, 1.0f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFFFC070, 0xFFFFC070, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 40.0f, 280.0f, 980.0f, 100.0f, 0xFFFFD070, 0xFFFFF4C0, 18, 1.0f, 4, 3.5f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 384.0f, 80.0f, 70.0f, 250.0f, 0xFFFFD070, 0xFFFFF4C0, 10, 0.7f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFD060, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun dragao_tesouro_comer(): CenarioDef = def(
    "dragao_tesouro", Ambiente.COMER, "comer", 0xFF2A1A10L, 0xFF6A3C1AL, 0xFFFFB050L, 0xFF140A04L,
    listOf(0xFF4A3A3AL, 0xFF8A6A4AL, 0xFF5A4030L, 0xFF5A3A22L, 0xFF6A6A7AL, 0xFFE0B050L, 0xFFFFD070L, 0xFFFFB040L),
    listOf(
                lz(384.0f, 287.2f, 190.0f, 0xFFFF9030, 0.5f, TipoLuz.BRASA, P.FUNDO),
                lz(140.0f, 190.0f, 37.8f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(640.0f, 190.0f, 37.8f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(224.4f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(237.2f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(250.0f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(262.8f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(275.6f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(494.4f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(507.2f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(520.0f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(532.8f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(545.6f, 23.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(140.0f, 338.0f, 121.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(910.0f, 338.0f, 121.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(351.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(360.0f, 278.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(369.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(671.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(680.0f, 278.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(689.0f, 282.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(250.0f, 355.8f, 36.0f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(50.0f, 310.0f, 34.0f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(1000.0f, 310.0f, 34.0f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(260.0f, 330.0f, 34.0f, 0xFFFFC070, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(384.0f, 287.2f, 0xFFFF9030, 0.9f, 640.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(140.0f, 190.0f, 0xFFFFB040, 0.5f, 273.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(640.0f, 190.0f, 0xFFFFB040, 0.5f, 273.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(140.0f, 338.0f, 0xFFFFC050, 0.5f, 396.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(910.0f, 338.0f, 0xFFFFC050, 0.5f, 396.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(360.0f, 286.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(680.0f, 286.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(50.0f, 310.0f, 0xFFFFB040, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(1000.0f, 310.0f, 0xFFFFB040, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(260.0f, 330.0f, 0xFFFFC070, 0.3f, 200.0f, 40.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 18, 300.0f, 150.0f, 470.0f, 330.0f, 0xFFFFC060, 0xFFFF6A20, 1.1f, 3.5f, false, 1.0f, P.FUNDO),
                em(TipoParticula.BRILHO, 50, 0.0f, 80.0f, 1024.0f, 380.0f, 0xFFFFD890, 0xFFFFD890, 1.3f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 12, 0.0f, 150.0f, 1024.0f, 448.0f, 0xFFFFC070, 0xFFFFC070, 4.0f, 8.0f, true, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 330.0f, 70.0f, 10.0f, 0xFFFFF4E4, 0xFFFFF4E4, 6, 0.2f, 6, 4.8f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 40.0f, 280.0f, 980.0f, 100.0f, 0xFFFFD070, 0xFFFFF4C0, 14, 1.0f, 3, 3.5f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 230.0f, 0xFFFFD060, 0xFFFFFFFF, 14, 0.6f, 31, 9.0f, false, true),
            ),
)

private fun gato_classico_trabalho(): CenarioDef = def(
    "gato_classico", Ambiente.TRABALHO, "trabalho", 0xFF78B8E8L, 0xFFF0E8C8L, 0xFFFFF0C0L, 0xFF4A2E14L,
    listOf(0xFFD8B890L, 0xFFF0DCB8L, 0xFFB08050L, 0xFF8A5A30L, 0xFFA8A098L, 0xFFE8B040L, 0xFFFFF0C0L, 0xFFFFD890L),
    listOf(
                lz(380.0f, 56.0f, 150.0f, 0xFFFFF4C8, 0.7f, TipoLuz.PULSO, P.LONGE),
                lz(210.0f, 158.0f, 240.0f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(820.0f, 328.0f, 40.0f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(850.0f, 310.0f, 28.8f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 56.0f, 0xFFFFF4C8, 0.7f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(210.0f, 158.0f, 0xFFFFF0C0, 0.5f, 380.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(820.0f, 328.0f, 0xFFFFF0C0, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(850.0f, 310.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 150.0f, 40.0f, 120.0f, 300.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 80.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.7f, 3, 40.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 260.0f, 60.0f, 90.0f, 280.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 120.0f, 400.0f, 240.0f, 0xFFFFF0B0, 0xFFFFF0B0, 8, 0.6f, 5, 10.0f, false, true),
            ),
)

private fun gato_classico_lazer(): CenarioDef = def(
    "gato_classico", Ambiente.LAZER, "lazer", 0xFF78B8E8L, 0xFFF0E8C8L, 0xFFFFF0C0L, 0xFF2A4A20L,
    listOf(0xFFD8B890L, 0xFFF0DCB8L, 0xFFB08050L, 0xFF8A5A30L, 0xFFA8A098L, 0xFFE8B040L, 0xFFFFF0C0L, 0xFFFFD890L),
    listOf(
                lz(380.0f, 56.0f, 150.0f, 0xFFFFF4C8, 0.7f, TipoLuz.PULSO, P.LONGE),
                lz(300.0f, 40.0f, 160.0f, 0xFFFFF0C0, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 56.0f, 0xFFFFF4C8, 0.7f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(300.0f, 40.0f, 0xFFFFF0C0, 0.6f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFF5AA040, 0xFFB8E070, 2.0f, 10.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 10, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF8AC048, 0xFFD8E870, 2.0f, 9.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 50.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.8f, 4, 35.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 110.0f, 0xFF3A4A5A, 0xFF3A4A5A, 4, 1.0f, 5, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 400.0f, 0.0f, 80.0f, 330.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 200.0f, 800.0f, 170.0f, 0xFFFFE45A, 0xFFFFE45A, 10, 0.7f, 3, 9.0f, false, true),
                vv(TipoVivo.PASSAROS, P.FUNDO, 0.0f, 40.0f, 3.0f, 120.0f, 0xFF3A4A5A, 0xFF3A4A5A, 3, 1.0f, 2, 6.0f, false, false),
            ),
)

private fun gato_classico_casa(): CenarioDef = def(
    "gato_classico", Ambiente.CASA, "casa", 0xFF78B8E8L, 0xFFF0E8C8L, 0xFFFFF0C0L, 0xFF4A2E14L,
    listOf(0xFFD8B890L, 0xFFF0DCB8L, 0xFFB08050L, 0xFF8A5A30L, 0xFFA8A098L, 0xFFE8B040L, 0xFFFFF0C0L, 0xFFFFD890L),
    listOf(
                lz(380.0f, 56.0f, 150.0f, 0xFFFFF4C8, 0.7f, TipoLuz.PULSO, P.LONGE),
                lz(565.0f, 160.0f, 190.0f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 70.0f, 38.4f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 40.0f, 50.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(960.0f, 241.0f, 70.0f, 0xFFFFE8B0, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 56.0f, 0xFFFFF4C8, 0.7f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(565.0f, 160.0f, 0xFFFFF0C0, 0.5f, 380.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(330.0f, 70.0f, 0xFFFFD890, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(400.0f, 40.0f, 0xFFFFE0A0, 0.3f, 275.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(960.0f, 241.0f, 0xFFFFE8B0, 0.5f, 385.0f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 520.0f, 60.0f, 110.0f, 290.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 5, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 270.0f, 0xFFFFF0B0, 0xFFFFF0B0, 8, 0.6f, 6, 10.0f, false, true),
                vv(TipoVivo.CHAMA, P.FUNDO, 400.0f, 50.0f, 18.0f, 26.0f, 0xFFFFE0A0, 0xFFFFC070, 1, 0.7f, 3, 6.0f, false, false),
            ),
)

private fun gato_classico_comer(): CenarioDef = def(
    "gato_classico", Ambiente.COMER, "comer", 0xFF78B8E8L, 0xFFF0E8C8L, 0xFFFFF0C0L, 0xFF4A2E14L,
    listOf(0xFFD8B890L, 0xFFF0DCB8L, 0xFFB08050L, 0xFF8A5A30L, 0xFFA8A098L, 0xFFE8B040L, 0xFFFFF0C0L, 0xFFFFD890L),
    listOf(
                lz(380.0f, 56.0f, 150.0f, 0xFFFFF4C8, 0.7f, TipoLuz.PULSO, P.LONGE),
                lz(490.0f, 140.0f, 140.0f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 60.0f, 38.4f, 0xFFFFE8A0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(250.0f, 278.6f, 34.2f, 0xFFC8803A, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 56.0f, 0xFFFFF4C8, 0.7f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(490.0f, 140.0f, 0xFFFFF0C0, 0.5f, 380.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(640.0f, 60.0f, 0xFFFFE8A0, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(250.0f, 278.6f, 0xFFC8803A, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 250.0f, 300.0f, 60.0f, 14.0f, 0xFFFFFFFF, 0xFFFFFFFF, 5, 0.2f, 6, 4.5f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 440.0f, 60.0f, 80.0f, 290.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 160.0f, 320.0f, 50.0f, 12.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.2f, 7, 4.5f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFFF0B0, 0xFFFFF0B0, 8, 0.6f, 8, 10.0f, false, true),
            ),
)

private fun gato_corvo_trabalho(): CenarioDef = def(
    "gato_corvo", Ambiente.TRABALHO, "trabalho", 0xFF10040CL, 0xFF4A1424L, 0xFFFF7A5AL, 0xFF12060CL,
    listOf(0xFF3A2630L, 0xFF5A3A44L, 0xFF4A3224L, 0xFF3A2418L, 0xFF8A8A98L, 0xFFC8A060L, 0xFFFF9A70L, 0xFFFF6A4AL),
    listOf(
                lz(330.0f, 150.0f, 130.0f, 0xFFFF6A5A, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(130.0f, 200.0f, 32.0f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 200.0f, 32.0f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 200.0f, 60.0f, 0xFFFF7A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 200.0f, 60.0f, 0xFFFF7A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 60.0f, 160.0f, 0xFFFF7A5A, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 332.6f, 30.0f, 0xFFFF9A60, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 150.0f, 0xFFFF6A5A, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(130.0f, 200.0f, 0xFFFF7A40, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(640.0f, 200.0f, 0xFFFF7A40, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(130.0f, 200.0f, 0xFFFF7A40, 0.3f, 330.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(640.0f, 200.0f, 0xFFFF7A40, 0.3f, 330.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(330.0f, 60.0f, 0xFFFF7A5A, 0.4f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(330.0f, 332.6f, 0xFFFF9A60, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFF6A4A, 0xFFFF6A4A, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFF5A2A2A, 0xFF8A3A2A, 1.8f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.5f, 120.0f, 0xFF0A0306, 0xFF0A0306, 6, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 80.0f, 512.0f, 120.0f, 0xFF3A1020, 0xFF3A1020, 3, 0.6f, 3, 45.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 250.0f, 1024.0f, 150.0f, 0xFFFF6A4A, 0xFFFF6A4A, 10, 0.6f, 3, 8.0f, false, true),
            ),
)

private fun gato_corvo_lazer(): CenarioDef = def(
    "gato_corvo", Ambiente.LAZER, "lazer", 0xFF10040CL, 0xFF4A1424L, 0xFFFF6A5AL, 0xFF12060CL,
    listOf(0xFF3A2630L, 0xFF5A3A44L, 0xFF4A3224L, 0xFF3A2418L, 0xFF8A8A98L, 0xFFC8A060L, 0xFFFF9A70L, 0xFFFF6A4AL),
    listOf(
                lz(200.0f, 120.0f, 130.0f, 0xFFFF6A5A, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(200.0f, 60.0f, 160.0f, 0xFFFF6A5A, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(400.0f, 339.2f, 30.0f, 0xFFFF9A60, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 120.0f, 0xFFFF6A5A, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(200.0f, 60.0f, 0xFFFF6A5A, 0.3f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(400.0f, 339.2f, 0xFFFF9A60, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 34, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFF6A4A, 0xFFFF6A4A, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFF9A6A, 0xFFFF6A4A, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.5f, 120.0f, 0xFF0A0306, 0xFF0A0306, 6, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 80.0f, 512.0f, 120.0f, 0xFF3A1020, 0xFF3A1020, 3, 0.6f, 3, 45.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 600.0f, 330.0f, 120.0f, 40.0f, 0xFFC8A8B8, 0xFFC8A8B8, 6, 0.2f, 4, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 250.0f, 1024.0f, 150.0f, 0xFFFF6A4A, 0xFFFF6A4A, 10, 0.6f, 4, 8.0f, false, true),
            ),
)

private fun gato_corvo_casa(): CenarioDef = def(
    "gato_corvo", Ambiente.CASA, "casa", 0xFF10040CL, 0xFF4A1424L, 0xFFFF7A40L, 0xFF12060CL,
    listOf(0xFF3A2630L, 0xFF5A3A44L, 0xFF4A3224L, 0xFF3A2418L, 0xFF8A8A98L, 0xFFC8A060L, 0xFFFF9A70L, 0xFFFF6A4AL),
    listOf(
                lz(160.0f, 54.0f, 35.2f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 54.0f, 35.2f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 190.0f, 90.0f, 0xFFFF7A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 190.0f, 90.0f, 0xFFFF7A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 348.0f, 55.0f, 0xFFFFB890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(780.0f, 378.0f, 50.0f, 0xFFFF7A40, 0.7f, TipoLuz.BRASA, P.MEIO),
                lz(780.0f, 347.2f, 30.4f, 0xFFC85A3A, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(160.0f, 54.0f, 0xFFFF7A40, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(640.0f, 54.0f, 0xFFFF7A40, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(150.0f, 190.0f, 0xFFFF7A5A, 0.4f, 495.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(610.0f, 190.0f, 0xFFFF7A5A, 0.4f, 495.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(400.0f, 348.0f, 0xFFFFB890, 0.4f, 302.5f, 40.0f, 0.1f, false, P.MEIO),
                fl(780.0f, 378.0f, 0xFFFF7A40, 0.9f, 350.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(780.0f, 347.2f, 0xFFC85A3A, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFF6A4A, 0xFFFF6A4A, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRASA, 10, 740.0f, 250.0f, 820.0f, 340.0f, 0xFFFF9A40, 0xFFFF9A40, 1.2f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.MEIO, 764.0f, 330.0f, 34.0f, 44.0f, 0xFFFF6A30, 0xFFFFD070, 1, 1.0f, 2, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 780.0f, 300.0f, 90.0f, 30.0f, 0xFF888888, 0xFF888888, 4, 0.2f, 5, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFF9A5A, 0xFFFF9A5A, 8, 0.6f, 5, 9.0f, false, true),
            ),
)

private fun gato_corvo_comer(): CenarioDef = def(
    "gato_corvo", Ambiente.COMER, "comer", 0xFF10040CL, 0xFF4A1424L, 0xFFFF8A50L, 0xFF12060CL,
    listOf(0xFF3A2630L, 0xFF5A3A44L, 0xFF4A3224L, 0xFF3A2418L, 0xFF8A8A98L, 0xFFC8A060L, 0xFFFF9A70L, 0xFFFF6A4AL),
    listOf(
                lz(400.0f, 130.0f, 110.0f, 0xFFFF6A5A, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(110.0f, 114.0f, 38.4f, 0xFFFF6A3A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 90.0f, 38.4f, 0xFFFF6A3A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(550.0f, 102.0f, 38.4f, 0xFFFF6A3A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 102.0f, 38.4f, 0xFFFF6A3A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 60.0f, 160.0f, 0xFFFF7A5A, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 303.8f, 26.6f, 0xFFE8B070, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 130.0f, 0xFFFF6A5A, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(110.0f, 114.0f, 0xFFFF6A3A, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 90.0f, 0xFFFF6A3A, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(550.0f, 102.0f, 0xFFFF6A3A, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 102.0f, 0xFFFF6A3A, 0.3f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 60.0f, 0xFFFF7A5A, 0.3f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(330.0f, 303.8f, 0xFFE8B070, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFF6A4A, 0xFFFF6A4A, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 6, 300.0f, 280.0f, 360.0f, 340.0f, 0xFFFFB060, 0xFFFFB060, 1.2f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.5f, 120.0f, 0xFF0A0306, 0xFF0A0306, 6, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 330.0f, 320.0f, 80.0f, 18.0f, 0xFFF0F0F0, 0xFFF0F0F0, 6, 0.2f, 6, 4.5f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 250.0f, 1024.0f, 150.0f, 0xFFFF6A4A, 0xFFFF6A4A, 8, 0.6f, 6, 8.0f, false, true),
            ),
)

private fun gato_cosmico_trabalho(): CenarioDef = def(
    "gato_cosmico", Ambiente.TRABALHO, "trabalho", 0xFF06031CL, 0xFF3A2A7AL, 0xFFCFC0FFL, 0xFF0E0A2AL,
    listOf(0xFF2A2A5AL, 0xFF5A5A9AL, 0xFF34346AL, 0xFF4A3A6AL, 0xFF9A9AD0L, 0xFFFFD878L, 0xFFCFC0FFL, 0xFF9FE8FFL),
    listOf(
                lz(360.0f, 150.0f, 140.0f, 0xFFCFC0FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(230.0f, 335.0f, 50.0f, 0xFF9FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 335.0f, 50.0f, 0xFF9FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(1000.0f, 363.0f, 28.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(190.0f, 320.0f, 52.0f, 0xFF9FE8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(790.0f, 328.0f, 40.0f, 0xFFCFC0FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(830.0f, 328.0f, 35.2f, 0xFF9FE8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(930.0f, 300.0f, 64.6f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(360.0f, 150.0f, 0xFFCFC0FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(230.0f, 335.0f, 0xFF9FE8FF, 0.3f, 275.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(640.0f, 335.0f, 0xFF9FE8FF, 0.3f, 275.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(190.0f, 320.0f, 0xFF9FE8FF, 0.6f, 286.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(790.0f, 328.0f, 0xFFCFC0FF, 0.4f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(830.0f, 328.0f, 0xFF9FE8FF, 0.8f, 193.6f, 30.0f, 0.3f, false, P.MEIO),
                fl(930.0f, 300.0f, 0xFFFFD070, 0.6f, 355.3f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.RUNA, 12, 380.0f, 330.0f, 650.0f, 392.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1.4f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFCFC0FF, 0xFFCFC0FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 60.0f, 40.0f, 220.0f, 90.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1, 0.9f, 2, 9.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 300.0f, 20.0f, 200.0f, 80.0f, 0xFFFFD8FF, 0xFFFFD8FF, 1, 0.9f, 7, 11.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFFCFC0FF, 0xFFCFC0FF, 8, 0.7f, 3, 9.0f, false, true),
            ),
)

private fun gato_cosmico_lazer(): CenarioDef = def(
    "gato_cosmico", Ambiente.LAZER, "lazer", 0xFF06031CL, 0xFF3A2A7AL, 0xFFCFC0FFL, 0xFF0E0A2AL,
    listOf(0xFF2A2A5AL, 0xFF5A5A9AL, 0xFF34346AL, 0xFF4A3A6AL, 0xFF9A9AD0L, 0xFFFFD878L, 0xFFCFC0FFL, 0xFF9FE8FFL),
    listOf(
                lz(160.0f, 120.0f, 140.0f, 0xFFCFC0FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(440.0f, 334.0f, 50.0f, 0xFFCFC0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 334.0f, 50.0f, 0xFFCFC0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(40.0f, 363.0f, 28.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(1000.0f, 364.0f, 28.0f, 0xFF9FE8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(280.0f, 256.0f, 60.0f, 0xFF9FE8FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 232.0f, 51.2f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(160.0f, 120.0f, 0xFFCFC0FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(440.0f, 334.0f, 0xFFCFC0FF, 0.3f, 275.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(620.0f, 334.0f, 0xFFCFC0FF, 0.3f, 275.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(280.0f, 256.0f, 0xFF9FE8FF, 0.5f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(520.0f, 232.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFCFC0FF, 0xFFCFC0FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFF9FE8FF, 0xFFFFD8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 200.0f, 30.0f, 240.0f, 110.0f, 0xFFFFD8FF, 0xFFFFD8FF, 1, 0.9f, 4, 7.0f, false, false),
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 110.0f, 768.0f, 70.0f, 0xFF6A5AB0, 0xFF6A5AB0, 3, 0.3f, 5, 50.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFF9FE8FF, 0xFF9FE8FF, 8, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun gato_cosmico_casa(): CenarioDef = def(
    "gato_cosmico", Ambiente.CASA, "casa", 0xFF06031CL, 0xFF3A2A7AL, 0xFFCFC0FFL, 0xFF0E0A2AL,
    listOf(0xFF2A2A5AL, 0xFF5A5A9AL, 0xFF34346AL, 0xFF4A3A6AL, 0xFF9A9AD0L, 0xFFFFD878L, 0xFFCFC0FFL, 0xFF9FE8FFL),
    listOf(
                lz(160.0f, 80.0f, 32.0f, 0xFFCFC0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 70.0f, 32.0f, 0xFF9FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 170.0f, 120.0f, 0xFFCFC0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 364.0f, 28.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 296.0f, 71.4f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 324.0f, 44.0f, 0xFFFF9AD8, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(160.0f, 80.0f, 0xFFCFC0FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(620.0f, 70.0f, 0xFF9FE8FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(384.0f, 170.0f, 0xFFCFC0FF, 0.4f, 660.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(560.0f, 296.0f, 0xFFFFD070, 0.6f, 392.7f, 30.0f, 0.3f, false, P.MEIO),
                fl(800.0f, 324.0f, 0xFFFF9AD8, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFCFC0FF, 0xFFCFC0FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 8, 400.0f, 300.0f, 700.0f, 380.0f, 0xFFFF9AD8, 0xFFFF9AD8, 1.2f, 8.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 300.0f, 90.0f, 170.0f, 170.0f, 0xFFFFFFFF, 0xFFFFFFFF, 18, 0.9f, 6, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFCFC0FF, 0xFFCFC0FF, 8, 0.7f, 5, 9.0f, false, true),
            ),
)

private fun gato_cosmico_comer(): CenarioDef = def(
    "gato_cosmico", Ambiente.COMER, "comer", 0xFF06031CL, 0xFF3A2A7AL, 0xFFFFD890L, 0xFF0E0A2AL,
    listOf(0xFF2A2A5AL, 0xFF5A5A9AL, 0xFF34346AL, 0xFF4A3A6AL, 0xFF9A9AD0L, 0xFFFFD878L, 0xFFCFC0FFL, 0xFF9FE8FFL),
    listOf(
                lz(400.0f, 140.0f, 120.0f, 0xFFCFC0FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(200.0f, 70.0f, 35.2f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(540.0f, 70.0f, 35.2f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 310.0f, 28.0f, 0xFFFFD878, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(920.0f, 320.0f, 44.0f, 0xFFCFC0FF, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 140.0f, 0xFFCFC0FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(200.0f, 70.0f, 0xFFFFD890, 0.4f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(540.0f, 70.0f, 0xFFFFD890, 0.4f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(920.0f, 320.0f, 0xFFCFC0FF, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFD890, 0xFFFFD890, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFD890, 0xFF9FE8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 360.0f, 330.0f, 60.0f, 10.0f, 0xFFF0F0FF, 0xFFF0F0FF, 4, 0.2f, 6, 4.8f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFFFFD890, 0xFFFFD890, 8, 0.7f, 6, 9.0f, false, true),
            ),
)

private fun gato_ghoul_trabalho(): CenarioDef = def(
    "gato_ghoul", Ambiente.TRABALHO, "trabalho", 0xFF0A0C12L, 0xFF2E3640L, 0xFFFFB070L, 0xFF0A0C10L,
    listOf(0xFF2A2C34L, 0xFF4A4E5AL, 0xFF3A3430L, 0xFF3A2A22L, 0xFF8A8E9AL, 0xFFC8A060L, 0xFFFFB070L, 0xFFFF3A5AL),
    listOf(
                lz(150.0f, 257.0f, 52.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.LONGE),
                lz(375.0f, 226.0f, 39.0f, 0xFF3AFFC8, 0.3f, TipoLuz.PULSO, P.LONGE),
                lz(680.0f, 73.0f, 104.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(180.0f, 50.0f, 32.0f, 0xFFFFB070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 50.0f, 32.0f, 0xFFFFB070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 50.0f, 32.0f, 0xFFFFB070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 236.0f, 70.0f, 0xFFFF3A5A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 300.0f, 50.0f, 0xFFFFCF90, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(180.0f, 50.0f, 0xFFFFB070, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 50.0f, 0xFFFFB070, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 50.0f, 0xFFFFB070, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(640.0f, 236.0f, 0xFFFF3A5A, 0.3f, 385.0f, 40.0f, 0.1f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFF7A5A, 0xFFFF7A5A, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 130.0f, 300.0f, 60.0f, 14.0f, 0xFFF0F0F0, 0xFFF0F0F0, 4, 0.2f, 2, 4.5f, false, false),
                vv(TipoVivo.NEVE, P.FUNDO, 0.0f, 0.0f, 768.0f, 345.0f, 0xFF8AA0B8, 0xFF8AA0B8, 40, 0.5f, 3, 1.2f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 290.0f, 300.0f, 50.0f, 12.0f, 0xFFF0F0F0, 0xFFF0F0F0, 3, 0.2f, 8, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 230.0f, 300.0f, 200.0f, 70.0f, 0xFFFFD8A0, 0xFFFFD8A0, 6, 0.5f, 9, 8.0f, false, true),
            ),
)

private fun gato_ghoul_lazer(): CenarioDef = def(
    "gato_ghoul", Ambiente.LAZER, "lazer", 0xFF0A0C12L, 0xFF2E3640L, 0xFFFFB070L, 0xFF0A0C10L,
    listOf(0xFF2A2C34L, 0xFF4A4E5AL, 0xFF3A3430L, 0xFF3A2A22L, 0xFF8A8E9AL, 0xFFC8A060L, 0xFFFFB070L, 0xFFFF3A5AL),
    listOf(
                lz(150.0f, 257.0f, 52.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.LONGE),
                lz(375.0f, 226.0f, 39.0f, 0xFF3AFFC8, 0.3f, TipoLuz.PULSO, P.LONGE),
                lz(376.0f, 280.0f, 97.2f, 0xFFFFB070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(410.0f, 203.0f, 208.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(85.0f, 151.0f, 65.0f, 0xFF3AFFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(670.0f, 135.0f, 78.0f, 0xFFFF8A3A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 281.0f, 50.0f, 0xFFFFB070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(326.0f, 322.0f, 50.0f, 0xFF7AFFD8, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(150.0f, 216.0f, 80.0f, 0xFFFFB070, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 226.0f, 80.0f, 0xFFFFB070, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(376.0f, 280.0f, 0xFFFFB070, 0.3f, 340.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(326.0f, 322.0f, 0xFF7AFFD8, 0.4f, 275.0f, 40.0f, 0.1f, false, P.MEIO),
                fl(150.0f, 216.0f, 0xFFFFB070, 0.5f, 440.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(900.0f, 226.0f, 0xFFFFB070, 0.5f, 440.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFF7A5A, 0xFFFF7A5A, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.FUNDO, 0.0f, 0.0f, 768.0f, 345.0f, 0xFF8AA0B8, 0xFF8AA0B8, 80, 0.5f, 3, 1.2f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 720.0f, 372.0f, 70.0f, 24.0f, 0xFF8A9AB0, 0xFF8A9AB0, 5, 0.2f, 4, 5.0f, false, false),
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 100.0f, 1024.0f, 280.0f, 0xFFB8C8E0, 0xFFB8C8E0, 60, 0.5f, 7, 0.9f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 372.0f, 60.0f, 22.0f, 0xFF8A9AB0, 0xFF8A9AB0, 4, 0.2f, 6, 5.0f, false, false),
            ),
)

private fun gato_ghoul_casa(): CenarioDef = def(
    "gato_ghoul", Ambiente.CASA, "casa", 0xFF0A0C12L, 0xFF2E3640L, 0xFFFFB070L, 0xFF0A0C10L,
    listOf(0xFF2A2C34L, 0xFF4A4E5AL, 0xFF3A3430L, 0xFF3A2A22L, 0xFF8A8E9AL, 0xFFC8A060L, 0xFFFFB070L, 0xFFFF3A5AL),
    listOf(
                lz(150.0f, 257.0f, 52.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.LONGE),
                lz(375.0f, 226.0f, 39.0f, 0xFF3AFFC8, 0.3f, TipoLuz.PULSO, P.LONGE),
                lz(450.0f, 77.0f, 52.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 60.0f, 32.0f, 0xFFFFB070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 62.0f, 60.0f, 0xFFFFB070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(950.0f, 358.0f, 40.0f, 0xFF3AFFC8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(240.0f, 280.0f, 60.0f, 0xFFFFB070, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(640.0f, 60.0f, 0xFFFFB070, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(240.0f, 280.0f, 0xFFFFB070, 0.4f, 300.0f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 14, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFF7A5A, 0xFFFF7A5A, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.FUNDO, 0.0f, 0.0f, 300.0f, 200.0f, 0xFF8AA0B8, 0xFF8AA0B8, 30, 0.5f, 3, 1.2f, false, false),
                vv(TipoVivo.NEVE, P.FUNDO, 94.0f, 64.0f, 232.0f, 182.0f, 0xFFB8C8E0, 0xFFB8C8E0, 26, 0.5f, 2, 1.1f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 330.0f, 372.0f, 46.0f, 10.0f, 0xFFF0F0F0, 0xFFF0F0F0, 3, 0.2f, 3, 4.0f, false, false),
            ),
)

private fun gato_ghoul_comer(): CenarioDef = def(
    "gato_ghoul", Ambiente.COMER, "comer", 0xFF0A0C12L, 0xFF2E3640L, 0xFFFFB070L, 0xFF0A0C10L,
    listOf(0xFF2A2C34L, 0xFF4A4E5AL, 0xFF3A3430L, 0xFF3A2A22L, 0xFF8A8E9AL, 0xFFC8A060L, 0xFFFFB070L, 0xFFFF3A5AL),
    listOf(
                lz(150.0f, 257.0f, 52.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.LONGE),
                lz(375.0f, 226.0f, 39.0f, 0xFF3AFFC8, 0.3f, TipoLuz.PULSO, P.LONGE),
                lz(160.0f, 40.0f, 38.4f, 0xFFFFB070, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 40.0f, 38.4f, 0xFFFFB070, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 40.0f, 38.4f, 0xFFFFB070, 0.5f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(160.0f, 40.0f, 0xFFFFB070, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(400.0f, 40.0f, 0xFFFFB070, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(620.0f, 40.0f, 0xFFFFB070, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 16, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFF7A5A, 0xFFFF7A5A, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.FUNDO, 0.0f, 0.0f, 768.0f, 290.0f, 0xFF8AA0B8, 0xFF8AA0B8, 60, 0.5f, 3, 1.2f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 160.0f, 320.0f, 50.0f, 12.0f, 0xFFF0F0F0, 0xFFF0F0F0, 3, 0.2f, 5, 5.0f, false, false),
                vv(TipoVivo.NEVE, P.FUNDO, 60.0f, 50.0f, 648.0f, 240.0f, 0xFFB8C8E0, 0xFFB8C8E0, 40, 0.5f, 4, 1.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 150.0f, 300.0f, 200.0f, 60.0f, 0xFFFFD8A0, 0xFFFFD8A0, 5, 0.5f, 5, 8.0f, false, true),
            ),
)

private fun gato_mago_trabalho(): CenarioDef = def(
    "gato_mago", Ambiente.TRABALHO, "trabalho", 0xFF0A0626L, 0xFF4A2A80L, 0xFFC8A0FFL, 0xFF0E0A24L,
    listOf(0xFF3A3A6AL, 0xFF5A5A9AL, 0xFF44447AL, 0xFF4A3050L, 0xFFA0A0D0L, 0xFFE8C050L, 0xFFC8A0FFL, 0xFF7AFFC8L),
    listOf(
                lz(230.0f, 210.0f, 34.2f, 0xFF7AFFC8, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(520.0f, 210.0f, 34.2f, 0xFFC8A0FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(250.0f, 56.0f, 40.0f, 0xFFFFD890, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(560.0f, 56.0f, 40.0f, 0xFFFFD890, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(37.0f, 241.0f, 30.0f, 0xFF7AFFC8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 328.0f, 40.0f, 0xFFC8A0FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(740.0f, 318.0f, 60.0f, 0xFFC8A0FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 370.0f, 39.2f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(880.0f, 339.6f, 53.2f, 0xFF7AFFC8, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 322.0f, 48.4f, 0xFFC8A0FF, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(230.0f, 210.0f, 0xFF7AFFC8, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(520.0f, 210.0f, 0xFFC8A0FF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(330.0f, 328.0f, 0xFFC8A0FF, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(740.0f, 318.0f, 0xFFC8A0FF, 0.6f, 330.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(880.0f, 339.6f, 0xFF7AFFC8, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
                fl(600.0f, 322.0f, 0xFFC8A0FF, 0.8f, 266.2f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.RUNA, 14, 380.0f, 330.0f, 650.0f, 392.0f, 0xFF7AFFC8, 0xFF7AFFC8, 1.4f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFC8A0FF, 0xFFC8A0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.SOBE, P.MEIO, 850.0f, 300.0f, 60.0f, 70.0f, 0xFF7AFFC8, 0xFF7AFFC8, 8, 0.7f, 3, 6.0f, false, true),
                vv(TipoVivo.CRISTAL, P.FUNDO, 110.0f, 100.0f, 200.0f, 120.0f, 0xFFFFFFFF, 0xFFFFFFFF, 8, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.FUNDO, 60.0f, 120.0f, 640.0f, 200.0f, 0xFFFFD890, 0xFFFFD890, 8, 0.7f, 9, 9.0f, false, true),
            ),
)

private fun gato_mago_lazer(): CenarioDef = def(
    "gato_mago", Ambiente.LAZER, "lazer", 0xFF0A0626L, 0xFF4A2A80L, 0xFFC8A0FFL, 0xFF0E0A24L,
    listOf(0xFF3A3A6AL, 0xFF5A5A9AL, 0xFF44447AL, 0xFF4A3050L, 0xFFA0A0D0L, 0xFFE8C050L, 0xFFC8A0FFL, 0xFF7AFFC8L),
    listOf(
                lz(300.0f, 90.0f, 120.0f, 0xFFC8A0FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(210.0f, 146.0f, 40.0f, 0xFF7AFFC8, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(610.0f, 156.0f, 40.0f, 0xFF7AFFC8, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(997.0f, 261.0f, 30.0f, 0xFFC8A0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 262.0f, 57.6f, 0xFF7AFFC8, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 232.0f, 48.0f, 0xFFC8A0FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 314.0f, 66.0f, 0xFF7AFFC8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(250.0f, 350.0f, 38.0f, 0xFFC8A0FF, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(300.0f, 90.0f, 0xFFC8A0FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(330.0f, 262.0f, 0xFF7AFFC8, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(700.0f, 232.0f, 0xFFC8A0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(900.0f, 314.0f, 0xFF7AFFC8, 0.5f, 260.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(250.0f, 350.0f, 0xFFC8A0FF, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFC8A0FF, 0xFFC8A0FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 12, 340.0f, 340.0f, 690.0f, 392.0f, 0xFF7AFFC8, 0xFF7AFFC8, 1.3f, 7.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 34, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 100.0f, 30.0f, 240.0f, 110.0f, 0xFFFFD8FF, 0xFFFFD8FF, 1, 0.9f, 4, 8.0f, false, false),
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 130.0f, 768.0f, 70.0f, 0xFF6A4AB0, 0xFF6A4AB0, 3, 0.3f, 5, 50.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 80.0f, 200.0f, 860.0f, 180.0f, 0xFF7AFFC8, 0xFF7AFFC8, 10, 0.7f, 9, 9.0f, false, true),
            ),
)

private fun gato_mago_casa(): CenarioDef = def(
    "gato_mago", Ambiente.CASA, "casa", 0xFF0A0626L, 0xFF4A2A80L, 0xFFFF9A60L, 0xFF0E0A24L,
    listOf(0xFF3A3A6AL, 0xFF5A5A9AL, 0xFF44447AL, 0xFF4A3050L, 0xFFA0A0D0L, 0xFFE8C050L, 0xFFC8A0FFL, 0xFF7AFFC8L),
    listOf(
                lz(220.0f, 287.2f, 180.5f, 0xFFFF8030, 0.5f, TipoLuz.BRASA, P.FUNDO),
                lz(400.0f, 106.0f, 40.0f, 0xFFFFD890, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(600.0f, 56.0f, 40.0f, 0xFFFFD890, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(670.0f, 170.0f, 80.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(957.0f, 241.0f, 30.0f, 0xFF7AFFC8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(480.0f, 320.0f, 48.4f, 0xFF7AFFC8, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(220.0f, 287.2f, 0xFFFF8030, 0.9f, 608.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(670.0f, 170.0f, 0xFFC8A0FF, 0.3f, 440.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(480.0f, 320.0f, 0xFF7AFFC8, 0.8f, 266.2f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFC8A0FF, 0xFFC8A0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRASA, 8, 150.0f, 250.0f, 290.0f, 340.0f, 0xFFFF9A40, 0xFFFF9A40, 1.2f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.MEIO, 220.0f, 290.0f, 40.0f, 40.0f, 0xFFFF8A30, 0xFFFFD070, 1, 1.0f, 2, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.FUNDO, 300.0f, 50.0f, 300.0f, 150.0f, 0xFFFFD890, 0xFFFFD890, 8, 0.7f, 9, 9.0f, false, true),
            ),
)

private fun gato_mago_comer(): CenarioDef = def(
    "gato_mago", Ambiente.COMER, "comer", 0xFF0A0626L, 0xFF4A2A80L, 0xFF7AFFC8L, 0xFF0E0A24L,
    listOf(0xFF3A3A6AL, 0xFF5A5A9AL, 0xFF44447AL, 0xFF4A3050L, 0xFFA0A0D0L, 0xFFE8C050L, 0xFFC8A0FFL, 0xFF7AFFC8L),
    listOf(
                lz(460.0f, 70.0f, 35.2f, 0xFF7AFFC8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(500.0f, 196.0f, 40.0f, 0xFF7AFFC8, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(400.0f, 200.0f, 80.0f, 0xFF7AFFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(37.0f, 271.0f, 30.0f, 0xFF7AFFC8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(220.0f, 372.0f, 58.8f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(220.0f, 323.4f, 79.8f, 0xFF7AFFC8, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(460.0f, 70.0f, 0xFF7AFFC8, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(400.0f, 200.0f, 0xFF7AFFC8, 0.3f, 440.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(220.0f, 323.4f, 0xFF7AFFC8, 0.5f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFF7AFFC8, 0xFF7AFFC8, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 180.0f, 280.0f, 270.0f, 360.0f, 0xFF7AFFC8, 0xFF7AFFC8, 1.2f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 220.0f, 290.0f, 70.0f, 24.0f, 0xFF9AFFD8, 0xFF9AFFD8, 6, 0.2f, 6, 4.5f, false, false),
                vv(TipoVivo.SOBE, P.FUNDO, 400.0f, 120.0f, 250.0f, 140.0f, 0xFF7AFFC8, 0xFF7AFFC8, 8, 0.7f, 9, 9.0f, false, true),
            ),
)

private fun gato_ninja_trabalho(): CenarioDef = def(
    "gato_ninja", Ambiente.TRABALHO, "trabalho", 0xFF05071CL, 0xFF2A3A6AL, 0xFFFFD890L, 0xFF0A0C20L,
    listOf(0xFF2A2C40L, 0xFF4A4C6AL, 0xFF5A4A36L, 0xFF4A3220L, 0xFF8A90A8L, 0xFFC8A850L, 0xFFFFD890L, 0xFFFF9A5AL),
    listOf(
                lz(180.0f, 60.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 60.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 60.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(215.0f, 150.0f, 90.0f, 0xFF8AB0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(515.0f, 150.0f, 90.0f, 0xFF8AB0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 354.0f, 16.0f, 0xFFFF9A5A, 0.2f, TipoLuz.BRASA, P.MEIO),
                lz(1000.0f, 341.0f, 55.0f, 0xFFFFE0A0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(540.0f, 334.3f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(180.0f, 60.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(420.0f, 60.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(650.0f, 60.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(215.0f, 150.0f, 0xFF8AB0FF, 0.4f, 495.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(515.0f, 150.0f, 0xFF8AB0FF, 0.3f, 495.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(1000.0f, 341.0f, 0xFFFFE0A0, 0.4f, 302.5f, 40.0f, 0.1f, false, P.MEIO),
                fl(540.0f, 334.3f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFF8AB0FF, 0xFF8AB0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 100.0f, 70.0f, 80.0f, 270.0f, 0xFF8AB0FF, 0xFF8AB0FF, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 580.0f, 70.0f, 80.0f, 270.0f, 0xFF8AB0FF, 0xFF8AB0FF, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 640.0f, 340.0f, 60.0f, 10.0f, 0xFFE8E8F0, 0xFFE8E8F0, 4, 0.2f, 2, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 120.0f, 800.0f, 240.0f, 0xFF8AB0FF, 0xFF8AB0FF, 8, 0.5f, 4, 10.0f, false, true),
            ),
)

private fun gato_ninja_lazer(): CenarioDef = def(
    "gato_ninja", Ambiente.LAZER, "lazer", 0xFF05071CL, 0xFF2A3A6AL, 0xFF8AB0FFL, 0xFF0A0C20L,
    listOf(0xFF2A2C40L, 0xFF4A4C6AL, 0xFF5A4A36L, 0xFF4A3220L, 0xFF8A90A8L, 0xFFC8A850L, 0xFFFFD890L, 0xFFFF9A5AL),
    listOf(
                lz(160.0f, 130.0f, 120.0f, 0xFFA8C0FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(120.0f, 90.0f, 28.8f, 0xFFFF8A4A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 90.0f, 28.8f, 0xFFFF8A4A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(220.0f, 360.0f, 30.0f, 0xFFFFD890, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(110.0f, 328.1f, 30.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(160.0f, 130.0f, 0xFFA8C0FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(120.0f, 90.0f, 0xFFFF8A4A, 0.2f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 90.0f, 0xFFFF8A4A, 0.2f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(220.0f, 360.0f, 0xFFFFD890, 0.3f, 165.0f, 40.0f, 0.1f, false, P.MEIO),
                fl(110.0f, 328.1f, 0xFFFFD890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFF8AB0FF, 0xFF8AB0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 80.0f, 512.0f, 120.0f, 0xFF2A3A78, 0xFF2A3A78, 3, 0.6f, 3, 45.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF0A0C20, 0xFF0A0C20, 3, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 250.0f, 0xFFFFFFFF, 0xFFFFFFFF, 26, 0.9f, 5, 4.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFFFFD890, 0xFFFFD890, 8, 0.6f, 5, 9.0f, false, true),
            ),
)

private fun gato_ninja_casa(): CenarioDef = def(
    "gato_ninja", Ambiente.CASA, "casa", 0xFF05071CL, 0xFF2A3A6AL, 0xFFFFD890L, 0xFF0A0C20L,
    listOf(0xFF2A2C40L, 0xFF4A4C6AL, 0xFF5A4A36L, 0xFF4A3220L, 0xFF8A90A8L, 0xFFC8A850L, 0xFFFFD890L, 0xFFFF9A5AL),
    listOf(
                lz(400.0f, 50.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(210.0f, 150.0f, 100.0f, 0xFF8AB0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 160.0f, 90.0f, 0xFF8AB0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(670.0f, 200.0f, 70.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(360.0f, 350.0f, 55.0f, 0xFFFFE0A0, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(664.0f, 324.7f, 30.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 50.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(210.0f, 150.0f, 0xFF8AB0FF, 0.4f, 550.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(520.0f, 160.0f, 0xFF8AB0FF, 0.3f, 495.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(670.0f, 200.0f, 0xFFFFD890, 0.3f, 385.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(360.0f, 350.0f, 0xFFFFE0A0, 0.5f, 302.5f, 40.0f, 0.1f, false, P.MEIO),
                fl(664.0f, 324.7f, 0xFFFFD890, 0.2f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFF8AB0FF, 0xFF8AB0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 470.0f, 70.0f, 100.0f, 270.0f, 0xFF8AB0FF, 0xFF8AB0FF, 1, 0.2f, 4, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 360.0f, 330.0f, 50.0f, 10.0f, 0xFFE8E8F0, 0xFFE8E8F0, 3, 0.2f, 7, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFF8AB0FF, 0xFF8AB0FF, 8, 0.5f, 6, 10.0f, false, true),
            ),
)

private fun gato_ninja_comer(): CenarioDef = def(
    "gato_ninja", Ambiente.COMER, "comer", 0xFF05071CL, 0xFF2A3A6AL, 0xFFFF9A5AL, 0xFF0A0C20L,
    listOf(0xFF2A2C40L, 0xFF4A4C6AL, 0xFF5A4A36L, 0xFF4A3220L, 0xFF8A90A8L, 0xFFC8A850L, 0xFFFFD890L, 0xFFFF9A5AL),
    listOf(
                lz(400.0f, 110.0f, 120.0f, 0xFFA8C0FF, 0.4f, TipoLuz.PULSO, P.LONGE),
                lz(110.0f, 150.0f, 41.6f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(250.0f, 150.0f, 41.6f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 120.0f, 41.6f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(550.0f, 150.0f, 41.6f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(660.0f, 150.0f, 41.6f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 100.0f, 80.0f, 0xFFFF5A3A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(550.0f, 100.0f, 80.0f, 0xFFFF5A3A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(1000.0f, 336.6f, 30.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 295.2f, 30.4f, 0xFFC8803A, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 110.0f, 0xFFA8C0FF, 0.4f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(110.0f, 150.0f, 0xFFFF9A5A, 0.3f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(250.0f, 150.0f, 0xFFFF9A5A, 0.3f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(400.0f, 120.0f, 0xFFFF9A5A, 0.3f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(550.0f, 150.0f, 0xFFFF9A5A, 0.3f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(660.0f, 150.0f, 0xFFFF9A5A, 0.3f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(200.0f, 100.0f, 0xFFFF5A3A, 0.3f, 440.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(550.0f, 100.0f, 0xFFFF5A3A, 0.3f, 440.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(1000.0f, 336.6f, 0xFFFFD890, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(330.0f, 295.2f, 0xFFC8803A, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFF8AB0FF, 0xFF8AB0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 180.0f, 300.0f, 340.0f, 360.0f, 0xFFFFB060, 0xFFFFB060, 1.2f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 80.0f, 512.0f, 120.0f, 0xFF2A3A78, 0xFF2A3A78, 3, 0.6f, 3, 45.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 330.0f, 320.0f, 70.0f, 14.0f, 0xFFF0F0F0, 0xFFF0F0F0, 5, 0.2f, 6, 4.5f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 80.0f, 200.0f, 300.0f, 140.0f, 0xFFFFB060, 0xFFFFB060, 8, 0.7f, 3, 6.0f, false, true),
            ),
)

private fun gato_pirata_trabalho(): CenarioDef = def(
    "gato_pirata", Ambiente.TRABALHO, "trabalho", 0xFF3A5A98L, 0xFF2A5A7AL, 0xFFFFD890L, 0xFF2A1A20L,
    listOf(0xFF6A5A4AL, 0xFF9A8A70L, 0xFF7A5430L, 0xFF6A4428L, 0xFF8A8A94L, 0xFFE8C050L, 0xFFFFD890L, 0xFFFF9A50L),
    listOf(
                lz(160.0f, 158.0f, 50.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(340.0f, 158.0f, 50.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(520.0f, 158.0f, 50.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(256.0f, 40.0f, 160.0f, 0xFFFFB870, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 356.4f, 39.6f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(160.0f, 158.0f, 0xFFFFCF70, 0.4f, 275.0f, 30.0f, 0.3f, false, P.FUNDO),
                fl(340.0f, 158.0f, 0xFFFFCF70, 0.4f, 275.0f, 30.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 158.0f, 0xFFFFCF70, 0.4f, 275.0f, 30.0f, 0.3f, false, P.FUNDO),
                fl(256.0f, 40.0f, 0xFFFFB870, 0.5f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 300.0f, 1024.0f, 400.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1.5f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.5f, 120.0f, 0xFF2A1A20, 0xFF2A1A20, 5, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFF0B080, 0xFFF0B080, 3, 0.7f, 2, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.FUNDO, 0.0f, 40.0f, 3.5f, 90.0f, 0xFFF0ECE0, 0xFFF0ECE0, 4, 1.0f, 8, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 250.0f, 1024.0f, 130.0f, 0xFFFFE8B0, 0xFFFFE8B0, 8, 0.7f, 3, 8.0f, false, true),
            ),
)

private fun gato_pirata_lazer(): CenarioDef = def(
    "gato_pirata", Ambiente.LAZER, "lazer", 0xFF3A5A98L, 0xFF2A5A7AL, 0xFFFFB870L, 0xFF2A1A20L,
    listOf(0xFF6A5A4AL, 0xFF9A8A70L, 0xFF7A5430L, 0xFF6A4428L, 0xFF8A8A94L, 0xFFE8C050L, 0xFFFFD890L, 0xFFFF9A50L),
    listOf(
                lz(347.0f, 204.0f, 80.0f, 0xFFFFF0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 226.0f, 70.0f, 0xFFFFCF80, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(256.0f, 40.0f, 160.0f, 0xFFFFB870, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 370.0f, 44.0f, 0xFFFFA040, 0.6f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(347.0f, 204.0f, 0xFFFFF0A0, 0.4f, 440.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(480.0f, 226.0f, 0xFFFFCF80, 0.5f, 385.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(256.0f, 40.0f, 0xFFFFB870, 0.5f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(700.0f, 370.0f, 0xFFFFA040, 0.9f, 308.0f, 15.0f, 0.9f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 300.0f, 1024.0f, 400.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1.5f, 4.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 6, 650.0f, 330.0f, 750.0f, 392.0f, 0xFFFFA040, 0xFFFFA040, 1.2f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.5f, 120.0f, 0xFF2A1A20, 0xFF2A1A20, 6, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFF0B080, 0xFFF0B080, 3, 0.7f, 2, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.FUNDO, 0.0f, 30.0f, 3.5f, 90.0f, 0xFFF0ECE0, 0xFFF0ECE0, 4, 1.0f, 9, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 700.0f, 372.0f, 70.0f, 20.0f, 0xFF6A5A50, 0xFF6A5A50, 5, 0.2f, 2, 5.0f, false, false),
            ),
)

private fun gato_pirata_casa(): CenarioDef = def(
    "gato_pirata", Ambiente.CASA, "casa", 0xFF3A5A98L, 0xFF2A5A7AL, 0xFFFFD890L, 0xFF2A1A20L,
    listOf(0xFF6A5A4AL, 0xFF9A8A70L, 0xFF7A5430L, 0xFF6A4428L, 0xFF8A8A94L, 0xFFE8C050L, 0xFFFFD890L, 0xFFFF9A50L),
    listOf(
                lz(402.0f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(414.0f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(426.0f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(438.0f, 47.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(80.0f, 80.0f, 50.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(690.0f, 90.0f, 50.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(410.0f, 150.0f, 170.0f, 0xFFFFB870, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 352.2f, 54.0f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 328.0f, 44.0f, 0xFF58D8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(80.0f, 80.0f, 0xFFFFCF70, 0.4f, 275.0f, 30.0f, 0.3f, false, P.FUNDO),
                fl(690.0f, 90.0f, 0xFFFFCF70, 0.4f, 275.0f, 30.0f, 0.3f, false, P.FUNDO),
                fl(410.0f, 150.0f, 0xFFFFB870, 0.6f, 935.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(760.0f, 328.0f, 0xFF58D8FF, 0.6f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 70.0f, 240.0f, 280.0f, 0xFFFFD890, 0xFFFFD890, 1, 0.1f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 200.0f, 100.0f, 600.0f, 270.0f, 0xFFFFD890, 0xFFFFD890, 10, 0.7f, 3, 9.0f, false, true),
            ),
)

private fun gato_pirata_comer(): CenarioDef = def(
    "gato_pirata", Ambiente.COMER, "comer", 0xFF3A5A98L, 0xFF2A5A7AL, 0xFFFFB060L, 0xFF2A1A20L,
    listOf(0xFF6A5A4AL, 0xFF9A8A70L, 0xFF7A5430L, 0xFF6A4428L, 0xFF8A8A94L, 0xFFE8C050L, 0xFFFFD890L, 0xFFFF9A50L),
    listOf(
                lz(395.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(405.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(415.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(425.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(435.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(445.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(250.0f, 307.6f, 142.5f, 0xFFFF8030, 0.5f, TipoLuz.BRASA, P.FUNDO),
                lz(190.0f, 120.0f, 50.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.FUNDO),
            ),
    listOf(
                fl(250.0f, 307.6f, 0xFFFF8030, 0.8f, 480.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(190.0f, 120.0f, 0xFFFFCF70, 0.4f, 275.0f, 30.0f, 0.3f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFCF80, 0xFFFFCF80, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 640.0f, 330.0f, 50.0f, 12.0f, 0xFFE8E0D0, 0xFFE8E0D0, 4, 0.1f, 3, 5.0f, false, false),
                vv(TipoVivo.CHAMA, P.FUNDO, 220.0f, 300.0f, 60.0f, 44.0f, 0xFFFF8A30, 0xFFFFD070, 1, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 270.0f, 0xFFFFD890, 0xFFFFD890, 8, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun gato_sorte_trabalho(): CenarioDef = def(
    "gato_sorte", Ambiente.TRABALHO, "trabalho", 0xFF10061EL, 0xFF6A2A2AL, 0xFFFFD070L, 0xFF2A0A10L,
    listOf(0xFF5A1A1EL, 0xFF8A2A2AL, 0xFF6A3A22L, 0xFF6A3A1EL, 0xFFC8A850L, 0xFFF0C850L, 0xFFFFD070L, 0xFFFF8A40L),
    listOf(
                lz(100.0f, 74.0f, 44.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(260.0f, 88.0f, 44.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(430.0f, 74.0f, 44.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 60.0f, 44.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 74.0f, 44.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 34.0f, 110.0f, 0xFFFFD070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(320.0f, 275.0f, 54.0f, 0xFFE8C050, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 355.0f, 45.0f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(100.0f, 74.0f, 0xFFFF9A5A, 0.3f, 252.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(260.0f, 88.0f, 0xFFFF9A5A, 0.3f, 252.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(430.0f, 74.0f, 0xFFFF9A5A, 0.3f, 252.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(600.0f, 60.0f, 0xFFFF9A5A, 0.3f, 252.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 74.0f, 0xFFFF9A5A, 0.3f, 252.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(385.0f, 34.0f, 0xFFFFD070, 0.4f, 605.0f, 40.0f, 0.1f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFB050, 0xFFFFB050, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 10, 700.0f, 280.0f, 820.0f, 340.0f, 0xFFF0C850, 0xFFF0C850, 1.6f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 700.0f, 280.0f, 130.0f, 90.0f, 0xFFFFE890, 0xFFFFE890, 10, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 140.0f, 300.0f, 50.0f, 14.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.2f, 3, 4.5f, false, false),
            ),
)

private fun gato_sorte_lazer(): CenarioDef = def(
    "gato_sorte", Ambiente.LAZER, "lazer", 0xFF10061EL, 0xFF6A2A2AL, 0xFFFF9A5AL, 0xFF2A0A10L,
    listOf(0xFF5A1A1EL, 0xFF8A2A2AL, 0xFF6A3A22L, 0xFF6A3A1EL, 0xFFC8A850L, 0xFFF0C850L, 0xFFFFD070L, 0xFFFF8A40L),
    listOf(
                lz(380.0f, 110.0f, 100.0f, 0xFFFFD8B0, 0.4f, TipoLuz.PULSO, P.LONGE),
                lz(0.0f, 72.0f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(72.0f, 84.0f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(144.0f, 84.4f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(216.0f, 72.8f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(288.0f, 60.4f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(360.0f, 59.3f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(432.0f, 70.4f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(504.0f, 83.1f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(576.0f, 85.0f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(648.0f, 74.3f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 61.4f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(0.0f, 117.8f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(72.0f, 118.6f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(144.0f, 107.2f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(216.0f, 94.7f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(288.0f, 93.1f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(360.0f, 104.0f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(432.0f, 116.9f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(504.0f, 119.2f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(576.0f, 108.7f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(648.0f, 95.6f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 92.6f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(0.0f, 152.7f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(72.0f, 141.6f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(144.0f, 128.9f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(216.0f, 127.0f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(288.0f, 137.6f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(360.0f, 150.6f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(432.0f, 153.3f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(504.0f, 143.1f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(576.0f, 129.9f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(648.0f, 126.5f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 136.1f, 28.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 246.0f, 60.0f, 0xFFFF9A5A, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 353.0f, 46.0f, 0xFFE8C050, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 110.0f, 0xFFFFD8B0, 0.4f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(0.0f, 72.0f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(72.0f, 84.0f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(144.0f, 84.4f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(216.0f, 72.8f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(288.0f, 60.4f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(360.0f, 59.3f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(432.0f, 70.4f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(504.0f, 83.1f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(576.0f, 85.0f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(648.0f, 74.3f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(720.0f, 61.4f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(0.0f, 117.8f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(72.0f, 118.6f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(144.0f, 107.2f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(216.0f, 94.7f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(288.0f, 93.1f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(360.0f, 104.0f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(432.0f, 116.9f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(504.0f, 119.2f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(576.0f, 108.7f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(648.0f, 95.6f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(720.0f, 92.6f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(0.0f, 152.7f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(72.0f, 141.6f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(144.0f, 128.9f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(216.0f, 127.0f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(288.0f, 137.6f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(360.0f, 150.6f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(432.0f, 153.3f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(504.0f, 143.1f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(576.0f, 129.9f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(648.0f, 126.5f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(720.0f, 136.1f, 0xFFFF9A5A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 246.0f, 0xFFFF9A5A, 0.5f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFB050, 0xFFFFB050, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 14, 100.0f, 100.0f, 900.0f, 300.0f, 0xFFFFD070, 0xFFFF6A6A, 1.5f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.SOBE, P.LONGE, 60.0f, 60.0f, 400.0f, 240.0f, 0xFFFFD070, 0xFFFFD070, 10, 0.8f, 5, 6.0f, false, true),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF16061A, 0xFF16061A, 3, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 60.0f, 330.0f, 60.0f, 16.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.2f, 3, 4.2f, false, false),
                vv(TipoVivo.PASSAROS, P.FUNDO, 0.0f, 40.0f, 3.0f, 100.0f, 0xFF16061A, 0xFF16061A, 2, 1.0f, 3, 6.0f, false, false),
            ),
)

private fun gato_sorte_casa(): CenarioDef = def(
    "gato_sorte", Ambiente.CASA, "casa", 0xFF10061EL, 0xFF6A2A2AL, 0xFFFFB050L, 0xFF2A0A10L,
    listOf(0xFF5A1A1EL, 0xFF8A2A2AL, 0xFF6A3A22L, 0xFF6A3A1EL, 0xFFC8A850L, 0xFFF0C850L, 0xFFFFD070L, 0xFFFF8A40L),
    listOf(
                lz(80.0f, 70.0f, 41.6f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 70.0f, 41.6f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 170.0f, 100.0f, 0xFFFFD070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(760.0f, 352.2f, 50.4f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(860.0f, 352.0f, 48.0f, 0xFFE8C050, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(80.0f, 70.0f, 0xFFFF9A5A, 0.3f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 70.0f, 0xFFFF9A5A, 0.3f, 234.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 170.0f, 0xFFFFD070, 0.3f, 550.0f, 40.0f, 0.1f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFB050, 0xFFFFB050, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 500.0f, 60.0f, 110.0f, 280.0f, 0xFFFFD890, 0xFFFFD890, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 500.0f, 340.0f, 40.0f, 10.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.2f, 3, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFFD070, 0xFFFFD070, 8, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun gato_sorte_comer(): CenarioDef = def(
    "gato_sorte", Ambiente.COMER, "comer", 0xFF10061EL, 0xFF6A2A2AL, 0xFFFFB050L, 0xFF2A0A10L,
    listOf(0xFF5A1A1EL, 0xFF8A2A2AL, 0xFF6A3A22L, 0xFF6A3A1EL, 0xFFC8A850L, 0xFFF0C850L, 0xFFFFD070L, 0xFFFF8A40L),
    listOf(
                lz(100.0f, 60.0f, 44.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 60.0f, 44.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(660.0f, 60.0f, 44.8f, 0xFFFF9A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(155.0f, 145.0f, 120.0f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(110.0f, 287.4f, 41.8f, 0xFFF0E8E0, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(170.0f, 287.4f, 41.8f, 0xFFF0E8E0, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(400.0f, 353.0f, 46.0f, 0xFFE8C050, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(100.0f, 60.0f, 0xFFFF9A5A, 0.3f, 252.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 60.0f, 0xFFFF9A5A, 0.3f, 252.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(660.0f, 60.0f, 0xFFFF9A5A, 0.3f, 252.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(155.0f, 145.0f, 0xFFFFB050, 0.5f, 660.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(110.0f, 287.4f, 0xFFF0E8E0, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
                fl(170.0f, 287.4f, 0xFFF0E8E0, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFB050, 0xFFFFB050, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 6, 60.0f, 200.0f, 250.0f, 280.0f, 0xFFFFB050, 0xFFFFB050, 1.2f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 140.0f, 300.0f, 110.0f, 26.0f, 0xFFFFFFFF, 0xFFFFFFFF, 7, 0.3f, 2, 4.2f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 790.0f, 340.0f, 70.0f, 18.0f, 0xFFFFFFFF, 0xFFFFFFFF, 5, 0.2f, 3, 4.8f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 260.0f, 310.0f, 50.0f, 14.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.2f, 5, 4.5f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFFD070, 0xFFFFD070, 8, 0.7f, 6, 9.0f, false, true),
            ),
)

private fun gato_vendado_trabalho(): CenarioDef = def(
    "gato_vendado", Ambiente.TRABALHO, "trabalho", 0xFF060A24L, 0xFF2A4A8AL, 0xFFBFE4FFL, 0xFF080C24L,
    listOf(0xFF2A3458L, 0xFF5A6A9AL, 0xFF3A4472L, 0xFF4A3A2EL, 0xFFB0C0E0L, 0xFFE8E0B0L, 0xFFBFE4FFL, 0xFF6AB8FFL),
    listOf(
                lz(120.0f, 100.0f, 110.0f, 0xFFA8C8FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(250.0f, 160.0f, 30.6f, 0xFF6AB8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(520.0f, 160.0f, 30.6f, 0xFF6AB8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(220.0f, 56.0f, 40.0f, 0xFFBFE4FF, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(560.0f, 86.0f, 40.0f, 0xFFBFE4FF, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(150.0f, 160.0f, 100.0f, 0xFF6AB8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(620.0f, 160.0f, 100.0f, 0xFF6AB8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(37.0f, 251.0f, 30.0f, 0xFF6AB8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 330.0f, 30.0f, 0xFFBFE4FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 330.0f, 39.6f, 0xFF6AB8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(340.0f, 312.0f, 41.6f, 0xFF6AB8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(120.0f, 100.0f, 0xFFA8C8FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(250.0f, 160.0f, 0xFF6AB8FF, 0.4f, 221.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(520.0f, 160.0f, 0xFF6AB8FF, 0.4f, 221.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(150.0f, 160.0f, 0xFF6AB8FF, 0.3f, 550.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(620.0f, 160.0f, 0xFF6AB8FF, 0.3f, 550.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(800.0f, 330.0f, 0xFFBFE4FF, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(640.0f, 330.0f, 0xFF6AB8FF, 0.8f, 217.8f, 30.0f, 0.3f, false, P.MEIO),
                fl(340.0f, 312.0f, 0xFF6AB8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFF6AB8FF, 0xFF6AB8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 12, 250.0f, 270.0f, 800.0f, 380.0f, 0xFF6AB8FF, 0xFF6AB8FF, 1.3f, 7.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 300.0f, 280.0f, 100.0f, 100.0f, 0xFFBFE4FF, 0xFFBFE4FF, 10, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.FUNDO, 60.0f, 50.0f, 640.0f, 180.0f, 0xFFBFE4FF, 0xFFBFE4FF, 8, 0.7f, 9, 9.0f, false, true),
            ),
)

private fun gato_vendado_lazer(): CenarioDef = def(
    "gato_vendado", Ambiente.LAZER, "lazer", 0xFF060A24L, 0xFF2A4A8AL, 0xFFBFE4FFL, 0xFF080C24L,
    listOf(0xFF2A3458L, 0xFF5A6A9AL, 0xFF3A4472L, 0xFF4A3A2EL, 0xFFB0C0E0L, 0xFFE8E0B0L, 0xFFBFE4FFL, 0xFF6AB8FFL),
    listOf(
                lz(120.0f, 100.0f, 110.0f, 0xFFA8C8FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(160.0f, 166.0f, 40.0f, 0xFFBFE4FF, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(640.0f, 176.0f, 40.0f, 0xFFBFE4FF, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(130.0f, 236.0f, 70.0f, 0xFFBFE4FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 236.0f, 70.0f, 0xFFBFE4FF, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(120.0f, 100.0f, 0xFFA8C8FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(130.0f, 236.0f, 0xFFBFE4FF, 0.5f, 385.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(960.0f, 236.0f, 0xFFBFE4FF, 0.5f, 385.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFF6AB8FF, 0xFF6AB8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFBFE4FF, 0xFF6AB8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 260.0f, 0xFFFFFFFF, 0xFFFFFFFF, 28, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 100.0f, 512.0f, 120.0f, 0xFF2A3A80, 0xFF2A3A80, 3, 0.5f, 3, 45.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 700.0f, 330.0f, 70.0f, 26.0f, 0xFFBFE4FF, 0xFFBFE4FF, 5, 0.2f, 4, 3.5f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFF6AB8FF, 0xFF6AB8FF, 10, 0.7f, 9, 9.0f, false, true),
            ),
)

private fun gato_vendado_casa(): CenarioDef = def(
    "gato_vendado", Ambiente.CASA, "casa", 0xFF060A24L, 0xFF2A4A8AL, 0xFFBFE4FFL, 0xFF080C24L,
    listOf(0xFF2A3458L, 0xFF5A6A9AL, 0xFF3A4472L, 0xFF4A3A2EL, 0xFFB0C0E0L, 0xFFE8E0B0L, 0xFFBFE4FFL, 0xFF6AB8FFL),
    listOf(
                lz(120.0f, 100.0f, 110.0f, 0xFFA8C8FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(190.0f, 60.0f, 32.0f, 0xFFBFE4FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 66.0f, 40.0f, 0xFFBFE4FF, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(430.0f, 150.0f, 130.0f, 0xFF6AB8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(830.0f, 330.0f, 36.0f, 0xFFBFE4FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(870.0f, 314.0f, 25.6f, 0xFFBFE4FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(120.0f, 100.0f, 0xFFA8C8FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(190.0f, 60.0f, 0xFFBFE4FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(430.0f, 150.0f, 0xFF6AB8FF, 0.4f, 715.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(830.0f, 330.0f, 0xFFBFE4FF, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(870.0f, 314.0f, 0xFFBFE4FF, 0.2f, 144.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFF6AB8FF, 0xFF6AB8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 310.0f, 70.0f, 240.0f, 170.0f, 0xFFFFFFFF, 0xFFFFFFFF, 14, 1.0f, 5, 4.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 320.0f, 60.0f, 200.0f, 280.0f, 0xFF6AB8FF, 0xFF6AB8FF, 1, 0.1f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFBFE4FF, 0xFFBFE4FF, 8, 0.6f, 9, 9.0f, false, true),
            ),
)

private fun gato_vendado_comer(): CenarioDef = def(
    "gato_vendado", Ambiente.COMER, "comer", 0xFF060A24L, 0xFF2A4A8AL, 0xFFBFE4FFL, 0xFF080C24L,
    listOf(0xFF2A3458L, 0xFF5A6A9AL, 0xFF3A4472L, 0xFF4A3A2EL, 0xFFB0C0E0L, 0xFFE8E0B0L, 0xFFBFE4FFL, 0xFF6AB8FFL),
    listOf(
                lz(120.0f, 100.0f, 110.0f, 0xFFA8C8FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(167.6f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(178.8f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(190.0f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(201.2f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(212.4f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(547.6f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(558.8f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(570.0f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(581.2f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(592.4f, 37.0f, 20.0f, 0xFFBFE4FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(150.0f, 186.0f, 40.0f, 0xFFBFE4FF, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(680.0f, 146.0f, 40.0f, 0xFFBFE4FF, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(190.0f, 150.0f, 90.0f, 0xFF6AB8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(430.0f, 150.0f, 90.0f, 0xFF6AB8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 298.4f, 22.8f, 0xFFC8A050, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(120.0f, 100.0f, 0xFFA8C8FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(190.0f, 150.0f, 0xFF6AB8FF, 0.3f, 495.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(430.0f, 150.0f, 0xFF6AB8FF, 0.3f, 495.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(240.0f, 298.4f, 0xFFC8A050, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFF6AB8FF, 0xFF6AB8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 240.0f, 320.0f, 60.0f, 14.0f, 0xFFF0F0F0, 0xFFF0F0F0, 4, 0.2f, 6, 4.5f, false, false),
                vv(TipoVivo.SOBE, P.FUNDO, 60.0f, 130.0f, 640.0f, 100.0f, 0xFFBFE4FF, 0xFFBFE4FF, 8, 0.7f, 9, 9.0f, false, true),
                vv(TipoVivo.COLUNA, P.MEIO, 140.0f, 320.0f, 50.0f, 12.0f, 0xFFF0F0F0, 0xFFF0F0F0, 3, 0.2f, 2, 5.0f, false, false),
            ),
)

private fun pato_aventureiro_trabalho(): CenarioDef = def(
    "pato_aventureiro", Ambiente.TRABALHO, "trabalho", 0xFF5AA0D8L, 0xFFFFC890L, 0xFFFFD890L, 0xFF3A2410L,
    listOf(0xFF8A7A5AL, 0xFFB8A880L, 0xFFA89060L, 0xFF6A4A2CL, 0xFF5A5A64L, 0xFFE0B040L, 0xFFFFD890L, 0xFFFFB050L),
    listOf(
                lz(384.0f, 170.0f, 140.0f, 0xFFFFF0C0, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 44.0f, 44.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(532.0f, 44.0f, 44.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(100.0f, 120.0f, 80.0f, 0xFFFFE0A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 321.0f, 22.0f, 0xFFFFCF70, 0.2f, TipoLuz.CHAMA, P.MEIO),
                lz(640.0f, 356.0f, 46.0f, 0xFFFFD870, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 170.0f, 0xFFFFF0C0, 0.6f, 630.0f, 100.0f, 0.1f, true, P.FUNDO),
                fl(240.0f, 44.0f, 0xFFFFD890, 0.3f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(532.0f, 44.0f, 0xFFFFD890, 0.3f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(100.0f, 120.0f, 0xFFFFE0A0, 0.3f, 360.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(640.0f, 356.0f, 0xFFFFD870, 0.3f, 220.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 50.0f, 130.0f, 270.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFF4E0, 0xFFFFF4E0, 3, 0.7f, 5, 50.0f, false, false),
            ),
)

private fun pato_aventureiro_lazer(): CenarioDef = def(
    "pato_aventureiro", Ambiente.LAZER, "lazer", 0xFF5AA0D8L, 0xFFFFC890L, 0xFFFFE8B0L, 0xFF3A2410L,
    listOf(0xFF8A7A5AL, 0xFFB8A880L, 0xFFA89060L, 0xFF6A4A2CL, 0xFF5A5A64L, 0xFFE0B040L, 0xFFFFD890L, 0xFFFFB050L),
    listOf(
                lz(380.0f, 150.0f, 170.0f, 0xFFFFF4C8, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(80.0f, 212.0f, 44.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 150.0f, 0xFFFFF4C8, 0.7f, 765.0f, 140.0f, 0.1f, true, P.FUNDO),
                fl(80.0f, 212.0f, 0xFFFFD890, 0.3f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VENTO, 10, 0.0f, 100.0f, 1024.0f, 380.0f, 0xFFFFF0D0, 0xFFFFF0D0, 1.3f, 7.0f, false, 0.5f, P.MEIO),
                em(TipoParticula.BRILHO, 30, 0.0f, 80.0f, 1024.0f, 390.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 110.0f, 0xFF4A3A3A, 0xFF4A3A3A, 5, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFF4E0, 0xFFFFF4E0, 3, 0.8f, 6, 50.0f, false, false),
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 160.0f, 768.0f, 100.0f, 0xFFFFF4E0, 0xFFFFF4E0, 3, 0.6f, 7, 40.0f, false, false),
            ),
)

private fun pato_aventureiro_casa(): CenarioDef = def(
    "pato_aventureiro", Ambiente.CASA, "casa", 0xFF0A0E2AL, 0xFF2A3060L, 0xFFFFC070L, 0xFF0A0E20L,
    listOf(0xFF8A7A5AL, 0xFFB8A880L, 0xFFA89060L, 0xFF6A4A2CL, 0xFF5A5A64L, 0xFFE0B040L, 0xFFFFD890L, 0xFFFFB050L),
    listOf(
                lz(560.0f, 190.0f, 110.0f, 0xFF9AB0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(140.0f, 70.0f, 44.0f, 0xFFFFC070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 70.0f, 44.0f, 0xFFFFC070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 70.0f, 44.0f, 0xFFFFC070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 362.0f, 44.0f, 0xFFFFC070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(290.0f, 368.0f, 30.0f, 0xFFD8FF90, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(560.0f, 190.0f, 0xFF9AB0FF, 0.4f, 495.0f, 80.0f, 0.1f, false, P.FUNDO),
                fl(140.0f, 70.0f, 0xFFFFC070, 0.4f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(300.0f, 70.0f, 0xFFFFC070, 0.4f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 70.0f, 0xFFFFC070, 0.4f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 362.0f, 0xFFFFC070, 0.5f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 8, 480.0f, 200.0f, 640.0f, 330.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.3f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 18, 0.0f, 80.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 260.0f, 0xFFDFE8FF, 0xFFDFE8FF, 30, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 520.0f, 60.0f, 70.0f, 270.0f, 0xFF9AB0FF, 0xFF9AB0FF, 1, 0.1f, 4, 6.0f, false, false),
            ),
)

private fun pato_aventureiro_comer(): CenarioDef = def(
    "pato_aventureiro", Ambiente.COMER, "comer", 0xFF1A1A4AL, 0xFFFFA860L, 0xFFFFA860L, 0xFF1A1230L,
    listOf(0xFF8A7A5AL, 0xFFB8A880L, 0xFFA89060L, 0xFF6A4A2CL, 0xFF5A5A64L, 0xFFE0B040L, 0xFFFFD890L, 0xFFFFB050L),
    listOf(
                lz(170.4f, 202.4f, 25.6f, 0xFFFFB860, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(415.4f, 224.8f, 25.6f, 0xFFFFB860, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 250.0f, 200.0f, 0xFFFF9A50, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(780.0f, 372.0f, 56.0f, 0xFFFFB050, 0.8f, TipoLuz.BRASA, P.MEIO),
                lz(780.0f, 370.0f, 52.0f, 0xFFFFB050, 0.7f, TipoLuz.BRASA, P.MEIO),
                lz(960.0f, 348.0f, 44.0f, 0xFFFFC070, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(170.4f, 202.4f, 0xFFFFB860, 0.3f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(415.4f, 224.8f, 0xFFFFB860, 0.3f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(380.0f, 250.0f, 0xFFFF9A50, 0.5f, 900.0f, 90.0f, 0.1f, false, P.FUNDO),
                fl(780.0f, 372.0f, 0xFFFFB050, 0.9f, 392.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(780.0f, 370.0f, 0xFFFFB050, 0.9f, 320.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(960.0f, 348.0f, 0xFFFFC070, 0.4f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 16, 470.0f, 280.0f, 570.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.3f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 520.0f, 330.0f, 90.0f, 14.0f, 0xFFB8A898, 0xFFB8A898, 6, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 150.0f, 0xFFFFFFFF, 0xFFFFFFFF, 20, 0.8f, 2, 6.0f, false, false),
            ),
)

private fun pato_cacador_trabalho(): CenarioDef = def(
    "pato_cacador", Ambiente.TRABALHO, "trabalho", 0xFF0A0A28L, 0xFF3A2A68L, 0xFFFFC890L, 0xFF0E0A22L,
    listOf(0xFF3A3A52L, 0xFF6A6A8AL, 0xFF2A2A44L, 0xFF3A2A2AL, 0xFFAAB4C4L, 0xFFD8A850L, 0xFFFFC890L, 0xFFFF9A60L),
    listOf(
                lz(150.0f, 50.0f, 32.0f, 0xFFFF9A60, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 50.0f, 32.0f, 0xFFFF9A60, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(690.0f, 50.0f, 32.0f, 0xFFFF9A60, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(171.2f, 239.0f, 22.0f, 0xFFFFCF70, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(400.0f, 200.0f, 130.0f, 0xFFB898FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 90.0f, 80.0f, 0xFFFFC890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 356.0f, 62.4f, 0xFFFF9A60, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(150.0f, 50.0f, 0xFFFF9A60, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 50.0f, 0xFFFF9A60, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(690.0f, 50.0f, 0xFFFF9A60, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(400.0f, 200.0f, 0xFFB898FF, 0.5f, 585.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(150.0f, 90.0f, 0xFFFFC890, 0.4f, 360.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(700.0f, 356.0f, 0xFFFF9A60, 0.4f, 260.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 10, 250.0f, 120.0f, 600.0f, 330.0f, 0xFFC8A8FF, 0xFFFFC890, 1.3f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD8B0, 0xFFFFD8B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 250.0f, 80.0f, 330.0f, 250.0f, 0xFFB898FF, 0xFFB898FF, 1, 0.1f, 3, 6.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFE8FF, 0xFFDFE8FF, 26, 0.9f, 2, 6.0f, false, false),
            ),
)

private fun pato_cacador_lazer(): CenarioDef = def(
    "pato_cacador", Ambiente.LAZER, "lazer", 0xFF0A0A28L, 0xFF3A2A68L, 0xFFC8A8FFL, 0xFF0E0A22L,
    listOf(0xFF3A3A52L, 0xFF6A6A8AL, 0xFF2A2A44L, 0xFF3A2A2AL, 0xFFAAB4C4L, 0xFFD8A850L, 0xFFFFC890L, 0xFFFF9A60L),
    listOf(
                lz(190.0f, 271.2f, 30.0f, 0xFFFFC890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 271.2f, 30.0f, 0xFFFFC890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 276.0f, 90.0f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 276.0f, 90.0f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 330.0f, 120.0f, 0xFFC8A8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 333.4f, 30.0f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 333.4f, 30.0f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(190.0f, 271.2f, 0xFFFFC890, 0.2f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(600.0f, 271.2f, 0xFFFFC890, 0.2f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(190.0f, 276.0f, 0xFFFFC890, 0.5f, 405.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(600.0f, 276.0f, 0xFFFFC890, 0.5f, 405.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(440.0f, 330.0f, 0xFFC8A8FF, 0.4f, 540.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(290.0f, 333.4f, 0xFFFFC890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(760.0f, 333.4f, 0xFFFFC890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 22, 24.0f, 100.0f, 1000.0f, 400.0f, 0xFFC8A8FF, 0xFFFFE8C0, 1.5f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 16, 0.0f, 0.0f, 1024.0f, 260.0f, 0xFFA07AD8, 0xFFD8B8F8, 1.8f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 26, 0.0f, 80.0f, 1024.0f, 390.0f, 0xFFC8A8FF, 0xFFC8A8FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 280.0f, 0xFFDFE8FF, 0xFFDFE8FF, 34, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 250.0f, 768.0f, 60.0f, 0xFF7A5AB8, 0xFF7A5AB8, 3, 0.3f, 5, 60.0f, false, false),
            ),
)

private fun pato_cacador_casa(): CenarioDef = def(
    "pato_cacador", Ambiente.CASA, "casa", 0xFF0A0A28L, 0xFF3A2A68L, 0xFFFFC890L, 0xFF0E0A22L,
    listOf(0xFF3A3A52L, 0xFF6A6A8AL, 0xFF2A2A44L, 0xFF3A2A2AL, 0xFFAAB4C4L, 0xFFD8A850L, 0xFFFFC890L, 0xFFFF9A60L),
    listOf(
                lz(270.0f, 170.0f, 140.0f, 0xFFB898FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(645.0f, 195.0f, 100.0f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 356.0f, 62.4f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(220.0f, 344.0f, 30.0f, 0xFFFF9A50, 0.5f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(270.0f, 170.0f, 0xFFB898FF, 0.6f, 630.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(645.0f, 195.0f, 0xFFFFC890, 0.6f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(640.0f, 356.0f, 0xFFFFC890, 0.5f, 260.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(220.0f, 344.0f, 0xFFFF9A50, 0.5f, 195.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 10, 40.0f, 60.0f, 500.0f, 300.0f, 0xFFA07AD8, 0xFFD8B8F8, 1.8f, 9.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 40.0f, 100.0f, 500.0f, 330.0f, 0xFFC8A8FF, 0xFFFFE8C0, 1.3f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 6, 200.0f, 280.0f, 240.0f, 330.0f, 0xFFFFC060, 0xFFFF8030, 1.0f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 40.0f, 70.0f, 460.0f, 250.0f, 0xFFB898FF, 0xFFB898FF, 1, 0.1f, 3, 6.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFE8FF, 0xFFDFE8FF, 26, 0.9f, 3, 6.0f, false, false),
            ),
)

private fun pato_cacador_comer(): CenarioDef = def(
    "pato_cacador", Ambiente.COMER, "comer", 0xFF0A0A28L, 0xFF3A2A68L, 0xFFFFC890L, 0xFF0E0A22L,
    listOf(0xFF3A3A52L, 0xFF6A6A8AL, 0xFF2A2A44L, 0xFF3A2A2AL, 0xFFAAB4C4L, 0xFFD8A850L, 0xFFFFC890L, 0xFFFF9A60L),
    listOf(
                lz(0.0f, 59.0f, 25.6f, 0xFFFF9A60, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(224.0f, 76.5f, 25.6f, 0xFFFF9A60, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(448.0f, 80.3f, 25.6f, 0xFFFF9A60, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(672.0f, 67.4f, 25.6f, 0xFFFF9A60, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 265.0f, 100.0f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 265.0f, 100.0f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 230.0f, 130.0f, 0xFFB898FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(540.0f, 339.9f, 30.0f, 0xFFFFC890, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(0.0f, 59.0f, 0xFFFF9A60, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(224.0f, 76.5f, 0xFFFF9A60, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(448.0f, 80.3f, 0xFFFF9A60, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(672.0f, 67.4f, 0xFFFF9A60, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(150.0f, 265.0f, 0xFFFFC890, 0.6f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(600.0f, 265.0f, 0xFFFFC890, 0.6f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(380.0f, 230.0f, 0xFFB898FF, 0.4f, 585.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(540.0f, 339.9f, 0xFFFFC890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 10, 230.0f, 250.0f, 400.0f, 330.0f, 0xFFF4F0E8, 0xFFF4F0E8, 2.0f, 5.0f, false, 0.5f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 260.0f, 0xFFA07AD8, 0xFFD8B8F8, 1.8f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 12, 24.0f, 100.0f, 1000.0f, 400.0f, 0xFFC8A8FF, 0xFFFFE8C0, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 300.0f, 330.0f, 60.0f, 10.0f, 0xFFF4F0E8, 0xFFF4F0E8, 4, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 260.0f, 0xFFDFE8FF, 0xFFDFE8FF, 30, 0.9f, 4, 6.0f, false, false),
            ),
)

private fun pato_chapeu_palha_trabalho(): CenarioDef = def(
    "pato_chapeu_palha", Ambiente.TRABALHO, "trabalho", 0xFF3A98E0L, 0xFFC8ECFFL, 0xFFFFF0B0L, 0xFF1A3A58L,
    listOf(0xFF8A7A5AL, 0xFFC8B890L, 0xFFE8D090L, 0xFFA86A38L, 0xFF5A5A6AL, 0xFFF0C040L, 0xFFFFF0B0L, 0xFFFFB050L),
    listOf(
                lz(65.0f, 252.0f, 60.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 170.0f, 220.0f, 0xFFFFF8D0, 0.7f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 344.8f, 30.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(65.0f, 252.0f, 0xFFFFE8A0, 0.3f, 270.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(384.0f, 170.0f, 0xFFFFF8D0, 0.7f, 990.0f, 160.0f, 0.1f, true, P.FUNDO),
                fl(640.0f, 344.8f, 0xFFFFE0A0, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 34, 0.0f, 160.0f, 1024.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 100.0f, 1024.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.4f, 7.0f, false, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 110.0f, 0xFFFFFFFF, 0xFFFFFFFF, 5, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 5, 50.0f, false, false),
            ),
)

private fun pato_chapeu_palha_lazer(): CenarioDef = def(
    "pato_chapeu_palha", Ambiente.LAZER, "lazer", 0xFF3A98E0L, 0xFFC8ECFFL, 0xFFFFF0B0L, 0xFF1A3A58L,
    listOf(0xFF8A7A5AL, 0xFFC8B890L, 0xFFE8D090L, 0xFFA86A38L, 0xFF5A5A6AL, 0xFFF0C040L, 0xFFFFF0B0L, 0xFFFFB050L),
    listOf(
                lz(400.0f, 120.0f, 220.0f, 0xFFFFF8D0, 0.7f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 280.0f, 100.0f, 0xFFC8F8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 330.0f, 70.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(62.9f, 271.3f, 56.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 286.0f, 56.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(337.1f, 271.3f, 56.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(461.4f, 271.3f, 56.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(590.0f, 286.0f, 56.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(718.6f, 271.3f, 56.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(250.0f, 314.0f, 70.0f, 0xFFFF9A3A, 0.5f, TipoLuz.CHAMA, P.MEIO),
                lz(700.0f, 314.0f, 70.0f, 0xFFFF9A3A, 0.5f, TipoLuz.CHAMA, P.MEIO),
                lz(36.0f, 318.0f, 70.0f, 0xFFFF9A3A, 0.5f, TipoLuz.CHAMA, P.MEIO),
                lz(880.0f, 368.0f, 46.0f, 0xFFFFB050, 0.7f, TipoLuz.BRASA, P.MEIO),
                lz(720.0f, 332.0f, 44.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 120.0f, 0xFFFFF8D0, 0.7f, 990.0f, 170.0f, 0.1f, true, P.FUNDO),
                fl(400.0f, 280.0f, 0xFFC8F8FF, 0.3f, 450.0f, 80.0f, 0.1f, false, P.FUNDO),
                fl(720.0f, 330.0f, 0xFFFFD890, 0.4f, 315.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(62.9f, 271.3f, 0xFFFFD890, 0.3f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(337.1f, 271.3f, 0xFFFFD890, 0.3f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(461.4f, 271.3f, 0xFFFFD890, 0.3f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(718.6f, 271.3f, 0xFFFFD890, 0.3f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(250.0f, 314.0f, 0xFFFF9A3A, 0.5f, 385.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(700.0f, 314.0f, 0xFFFF9A3A, 0.5f, 385.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(36.0f, 318.0f, 0xFFFF9A3A, 0.5f, 385.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(880.0f, 368.0f, 0xFFFFB050, 0.9f, 322.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(720.0f, 332.0f, 0xFFFFE0A0, 0.3f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF4AA850, 0xFF8AD070, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 40, 0.0f, 200.0f, 1024.0f, 390.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 60.0f, 1024.0f, 330.0f, 0xFF58C060, 0xFFE8E040, 1.1f, 9.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 110.0f, 0xFFFFFFFF, 0xFFFFFFFF, 5, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 180.0f, 0.0f, 80.0f, 320.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 6, 50.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 40.0f, 6.0f, 100.0f, 0xFF1A3A2A, 0xFF1A3A2A, 5, 0.8f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 280.0f, 270.0f, 420.0f, 100.0f, 0xFFFFE8A0, 0xFFFFE8A0, 10, 0.7f, 5, 8.0f, false, true),
            ),
)

private fun pato_chapeu_palha_casa(): CenarioDef = def(
    "pato_chapeu_palha", Ambiente.CASA, "casa", 0xFF3A98E0L, 0xFFC8ECFFL, 0xFFFFF0B0L, 0xFF3A2410L,
    listOf(0xFF8A7A5AL, 0xFFC8B890L, 0xFFE8D090L, 0xFFA86A38L, 0xFF5A5A6AL, 0xFFF0C040L, 0xFFFFF0B0L, 0xFFFFB050L),
    listOf(
                lz(220.0f, 80.0f, 35.2f, 0xFFFFD070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 70.0f, 35.2f, 0xFFFFD070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(370.0f, 348.1f, 30.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(220.0f, 80.0f, 0xFFFFD070, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 70.0f, 0xFFFFD070, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(370.0f, 348.1f, 0xFFFFE0A0, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 110.0f, 90.0f, 60.0f, 250.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 90.0f, 60.0f, 250.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 4, 6.0f, false, false),
            ),
)

private fun pato_chapeu_palha_comer(): CenarioDef = def(
    "pato_chapeu_palha", Ambiente.COMER, "comer", 0xFF3A98E0L, 0xFFC8ECFFL, 0xFFFFF0B0L, 0xFF3A2410L,
    listOf(0xFF8A7A5AL, 0xFFC8B890L, 0xFFE8D090L, 0xFFA86A38L, 0xFF5A5A6AL, 0xFFF0C040L, 0xFFFFF0B0L, 0xFFFFB050L),
    listOf(
                lz(120.0f, 150.0f, 100.0f, 0xFFFFF8D0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 150.0f, 100.0f, 0xFFFFF8D0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 344.4f, 90.0f, 0xFFFF8A2A, 0.8f, TipoLuz.BRASA, P.MEIO),
                lz(250.0f, 372.0f, 30.8f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(250.0f, 349.4f, 41.8f, 0xFFD8A040, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(120.0f, 150.0f, 0xFFFFF8D0, 0.4f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(650.0f, 150.0f, 0xFFFFF8D0, 0.4f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(130.0f, 344.4f, 0xFFFF8A2A, 0.9f, 650.0f, 40.0f, 0.9f, false, P.MEIO),
                fl(250.0f, 349.4f, 0xFFD8A040, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 12, 90.0f, 270.0f, 170.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 80.0f, 1024.0f, 370.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 250.0f, 330.0f, 60.0f, 10.0f, 0xFFF0F0F0, 0xFFF0F0F0, 5, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 120.0f, 90.0f, 60.0f, 250.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 3, 6.0f, false, false),
            ),
)

private fun pato_classico_trabalho(): CenarioDef = def(
    "pato_classico", Ambiente.TRABALHO, "trabalho", 0xFF8A3A2AL, 0xFF8A6A3AL, 0xFFFFE8A0L, 0xFF2A1A10L,
    listOf(0xFF8A8A7AL, 0xFFB8B8A0L, 0xFF6A9A3AL, 0xFF7A4A2AL, 0xFF7A7A82L, 0xFFE8C050L, 0xFFFFF0B0L, 0xFFFFB050L),
    listOf(
                lz(260.0f, 160.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 160.0f, 32.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 180.0f, 170.0f, 0xFFFFE8A0, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(250.0f, 328.0f, 44.0f, 0xFFFFE8A0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(310.0f, 329.0f, 40.0f, 0xFFFFD070, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(260.0f, 160.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 160.0f, 0xFFFFCF70, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(384.0f, 180.0f, 0xFFFFE8A0, 0.7f, 765.0f, 100.0f, 0.1f, true, P.FUNDO),
                fl(250.0f, 328.0f, 0xFFFFE8A0, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(310.0f, 329.0f, 0xFFFFD070, 0.4f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 80.0f, 1024.0f, 370.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 10, 0.0f, 0.0f, 1024.0f, 120.0f, 0xFFD8B848, 0xFFF0D070, 1.6f, 9.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 40.0f, 110.0f, 300.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 250.0f, 330.0f, 40.0f, 10.0f, 0xFFFFE8B0, 0xFFFFE8B0, 4, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun pato_classico_lazer(): CenarioDef = def(
    "pato_classico", Ambiente.LAZER, "lazer", 0xFF5AB0E8L, 0xFFC8E0A0L, 0xFFFFF0B0L, 0xFF1A3A1AL,
    listOf(0xFF8A8A7AL, 0xFFB8B8A0L, 0xFF6A9A3AL, 0xFF7A4A2AL, 0xFF7A7A82L, 0xFFE8C050L, 0xFFFFF0B0L, 0xFFFFB050L),
    listOf(
                lz(384.0f, 110.0f, 200.0f, 0xFFFFF4C0, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 300.0f, 80.0f, 0xFFFFD070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(760.0f, 342.0f, 44.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 342.0f, 44.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 110.0f, 0xFFFFF4C0, 0.7f, 900.0f, 160.0f, 0.1f, true, P.FUNDO),
                fl(130.0f, 300.0f, 0xFFFFD070, 0.4f, 360.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(760.0f, 342.0f, 0xFFFFD890, 0.4f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(880.0f, 342.0f, 0xFFFFD890, 0.4f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 40, 0.0f, 120.0f, 1024.0f, 420.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A2A, 0xFF2A4A2A, 5, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 5, 45.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 200.0f, 0.0f, 70.0f, 300.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1, 0.2f, 2, 6.0f, false, false),
            ),
)

private fun pato_classico_casa(): CenarioDef = def(
    "pato_classico", Ambiente.CASA, "casa", 0xFFE8D8A8L, 0xFF9A6A3AL, 0xFFFFE8A0L, 0xFF2A1A10L,
    listOf(0xFF8A8A7AL, 0xFFB8B8A0L, 0xFF6A9A3AL, 0xFF7A4A2AL, 0xFF7A7A82L, 0xFFE8C050L, 0xFFFFF0B0L, 0xFFFFB050L),
    listOf(
                lz(385.0f, 170.0f, 150.0f, 0xFFFFF0B0, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 250.0f, 90.0f, 0xFFFFC060, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 262.0f, 90.0f, 0xFFFF9A40, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(760.0f, 294.0f, 142.5f, 0xFFFF9040, 0.5f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(385.0f, 170.0f, 0xFFFFF0B0, 0.6f, 675.0f, 100.0f, 0.1f, true, P.FUNDO),
                fl(120.0f, 250.0f, 0xFFFFC060, 0.6f, 405.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(700.0f, 262.0f, 0xFFFF9A40, 0.6f, 405.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(760.0f, 294.0f, 0xFFFF9040, 0.9f, 480.0f, 85.0f, 1.0f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 700.0f, 270.0f, 820.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 340.0f, 70.0f, 100.0f, 270.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1, 0.3f, 3, 6.0f, false, false),
            ),
)

private fun pato_classico_comer(): CenarioDef = def(
    "pato_classico", Ambiente.COMER, "comer", 0xFF5AB0E8L, 0xFFC8E0A0L, 0xFFFFF0B0L, 0xFF1A3A1AL,
    listOf(0xFF8A8A7AL, 0xFFB8B8A0L, 0xFF6A9A3AL, 0xFF7A4A2AL, 0xFF7A7A82L, 0xFFE8C050L, 0xFFFFF0B0L, 0xFFFFB050L),
    listOf(
                lz(400.0f, 90.0f, 200.0f, 0xFFFFE8A0, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(280.0f, 220.0f, 110.0f, 0xFFFFE090, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(760.0f, 262.0f, 90.0f, 0xFFFFC060, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 300.0f, 80.0f, 0xFFFFD070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(760.0f, 342.0f, 44.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 90.0f, 0xFFFFE8A0, 0.7f, 900.0f, 160.0f, 0.1f, true, P.FUNDO),
                fl(280.0f, 220.0f, 0xFFFFE090, 0.6f, 495.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(760.0f, 262.0f, 0xFFFFC060, 0.6f, 405.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(560.0f, 300.0f, 0xFFFFD070, 0.4f, 360.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(760.0f, 342.0f, 0xFFFFD890, 0.4f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 36, 0.0f, 120.0f, 1024.0f, 400.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A2A, 0xFF2A4A2A, 4, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 7, 45.0f, false, false),
            ),
)

private fun pato_cosmico_trabalho(): CenarioDef = def(
    "pato_cosmico", Ambiente.TRABALHO, "trabalho", 0xFF04041AL, 0xFF1E3A7AL, 0xFFBFE8FFL, 0xFF0A1448L,
    listOf(0xFF1E3A6AL, 0xFF4A7AB0L, 0xFF2A5A8AL, 0xFF3A5A7AL, 0xFF8AB0D8L, 0xFFFFD878L, 0xFFBFE8FFL, 0xFFFF9AD8L),
    listOf(
                lz(90.0f, 150.0f, 96.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(690.0f, 150.0f, 96.0f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 30.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 30.0f, 24.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 150.0f, 160.0f, 0xFF8AB8FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 326.0f, 44.0f, 0xFFFF9AD8, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 296.0f, 78.2f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 328.0f, 44.0f, 0xFF7FE8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(620.0f, 292.0f, 48.0f, 0xFFFF8AD0, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(90.0f, 150.0f, 0xFF7FE8FF, 0.3f, 220.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(690.0f, 150.0f, 0xFFFF9AD8, 0.3f, 220.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(330.0f, 30.0f, 0xFF7FE8FF, 0.3f, 220.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(440.0f, 30.0f, 0xFF7FE8FF, 0.3f, 220.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(384.0f, 150.0f, 0xFF8AB8FF, 0.6f, 720.0f, 100.0f, 0.1f, false, P.FUNDO),
                fl(300.0f, 326.0f, 0xFFFF9AD8, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(760.0f, 296.0f, 0xFFFFD070, 0.6f, 430.1f, 30.0f, 0.3f, false, P.MEIO),
                fl(880.0f, 328.0f, 0xFF7FE8FF, 0.6f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(620.0f, 292.0f, 0xFFFF8AD0, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFCFE8FF, 0xFFCFE8FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 8, 150.0f, 330.0f, 900.0f, 400.0f, 0xFF7FE8FF, 0xFFFF9AD8, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 40, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 40.0f, 30.0f, 380.0f, 130.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.9f, 3, 14.0f, false, false),
            ),
)

private fun pato_cosmico_lazer(): CenarioDef = def(
    "pato_cosmico", Ambiente.LAZER, "lazer", 0xFF04041AL, 0xFF1E3A7AL, 0xFFBFE8FFL, 0xFF0A1448L,
    listOf(0xFF1E3A6AL, 0xFF4A7AB0L, 0xFF2A5A8AL, 0xFF3A5A7AL, 0xFF8AB0D8L, 0xFFFFD878L, 0xFFBFE8FFL, 0xFFFF9AD8L),
    listOf(
                lz(380.0f, 254.0f, 120.0f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 150.0f, 200.0f, 0xFFFF9AC8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 256.0f, 96.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(940.0f, 271.0f, 84.0f, 0xFFFF8AD0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 404.0f, 31.2f, 0xFFFF8AD0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(450.0f, 422.0f, 36.4f, 0xFFBFE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(590.0f, 414.0f, 33.8f, 0xFFFFD0F0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 426.0f, 28.6f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 332.0f, 44.8f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(604.0f, 368.0f, 30.0f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 254.0f, 0xFFFF9AD8, 0.3f, 220.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(380.0f, 150.0f, 0xFFFF9AC8, 0.5f, 900.0f, 140.0f, 0.1f, false, P.FUNDO),
                fl(120.0f, 256.0f, 0xFF7FE8FF, 0.5f, 300.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(940.0f, 271.0f, 0xFFFF8AD0, 0.5f, 300.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(880.0f, 332.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 60, 0.0f, 120.0f, 1024.0f, 400.0f, 0xFFCFE8FF, 0xFFCFE8FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 14, 24.0f, 200.0f, 1000.0f, 400.0f, 0xFFFF9AD8, 0xFF7FE8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 320.0f, 0xFFDFE8FF, 0xFFDFE8FF, 45, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.FUNDO, 40.0f, 20.0f, 500.0f, 160.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.9f, 4, 12.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 100.0f, 230.0f, 600.0f, 60.0f, 0xFFCFE8FF, 0xFFCFE8FF, 8, 0.9f, 3, 6.0f, false, false),
            ),
)

private fun pato_cosmico_casa(): CenarioDef = def(
    "pato_cosmico", Ambiente.CASA, "casa", 0xFF04041AL, 0xFF1E3A7AL, 0xFFFF9AD8L, 0xFF0A1448L,
    listOf(0xFF1E3A6AL, 0xFF4A7AB0L, 0xFF2A5A8AL, 0xFF3A5A7AL, 0xFF8AB0D8L, 0xFFFFD878L, 0xFFBFE8FFL, 0xFFFF9AD8L),
    listOf(
                lz(90.0f, 90.0f, 28.8f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 140.0f, 28.8f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(660.0f, 100.0f, 28.8f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(690.0f, 150.0f, 28.8f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(90.0f, 140.0f, 84.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 160.0f, 200.0f, 0xFFFF9AC8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(340.0f, 332.0f, 44.0f, 0xFFFF9AD8, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(90.0f, 262.0f, 44.8f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(910.0f, 303.0f, 60.0f, 0xFFFF8AD0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(489.5f, 87.0f, 20.0f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(504.5f, 87.0f, 20.0f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(519.5f, 87.0f, 20.0f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(534.5f, 87.0f, 20.0f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(100.0f, 375.0f, 22.0f, 0xFFFFCF70, 0.2f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(90.0f, 90.0f, 0xFFFF9AD8, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(120.0f, 140.0f, 0xFFFF9AD8, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(660.0f, 100.0f, 0xFFFF9AD8, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(690.0f, 150.0f, 0xFFFF9AD8, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(90.0f, 140.0f, 0xFF7FE8FF, 0.3f, 220.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(384.0f, 160.0f, 0xFFFF9AC8, 0.4f, 900.0f, 120.0f, 0.1f, false, P.FUNDO),
                fl(340.0f, 332.0f, 0xFFFF9AD8, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(90.0f, 262.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(910.0f, 303.0f, 0xFFFF8AD0, 0.5f, 300.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFC8F0, 0xFFFFC8F0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 100.0f, 200.0f, 400.0f, 340.0f, 0xFFFF9AD8, 0xFF7FE8FF, 1.3f, 10.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFDFE8FF, 0xFFDFE8FF, 40, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 30.0f, 40.0f, 400.0f, 140.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.9f, 5, 16.0f, false, false),
            ),
)

private fun pato_cosmico_comer(): CenarioDef = def(
    "pato_cosmico", Ambiente.COMER, "comer", 0xFF04041AL, 0xFF1E3A7AL, 0xFFBFE8FFL, 0xFF0A1448L,
    listOf(0xFF1E3A6AL, 0xFF4A7AB0L, 0xFF2A5A8AL, 0xFF3A5A7AL, 0xFF8AB0D8L, 0xFFFFD878L, 0xFFBFE8FFL, 0xFFFF9AD8L),
    listOf(
                lz(540.0f, 220.0f, 105.0f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(80.0f, 270.0f, 35.2f, 0xFFFF9AD8, 0.7f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 270.0f, 35.2f, 0xFFFF9AD8, 0.7f, TipoLuz.PULSO, P.FUNDO),
                lz(280.0f, 150.0f, 180.0f, 0xFFFF9AC8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 282.0f, 48.4f, 0xFFFF9AD8, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(920.0f, 282.0f, 48.4f, 0xFF7FE8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(230.0f, 312.0f, 41.6f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(790.0f, 302.0f, 44.8f, 0xFFFF8AD0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(170.0f, 406.0f, 28.6f, 0xFFFFD0F0, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(540.0f, 220.0f, 0xFF7FE8FF, 0.3f, 220.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(80.0f, 270.0f, 0xFFFF9AD8, 0.8f, 193.6f, 30.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 270.0f, 0xFFFF9AD8, 0.8f, 193.6f, 30.0f, 0.3f, false, P.FUNDO),
                fl(280.0f, 150.0f, 0xFFFF9AC8, 0.4f, 810.0f, 120.0f, 0.1f, false, P.FUNDO),
                fl(110.0f, 282.0f, 0xFFFF9AD8, 0.8f, 266.2f, 30.0f, 0.3f, false, P.MEIO),
                fl(920.0f, 282.0f, 0xFF7FE8FF, 0.8f, 266.2f, 30.0f, 0.3f, false, P.MEIO),
                fl(230.0f, 312.0f, 0xFF7FE8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(790.0f, 302.0f, 0xFFFF8AD0, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 50, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFCFE8FF, 0xFFCFE8FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 12, 24.0f, 200.0f, 1000.0f, 400.0f, 0xFFFF9AD8, 0xFF7FE8FF, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 320.0f, 0xFFDFE8FF, 0xFFDFE8FF, 45, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.FUNDO, 60.0f, 20.0f, 450.0f, 150.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.9f, 6, 13.0f, false, false),
            ),
)

private fun pato_detetive_trabalho(): CenarioDef = def(
    "pato_detetive", Ambiente.TRABALHO, "trabalho", 0xFF2E4A58L, 0xFF4A3626L, 0xFFFFC860L, 0xFF080C18L,
    listOf(0xFF2A3A4AL, 0xFF5A6A7AL, 0xFF2A2A34L, 0xFF4A3022L, 0xFF6A7A8AL, 0xFFC8A050L, 0xFFFFCF70L, 0xFFFFB050L),
    listOf(
                lz(340.0f, 140.0f, 160.0f, 0xFF7AA8E0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 130.0f, 90.0f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 323.0f, 40.0f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 54.0f, 90.0f, 0xFFFFD070, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(340.0f, 140.0f, 0xFF7AA8E0, 0.3f, 300.0f, 80.0f, 0.2f, false, P.FUNDO),
                fl(130.0f, 130.0f, 0xFFFFCF70, 0.3f, 405.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(150.0f, 323.0f, 0xFFFFCF70, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(470.0f, 54.0f, 0xFFFFD070, 0.6f, 360.0f, 60.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 100.0f, 270.0f, 190.0f, 330.0f, 0xFFC8D8E8, 0xFFC8D8E8, 1.6f, 5.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 250.0f, 54.0f, 180.0f, 260.0f, 0xFFFFC860, 0xFFFFC860, 1, 0.1f, 3, 6.0f, false, false),
            ),
)

private fun pato_detetive_lazer(): CenarioDef = def(
    "pato_detetive", Ambiente.LAZER, "lazer", 0xFF0A1020L, 0xFF243452L, 0xFF7AA8E0L, 0xFF080C18L,
    listOf(0xFF2A3A4AL, 0xFF5A6A7AL, 0xFF2A2A34L, 0xFF4A3022L, 0xFF6A7A8AL, 0xFFC8A050L, 0xFFFFCF70L, 0xFFFFB050L),
    listOf(
                lz(165.0f, 110.0f, 99.0f, 0xFFFF3A5A, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(555.0f, 137.0f, 77.0f, 0xFF3AD8FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(702.0f, 88.0f, 40.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 110.0f, 120.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 140.0f, 110.0f, 0xFF3AD8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(280.0f, 354.7f, 50.0f, 0xFFFFE8A0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(760.0f, 344.0f, 54.0f, 0xFFFF8A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(165.0f, 110.0f, 0xFFFF3A5A, 0.5f, 260.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(555.0f, 137.0f, 0xFF3AD8FF, 0.4f, 260.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(702.0f, 88.0f, 0xFFFF3A5A, 0.3f, 220.0f, 100.0f, 0.5f, false, P.FUNDO),
                fl(130.0f, 110.0f, 0xFFFF3A5A, 0.4f, 540.0f, 100.0f, 0.1f, false, P.FUNDO),
                fl(560.0f, 140.0f, 0xFF3AD8FF, 0.3f, 495.0f, 100.0f, 0.1f, false, P.FUNDO),
                fl(280.0f, 354.7f, 0xFFFFE8A0, 0.4f, 240.0f, 50.0f, 0.2f, false, P.MEIO),
                fl(760.0f, 344.0f, 0xFFFF8A30, 0.6f, 320.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 8, 780.0f, 250.0f, 900.0f, 330.0f, 0xFFC8D8E8, 0xFFC8D8E8, 1.8f, 5.0f, false, 0.3f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 390.0f, 0xFFB8D0F0, 0xFFB8D0F0, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 120.0f, 0xFF2A3A58, 0xFF2A3A58, 3, 0.8f, 5, 55.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 840.0f, 330.0f, 100.0f, 14.0f, 0xFFB8C8D8, 0xFFB8C8D8, 4, 0.2f, 6, 6.0f, false, false),
            ),
)

private fun pato_detetive_casa(): CenarioDef = def(
    "pato_detetive", Ambiente.CASA, "casa", 0xFF2A4A3AL, 0xFF40302AL, 0xFFFFC860L, 0xFF080C18L,
    listOf(0xFF2A3A4AL, 0xFF5A6A7AL, 0xFF2A2A34L, 0xFF4A3022L, 0xFF6A7A8AL, 0xFFC8A050L, 0xFFFFCF70L, 0xFFFFB050L),
    listOf(
                lz(160.0f, 160.0f, 150.0f, 0xFFFF3A5A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(940.0f, 330.0f, 40.0f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 54.0f, 80.0f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(160.0f, 160.0f, 0xFFFF3A5A, 0.5f, 300.0f, 80.0f, 0.5f, false, P.FUNDO),
                fl(940.0f, 330.0f, 0xFFFFCF70, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(520.0f, 54.0f, 0xFFFFCF70, 0.5f, 320.0f, 60.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 90.0f, 70.0f, 140.0f, 260.0f, 0xFFFF3A5A, 0xFFFF3A5A, 1, 0.1f, 3, 6.0f, false, false),
            ),
)

private fun pato_detetive_comer(): CenarioDef = def(
    "pato_detetive", Ambiente.COMER, "comer", 0xFFC8C0A8L, 0xFF2A2A36L, 0xFFFFD8A0L, 0xFF0A1020L,
    listOf(0xFF2A3A4AL, 0xFF5A6A7AL, 0xFF2A2A34L, 0xFF4A3022L, 0xFF6A7A8AL, 0xFFC8A050L, 0xFFFFCF70L, 0xFFFFB050L),
    listOf(
                lz(520.0f, 77.0f, 132.0f, 0xFFFF4A6A, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(210.0f, 66.0f, 80.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 66.0f, 80.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(570.0f, 66.0f, 80.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 110.0f, 120.0f, 0xFFB8D0F0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(60.0f, 331.6f, 48.0f, 0xFFFFA850, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(520.0f, 77.0f, 0xFFFF4A6A, 0.5f, 260.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(210.0f, 66.0f, 0xFFFFE0A0, 0.3f, 320.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(330.0f, 66.0f, 0xFFFFE0A0, 0.3f, 320.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(570.0f, 66.0f, 0xFFFFE0A0, 0.3f, 320.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(120.0f, 110.0f, 0xFFB8D0F0, 0.3f, 540.0f, 80.0f, 0.1f, false, P.FUNDO),
                fl(60.0f, 331.6f, 0xFFFFA850, 0.3f, 200.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 6, 900.0f, 280.0f, 960.0f, 330.0f, 0xFFF4F0E8, 0xFFF4F0E8, 1.4f, 5.0f, false, 0.3f, P.MEIO),
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8C0, 0xFFFFE8C0, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 40.0f, 40.0f, 300.0f, 260.0f, 0xFFB8D0F0, 0xFFB8D0F0, 1, 0.1f, 4, 6.0f, false, false),
            ),
)

private fun pato_espadachim_trabalho(): CenarioDef = def(
    "pato_espadachim", Ambiente.TRABALHO, "trabalho", 0xFF7A5A38L, 0xFFB88A50L, 0xFFFFE8B0L, 0xFF2A1A10L,
    listOf(0xFF6A6A62L, 0xFF9A9A8AL, 0xFFC89A58L, 0xFF5A3A22L, 0xFFC8D0DCL, 0xFFD8B04AL, 0xFFFFE8B0L, 0xFFFFB870L),
    listOf(
                lz(153.0f, 170.0f, 110.0f, 0xFFFFD8A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(615.0f, 170.0f, 110.0f, 0xFFFFD8A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 40.0f, 35.2f, 0xFFFF9A50, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 40.0f, 35.2f, 0xFFFF9A50, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 355.0f, 59.8f, 0xFFFFE0A0, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(153.0f, 170.0f, 0xFFFFD8A0, 0.6f, 495.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(615.0f, 170.0f, 0xFFFFD8A0, 0.6f, 495.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(160.0f, 40.0f, 0xFFFF9A50, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(610.0f, 40.0f, 0xFFFF9A50, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 355.0f, 0xFFFFE0A0, 0.4f, 260.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 100.0f, 80.0f, 90.0f, 240.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 500.0f, 80.0f, 90.0f, 240.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 4, 6.0f, false, false),
            ),
)

private fun pato_espadachim_lazer(): CenarioDef = def(
    "pato_espadachim", Ambiente.LAZER, "lazer", 0xFF6A98D0L, 0xFFF8D8B8L, 0xFFFFE8B0L, 0xFF2A2A4AL,
    listOf(0xFF6A6A62L, 0xFF9A9A8AL, 0xFFC89A58L, 0xFF5A3A22L, 0xFFC8D0DCL, 0xFFD8B04AL, 0xFFFFE8B0L, 0xFFFFB870L),
    listOf(
                lz(212.0f, 279.4f, 30.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(540.0f, 279.4f, 30.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(744.0f, 279.4f, 30.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 240.0f, 140.0f, 0xFFFFF0C0, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 343.2f, 30.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(212.0f, 279.4f, 0xFFFFD890, 0.2f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(540.0f, 279.4f, 0xFFFFD890, 0.2f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(744.0f, 279.4f, 0xFFFFD890, 0.2f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(330.0f, 240.0f, 0xFFFFF0C0, 0.7f, 630.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(560.0f, 343.2f, 0xFFFFE0A0, 0.2f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 24, 0.0f, 0.0f, 1024.0f, 260.0f, 0xFFFFB8D0, 0xFFFFD8E8, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 30, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 6, 0.0f, 120.0f, 1024.0f, 380.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.3f, 7.0f, false, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 110.0f, 0xFF4A4A5A, 0xFF4A4A5A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFF0E0, 0xFFFFF0E0, 3, 0.7f, 5, 50.0f, false, false),
            ),
)

private fun pato_espadachim_casa(): CenarioDef = def(
    "pato_espadachim", Ambiente.CASA, "casa", 0xFF0A1030L, 0xFF2A3A60L, 0xFFFFCF80L, 0xFF0A1030L,
    listOf(0xFF6A6A62L, 0xFF9A9A8AL, 0xFFC89A58L, 0xFF5A3A22L, 0xFFC8D0DCL, 0xFFD8B04AL, 0xFFFFE8B0L, 0xFFFFB870L),
    listOf(
                lz(420.0f, 150.0f, 160.0f, 0xFFB8C8FF, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(100.0f, 190.0f, 70.0f, 0xFFFFCF80, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 355.0f, 65.0f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(432.0f, 373.0f, 22.0f, 0xFFFFCF70, 0.2f, TipoLuz.CHAMA, P.MEIO),
                lz(840.0f, 364.0f, 36.0f, 0xFFFF8A3A, 0.4f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(420.0f, 150.0f, 0xFFB8C8FF, 0.6f, 720.0f, 90.0f, 0.1f, false, P.FUNDO),
                fl(100.0f, 190.0f, 0xFFFFCF80, 0.3f, 315.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(300.0f, 355.0f, 0xFFFFCF80, 0.5f, 260.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(840.0f, 364.0f, 0xFFFF8A3A, 0.4f, 200.0f, 26.0f, 0.5f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 8, 260.0f, 100.0f, 500.0f, 330.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.3f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 260.0f, 70.0f, 240.0f, 250.0f, 0xFFA8B8FF, 0xFFA8B8FF, 1, 0.1f, 3, 6.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 260.0f, 0xFFDFE8FF, 0xFFDFE8FF, 26, 0.9f, 2, 6.0f, false, false),
            ),
)

private fun pato_espadachim_comer(): CenarioDef = def(
    "pato_espadachim", Ambiente.COMER, "comer", 0xFF4A4A90L, 0xFFFFD890L, 0xFFFFC080L, 0xFF3A2438L,
    listOf(0xFF6A6A62L, 0xFF9A9A8AL, 0xFFC89A58L, 0xFF5A3A22L, 0xFFC8D0DCL, 0xFFD8B04AL, 0xFFFFE8B0L, 0xFFFFB870L),
    listOf(
                lz(80.0f, 267.2f, 30.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 267.2f, 30.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 200.0f, 160.0f, 0xFFFFC890, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(116.7f, 81.3f, 25.6f, 0xFFFF7A40, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 97.0f, 25.6f, 0xFFFF7A40, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(886.7f, 83.7f, 25.6f, 0xFFFF7A40, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(160.0f, 120.0f, 38.4f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 120.0f, 38.4f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(840.0f, 364.0f, 36.0f, 0xFFFF8A3A, 0.4f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(80.0f, 267.2f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(700.0f, 267.2f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(330.0f, 200.0f, 0xFFFFC890, 0.6f, 720.0f, 120.0f, 0.1f, true, P.FUNDO),
                fl(116.7f, 81.3f, 0xFFFF7A40, 0.3f, 144.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(520.0f, 97.0f, 0xFFFF7A40, 0.3f, 144.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(886.7f, 83.7f, 0xFFFF7A40, 0.3f, 144.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(160.0f, 120.0f, 0xFFFF7A40, 0.3f, 216.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(880.0f, 120.0f, 0xFFFF7A40, 0.3f, 216.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(840.0f, 364.0f, 0xFFFF8A3A, 0.4f, 200.0f, 26.0f, 0.5f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 20, 0.0f, 0.0f, 1024.0f, 260.0f, 0xFFE8602A, 0xFFF0A050, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 26, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 540.0f, 320.0f, 60.0f, 10.0f, 0xFFF4F0E8, 0xFFF4F0E8, 4, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 100.0f, 0xFF4A2A3A, 0xFF4A2A3A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFF8A7A, 0xFFFF8A7A, 3, 0.7f, 6, 50.0f, false, false),
            ),
)

private fun pato_jason_trabalho(): CenarioDef = def(
    "pato_jason", Ambiente.TRABALHO, "trabalho", 0xFF04081AL, 0xFF2A4A68L, 0xFFFFD890L, 0xFF04081AL,
    listOf(0xFF3A4048L, 0xFF6A7A80L, 0xFF2A3A38L, 0xFF4A3424L, 0xFF7A828AL, 0xFFC8A050L, 0xFFFFD890L, 0xFFFF9A40L),
    listOf(
                lz(400.0f, 50.0f, 44.0f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(390.0f, 150.0f, 150.0f, 0xFF9AB8E8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(70.0f, 40.0f, 44.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 40.0f, 44.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 328.0f, 44.0f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 50.0f, 0xFFFFCF80, 0.4f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(390.0f, 150.0f, 0xFF9AB8E8, 0.5f, 675.0f, 90.0f, 0.1f, false, P.FUNDO),
                fl(70.0f, 40.0f, 0xFFFFCF80, 0.3f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 40.0f, 0xFFFFCF80, 0.3f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(160.0f, 328.0f, 0xFFFFCF80, 0.4f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 0.0f, 300.0f, 1024.0f, 400.0f, 0xFF8AB0B8, 0xFF8AB0B8, 2.0f, 8.0f, false, 0.2f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 80.0f, 120.0f, 250.0f, 0xFFC8D8E8, 0xFFC8D8E8, 1, 0.2f, 3, 6.0f, false, false),
            ),
)

private fun pato_jason_lazer(): CenarioDef = def(
    "pato_jason", Ambiente.LAZER, "lazer", 0xFF04081AL, 0xFF2A4A68L, 0xFFC8D8E8L, 0xFF04081AL,
    listOf(0xFF3A4048L, 0xFF6A7A80L, 0xFF2A3A38L, 0xFF4A3424L, 0xFF7A828AL, 0xFFC8A050L, 0xFFFFD890L, 0xFFFF9A40L),
    listOf(
                lz(616.0f, 205.2f, 72.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(60.0f, 270.0f, 44.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 270.0f, 44.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 270.0f, 44.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 270.0f, 44.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(340.0f, 110.0f, 160.0f, 0xFFC8D8E8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(702.0f, 332.0f, 44.0f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(850.0f, 332.0f, 44.0f, 0xFFFFCF80, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(616.0f, 205.2f, 0xFFFFD890, 0.5f, 240.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(60.0f, 270.0f, 0xFFFFCF80, 0.3f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 270.0f, 0xFFFFCF80, 0.3f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(470.0f, 270.0f, 0xFFFFCF80, 0.3f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 270.0f, 0xFFFFCF80, 0.3f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(340.0f, 110.0f, 0xFFC8D8E8, 0.6f, 720.0f, 140.0f, 0.1f, false, P.FUNDO),
                fl(702.0f, 332.0f, 0xFFFFCF80, 0.4f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(850.0f, 332.0f, 0xFFFFCF80, 0.3f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 12, 0.0f, 300.0f, 1024.0f, 420.0f, 0xFF8AB0B8, 0xFF8AB0B8, 2.2f, 8.0f, false, 0.2f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 400.0f, 0xFFC8FFE0, 0xFF8AFFC0, 1.3f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 220.0f, 768.0f, 60.0f, 0xFF8AB0B8, 0xFF8AB0B8, 3, 0.3f, 5, 60.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFE8FF, 0xFFDFE8FF, 26, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 100.0f, 3.0f, 90.0f, 0xFF050E16, 0xFF050E16, 2, 1.0f, 4, 6.0f, false, false),
            ),
)

private fun pato_jason_casa(): CenarioDef = def(
    "pato_jason", Ambiente.CASA, "casa", 0xFF4A3424L, 0xFF3A2A1CL, 0xFFFF9A50L, 0xFF04081AL,
    listOf(0xFF3A4048L, 0xFF6A7A80L, 0xFF2A3A38L, 0xFF4A3424L, 0xFF7A828AL, 0xFFC8A050L, 0xFFFFD890L, 0xFFFF9A40L),
    listOf(
                lz(340.0f, 80.0f, 44.0f, 0xFFFFCF80, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(155.0f, 150.0f, 110.0f, 0xFF9AB8E8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 290.6f, 180.5f, 0xFFFF9040, 0.5f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(340.0f, 80.0f, 0xFFFFCF80, 0.4f, 260.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(155.0f, 150.0f, 0xFF9AB8E8, 0.4f, 495.0f, 80.0f, 0.1f, false, P.FUNDO),
                fl(560.0f, 290.6f, 0xFFFF9040, 0.9f, 608.0f, 85.0f, 1.0f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 12, 500.0f, 280.0f, 620.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 16, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 90.0f, 80.0f, 100.0f, 250.0f, 0xFFC8D8E8, 0xFFC8D8E8, 1, 0.1f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 560.0f, 220.0f, 60.0f, 12.0f, 0xFF8A8078, 0xFF8A8078, 4, 0.2f, 6, 6.0f, false, false),
            ),
)

private fun pato_jason_comer(): CenarioDef = def(
    "pato_jason", Ambiente.COMER, "comer", 0xFF04081AL, 0xFF2A4A68L, 0xFFFF9A50L, 0xFF04081AL,
    listOf(0xFF3A4048L, 0xFF6A7A80L, 0xFF2A3A38L, 0xFF4A3424L, 0xFF7A828AL, 0xFFC8A050L, 0xFFFFD890L, 0xFFFF9A40L),
    listOf(
                lz(195.0f, 268.0f, 90.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(682.0f, 270.2f, 84.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(32.0f, 81.9f, 25.6f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(288.0f, 99.3f, 25.6f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(544.0f, 96.5f, 25.6f, 0xFFFFCF70, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 276.0f, 120.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(360.0f, 90.0f, 150.0f, 0xFFC8D8E8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 330.0f, 44.0f, 0xFFFFCF80, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(780.0f, 372.0f, 60.0f, 0xFFFF9A40, 0.8f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(195.0f, 268.0f, 0xFFFFD890, 0.5f, 240.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(682.0f, 270.2f, 0xFFFFD890, 0.5f, 240.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(32.0f, 81.9f, 0xFFFFCF70, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(288.0f, 99.3f, 0xFFFFCF70, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(544.0f, 96.5f, 0xFFFFCF70, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(385.0f, 276.0f, 0xFFFFD890, 0.4f, 540.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(360.0f, 90.0f, 0xFFC8D8E8, 0.4f, 675.0f, 140.0f, 0.1f, false, P.FUNDO),
                fl(400.0f, 330.0f, 0xFFFFCF80, 0.4f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(780.0f, 372.0f, 0xFFFF9A40, 0.9f, 420.0f, 15.0f, 0.9f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 14, 740.0f, 280.0f, 820.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 10, 0.0f, 300.0f, 1024.0f, 420.0f, 0xFF8AB0B8, 0xFF8AB0B8, 2.2f, 8.0f, false, 0.2f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 400.0f, 0xFFC8FFE0, 0xFF8AFFC0, 1.3f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 780.0f, 320.0f, 90.0f, 14.0f, 0xFF9A9288, 0xFF9A9288, 6, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFE8FF, 0xFFDFE8FF, 26, 0.9f, 4, 6.0f, false, false),
            ),
)

private fun pato_ninja_folha_trabalho(): CenarioDef = def(
    "pato_ninja_folha", Ambiente.TRABALHO, "trabalho", 0xFF2A2A6AL, 0xFFFFB070L, 0xFFFFB870L, 0xFF1A0E18L,
    listOf(0xFF5A5A5EL, 0xFF8A8A8AL, 0xFF5A4A3AL, 0xFF5A3A22L, 0xFF9AA4B4L, 0xFFD8A040L, 0xFFFFB870L, 0xFFFF7A40L),
    listOf(
                lz(150.0f, 40.0f, 35.2f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 40.0f, 35.2f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 40.0f, 35.2f, 0xFFFF7A40, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(721.2f, 55.0f, 22.0f, 0xFFFFCF70, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(435.0f, 130.0f, 110.0f, 0xFF7A8AD8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(630.0f, 195.0f, 90.0f, 0xFFFFB870, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(940.0f, 357.0f, 59.8f, 0xFFFFB870, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(205.0f, 329.0f, 22.0f, 0xFFFFCF70, 0.2f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(150.0f, 40.0f, 0xFFFF7A40, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 40.0f, 0xFFFF7A40, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(640.0f, 40.0f, 0xFFFF7A40, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(435.0f, 130.0f, 0xFF7A8AD8, 0.4f, 495.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(630.0f, 195.0f, 0xFFFFB870, 0.6f, 405.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(940.0f, 357.0f, 0xFFFFB870, 0.4f, 260.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 0.0f, 1024.0f, 100.0f, 0xFF6AB050, 0xFFA0D070, 1.8f, 9.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 380.0f, 70.0f, 80.0f, 250.0f, 0xFFFFB870, 0xFFFFB870, 1, 0.2f, 3, 6.0f, false, false),
            ),
)

private fun pato_ninja_folha_lazer(): CenarioDef = def(
    "pato_ninja_folha", Ambiente.LAZER, "lazer", 0xFF0A0A2AL, 0xFF3A2A5AL, 0xFFFFB870L, 0xFF0E0A20L,
    listOf(0xFF5A5A5EL, 0xFF8A8A8AL, 0xFF5A4A3AL, 0xFF5A3A22L, 0xFF9AA4B4L, 0xFFD8A040L, 0xFFFFB870L, 0xFFFF7A40L),
    listOf(
                lz(32.0f, 82.1f, 25.6f, 0xFFFF6A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(288.0f, 101.2f, 25.6f, 0xFFFF6A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(544.0f, 98.0f, 25.6f, 0xFFFF6A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(123.7f, 131.3f, 25.6f, 0xFFFFA050, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 147.0f, 25.6f, 0xFFFFA050, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(620.7f, 133.7f, 25.6f, 0xFFFFA050, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 250.0f, 100.0f, 0xFFFFB870, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 250.0f, 100.0f, 0xFFFFB870, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(450.0f, 220.0f, 120.0f, 0xFFFFD890, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 329.9f, 30.0f, 0xFFFFB870, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(32.0f, 82.1f, 0xFFFF6A40, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(288.0f, 101.2f, 0xFFFF6A40, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(544.0f, 98.0f, 0xFFFF6A40, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(123.7f, 131.3f, 0xFFFFA050, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(384.0f, 147.0f, 0xFFFFA050, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(620.7f, 133.7f, 0xFFFFA050, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(130.0f, 250.0f, 0xFFFFB870, 0.6f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(600.0f, 250.0f, 0xFFFFB870, 0.6f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(450.0f, 220.0f, 0xFFFFD890, 0.6f, 540.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(110.0f, 329.9f, 0xFFFFB870, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 14, 24.0f, 150.0f, 1000.0f, 390.0f, 0xFFFFD890, 0xFFFFA050, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AB050, 0xFFA0D070, 1.8f, 9.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 390.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 280.0f, 0xFFDFE8FF, 0xFFDFE8FF, 36, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 80.0f, 512.0f, 100.0f, 0xFF3A2A5A, 0xFF3A2A5A, 2, 0.7f, 5, 60.0f, false, false),
            ),
)

private fun pato_ninja_folha_casa(): CenarioDef = def(
    "pato_ninja_folha", Ambiente.CASA, "casa", 0xFF0A0A2AL, 0xFF3A2A5AL, 0xFFFFB870L, 0xFF0E0A20L,
    listOf(0xFF5A5A5EL, 0xFF8A8A8AL, 0xFF5A4A3AL, 0xFF5A3A22L, 0xFF9AA4B4L, 0xFFD8A040L, 0xFFFFB870L, 0xFFFF7A40L),
    listOf(
                lz(445.0f, 125.0f, 100.0f, 0xFF7A8AD8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(360.0f, 355.0f, 65.0f, 0xFFFFB870, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(445.0f, 125.0f, 0xFF7A8AD8, 0.5f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(360.0f, 355.0f, 0xFFFFB870, 0.5f, 260.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 6, 300.0f, 100.0f, 520.0f, 320.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.3f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 310.0f, 60.0f, 130.0f, 270.0f, 0xFFB8C0FF, 0xFFB8C0FF, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 260.0f, 0xFFDFE8FF, 0xFFDFE8FF, 26, 0.9f, 3, 6.0f, false, false),
            ),
)

private fun pato_ninja_folha_comer(): CenarioDef = def(
    "pato_ninja_folha", Ambiente.COMER, "comer", 0xFF0A0A2AL, 0xFF3A2A5AL, 0xFFFF9A50L, 0xFF0E0A20L,
    listOf(0xFF5A5A5EL, 0xFF8A8A8AL, 0xFF5A4A3AL, 0xFF5A3A22L, 0xFF9AA4B4L, 0xFFD8A040L, 0xFFFFB870L, 0xFFFF7A40L),
    listOf(
                lz(0.0f, 69.0f, 25.6f, 0xFFFF6A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(224.0f, 91.2f, 25.6f, 0xFFFF6A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(448.0f, 96.0f, 25.6f, 0xFFFF6A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(672.0f, 79.7f, 25.6f, 0xFFFF6A40, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(347.5f, 134.2f, 25.6f, 0xFFFFA050, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(513.8f, 136.7f, 25.6f, 0xFFFFA050, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 255.0f, 100.0f, 0xFFFFB870, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(275.0f, 250.0f, 90.0f, 0xFFFFB870, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(715.0f, 255.0f, 100.0f, 0xFFFFB870, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(430.0f, 250.0f, 110.0f, 0xFFFF9A60, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(591.0f, 280.0f, 32.0f, 0xFFFF6A40, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(809.0f, 280.0f, 32.0f, 0xFFFF6A40, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(300.0f, 357.0f, 59.8f, 0xFFFF9A60, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(0.0f, 69.0f, 0xFFFF6A40, 0.3f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(224.0f, 91.2f, 0xFFFF6A40, 0.3f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(448.0f, 96.0f, 0xFFFF6A40, 0.3f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(672.0f, 79.7f, 0xFFFF6A40, 0.3f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(347.5f, 134.2f, 0xFFFFA050, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(513.8f, 136.7f, 0xFFFFA050, 0.2f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(120.0f, 255.0f, 0xFFFFB870, 0.6f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(275.0f, 250.0f, 0xFFFFB870, 0.5f, 405.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(715.0f, 255.0f, 0xFFFFB870, 0.6f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(430.0f, 250.0f, 0xFFFF9A60, 0.6f, 495.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(591.0f, 280.0f, 0xFFFF6A40, 0.4f, 180.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(809.0f, 280.0f, 0xFFFF6A40, 0.4f, 180.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(300.0f, 357.0f, 0xFFFF9A60, 0.4f, 260.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 12, 600.0f, 200.0f, 800.0f, 330.0f, 0xFFF4F0E8, 0xFFF4F0E8, 2.0f, 5.0f, false, 0.5f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFD8A0, 0xFFFFD8A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 700.0f, 330.0f, 100.0f, 16.0f, 0xFFF4F0E8, 0xFFF4F0E8, 6, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 260.0f, 0xFFDFE8FF, 0xFFDFE8FF, 26, 0.9f, 4, 6.0f, false, false),
            ),
)

private fun pato_pirata_trabalho(): CenarioDef = def(
    "pato_pirata", Ambiente.TRABALHO, "trabalho", 0xFF9A5A8AL, 0xFF8A6038L, 0xFFFFC880L, 0xFF2A1830L,
    listOf(0xFF4A4038L, 0xFF7A6A58L, 0xFFC8A868L, 0xFF5A3C28L, 0xFF3A3C48L, 0xFFD8AA44L, 0xFFFFCF80L, 0xFFFF9A40L),
    listOf(
                lz(380.0f, 200.0f, 200.0f, 0xFFFFC880, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 341.2f, 30.0f, 0xFFFFCF80, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 320.0f, 70.0f, 0xFFFFC060, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(250.0f, 300.0f, 60.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 200.0f, 0xFFFFC880, 0.6f, 900.0f, 140.0f, 0.1f, true, P.FUNDO),
                fl(560.0f, 341.2f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(800.0f, 320.0f, 0xFFFFC060, 0.5f, 315.0f, 60.0f, 0.1f, false, P.MEIO),
                fl(250.0f, 300.0f, 0xFFFFD890, 0.4f, 270.0f, 60.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 34, 0.0f, 160.0f, 1024.0f, 300.0f, 0xFFFFD89A, 0xFFFFD89A, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 100.0f, 1024.0f, 300.0f, 0xFFFFE8C0, 0xFFFFE8C0, 1.4f, 7.0f, false, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 110.0f, 0xFF3A2A3A, 0xFF3A2A3A, 5, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 70.0f, 512.0f, 90.0f, 0xFFF09A70, 0xFFF09A70, 3, 0.6f, 5, 50.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 0.0f, 80.0f, 300.0f, 0xFFFFD890, 0xFFFFD890, 1, 0.1f, 3, 6.0f, false, false),
            ),
)

private fun pato_pirata_lazer(): CenarioDef = def(
    "pato_pirata", Ambiente.LAZER, "lazer", 0xFFE8805AL, 0xFFFFC070L, 0xFFFFC880L, 0xFF2A1830L,
    listOf(0xFF4A4038L, 0xFF7A6A58L, 0xFFC8A868L, 0xFF5A3C28L, 0xFF3A3C48L, 0xFFD8AA44L, 0xFFFFCF80L, 0xFFFF9A40L),
    listOf(
                lz(300.0f, 190.0f, 220.0f, 0xFFFFC880, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(790.0f, 362.0f, 59.8f, 0xFFFFD060, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 352.0f, 44.0f, 0xFFFFCF80, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 360.0f, 60.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(300.0f, 190.0f, 0xFFFFC880, 0.7f, 990.0f, 160.0f, 0.1f, true, P.FUNDO),
                fl(700.0f, 352.0f, 0xFFFFCF80, 0.4f, 260.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(700.0f, 360.0f, 0xFFFFD890, 0.4f, 270.0f, 60.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 200.0f, 1024.0f, 390.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 10, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF4AA850, 0xFF8AD070, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 100.0f, 1024.0f, 380.0f, 0xFFFFF0D0, 0xFFFFF0D0, 1.3f, 7.0f, false, 0.5f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 110.0f, 0xFF3A2A3A, 0xFF3A2A3A, 6, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 70.0f, 512.0f, 90.0f, 0xFFF09A70, 0xFFF09A70, 3, 0.6f, 6, 50.0f, false, false),
            ),
)

private fun pato_pirata_casa(): CenarioDef = def(
    "pato_pirata", Ambiente.CASA, "casa", 0xFF9A5A8AL, 0xFF6A4428L, 0xFFFFC880L, 0xFF1E1018L,
    listOf(0xFF4A4038L, 0xFF7A6A58L, 0xFFC8A868L, 0xFF5A3C28L, 0xFF3A3C48L, 0xFFD8AA44L, 0xFFFFCF80L, 0xFFFF9A40L),
    listOf(
                lz(340.0f, 170.0f, 170.0f, 0xFFFFB860, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 230.0f, 40.0f, 0xFFFFCF80, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(720.0f, 282.0f, 32.0f, 0xFF58D8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(483.2f, 99.0f, 20.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(497.6f, 99.0f, 20.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(512.0f, 99.0f, 20.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(526.4f, 99.0f, 20.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(540.8f, 99.0f, 20.0f, 0xFFFFCF70, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(800.0f, 327.0f, 22.0f, 0xFFFFCF70, 0.2f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(340.0f, 170.0f, 0xFFFFB860, 0.6f, 765.0f, 100.0f, 0.1f, true, P.FUNDO),
                fl(700.0f, 230.0f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.6f, false, P.FUNDO),
                fl(720.0f, 282.0f, 0xFF58D8FF, 0.6f, 176.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 6, 480.0f, 80.0f, 540.0f, 130.0f, 0xFFFFD070, 0xFFFF9030, 1.0f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 280.0f, 90.0f, 120.0f, 250.0f, 0xFFFFC880, 0xFFFFC880, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 800.0f, 330.0f, 30.0f, 8.0f, 0xFFFFE8B0, 0xFFFFE8B0, 3, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun pato_pirata_comer(): CenarioDef = def(
    "pato_pirata", Ambiente.COMER, "comer", 0xFF1A2A58L, 0xFF5A3C24L, 0xFFFF9A50L, 0xFF0A0A20L,
    listOf(0xFF4A4038L, 0xFF7A6A58L, 0xFFC8A868L, 0xFF5A3C28L, 0xFF3A3C48L, 0xFFD8AA44L, 0xFFFFCF80L, 0xFFFF9A40L),
    listOf(
                lz(220.0f, 200.0f, 40.0f, 0xFFFFCF80, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(292.0f, 150.0f, 120.0f, 0xFFC8D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(860.0f, 297.4f, 142.5f, 0xFFFF9040, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(296.7f, 79.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(310.0f, 79.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(323.3f, 79.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(336.7f, 79.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(350.0f, 79.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(363.3f, 79.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(220.0f, 200.0f, 0xFFFFCF80, 0.3f, 200.0f, 30.0f, 0.6f, false, P.FUNDO),
                fl(292.0f, 150.0f, 0xFFC8D8FF, 0.4f, 540.0f, 80.0f, 0.1f, false, P.FUNDO),
                fl(860.0f, 297.4f, 0xFFFF9040, 0.9f, 480.0f, 85.0f, 1.0f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 14, 800.0f, 270.0f, 920.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 80.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 860.0f, 220.0f, 70.0f, 14.0f, 0xFF8A8078, 0xFF8A8078, 5, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 240.0f, 0xFFDFE8FF, 0xFFDFE8FF, 30, 0.9f, 2, 6.0f, false, false),
            ),
)

private fun pato_psicopato_trabalho(): CenarioDef = def(
    "pato_psicopato", Ambiente.TRABALHO, "trabalho", 0xFF0E0A1AL, 0xFF5A2A3AL, 0xFFFFE090L, 0xFF0A0610L,
    listOf(0xFF3A3040L, 0xFF6A5A70L, 0xFF2A2A30L, 0xFF4A3A32L, 0xFF6A6A72L, 0xFFC8A050L, 0xFFFFE090L, 0xFF58E88AL),
    listOf(
                lz(381.0f, 122.0f, 70.0f, 0xFFFFE090, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 105.0f, 48.0f, 0xFFFF3A5A, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 108.0f, 100.0f, 0xFF58E88A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(158.0f, 200.0f, 50.0f, 0xFFFFE090, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(820.0f, 342.0f, 54.0f, 0xFFFF8A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(60.0f, 326.0f, 44.0f, 0xFFBFE0F0, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(381.0f, 122.0f, 0xFFFFE090, 0.5f, 280.0f, 60.0f, 0.8f, false, P.FUNDO),
                fl(470.0f, 105.0f, 0xFFFF3A5A, 0.5f, 260.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(600.0f, 108.0f, 0xFF58E88A, 0.4f, 450.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(158.0f, 206.0f, 0xFFFFE090, 0.7f, 300.0f, 60.0f, 0.2f, false, P.MEIO),
                fl(820.0f, 342.0f, 0xFFFF8A30, 0.6f, 320.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(60.0f, 326.0f, 0xFFBFE0F0, 0.2f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 8, 780.0f, 270.0f, 900.0f, 340.0f, 0xFFB8B8C8, 0xFFB8B8C8, 1.8f, 5.0f, false, 0.3f, P.MEIO),
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFB8E8C8, 0xFFB8E8C8, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 120.0f, 0xFF3A2038, 0xFF3A2038, 3, 0.8f, 5, 55.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 900.0f, 330.0f, 110.0f, 16.0f, 0xFFA8A8B8, 0xFFA8A8B8, 4, 0.2f, 6, 6.0f, false, false),
            ),
)

private fun pato_psicopato_lazer(): CenarioDef = def(
    "pato_psicopato", Ambiente.LAZER, "lazer", 0xFF0E0A1AL, 0xFF5A2A3AL, 0xFFFF3A8AL, 0xFF0A0610L,
    listOf(0xFF3A3040L, 0xFF6A5A70L, 0xFF2A2A30L, 0xFF4A3A32L, 0xFF6A6A72L, 0xFFC8A050L, 0xFFFFE090L, 0xFF58E88AL),
    listOf(
                lz(120.0f, 160.0f, 72.0f, 0xFFFF3A8A, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 120.0f, 130.0f, 0xFFE8D8C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(820.0f, 186.4f, 99.0f, 0xFFFF3A8A, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(820.0f, 233.0f, 90.2f, 0xFF58E8FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(60.0f, 328.0f, 44.0f, 0xFFBFE0F0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 331.6f, 54.6f, 0xFFBFE8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(980.0f, 344.0f, 54.0f, 0xFFFF5A8A, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(120.0f, 160.0f, 0xFFFF3A8A, 0.5f, 260.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(520.0f, 120.0f, 0xFFE8D8C0, 0.3f, 585.0f, 100.0f, 0.1f, false, P.FUNDO),
                fl(820.0f, 186.4f, 0xFFFF3A8A, 0.5f, 260.0f, 60.0f, 0.5f, false, P.MEIO),
                fl(820.0f, 233.0f, 0xFF58E8FF, 0.4f, 260.0f, 60.0f, 0.5f, false, P.MEIO),
                fl(60.0f, 328.0f, 0xFFBFE0F0, 0.2f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(330.0f, 331.6f, 0xFFBFE8FF, 0.4f, 240.0f, 30.0f, 0.5f, false, P.MEIO),
                fl(980.0f, 344.0f, 0xFFFF5A8A, 0.6f, 320.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 390.0f, 0xFFFF9AC8, 0xFFFF9AC8, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 6, 560.0f, 200.0f, 760.0f, 330.0f, 0xFFC8FF90, 0xFF58E88A, 1.3f, 10.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 120.0f, 0xFF3A2038, 0xFF3A2038, 3, 0.8f, 6, 55.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 120.0f, 0xFFFFE8F0, 0xFFFFE8F0, 10, 0.7f, 2, 6.0f, false, false),
            ),
)

private fun pato_psicopato_casa(): CenarioDef = def(
    "pato_psicopato", Ambiente.CASA, "casa", 0xFF6A6A3AL, 0xFF4A3A32L, 0xFFFFCF70L, 0xFF0A0610L,
    listOf(0xFF3A3040L, 0xFF6A5A70L, 0xFF2A2A30L, 0xFF4A3A32L, 0xFF6A6A72L, 0xFFC8A050L, 0xFFFFE090L, 0xFF58E88AL),
    listOf(
                lz(560.0f, 160.0f, 140.0f, 0xFFFF3A5A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(215.0f, 150.0f, 60.0f, 0xFFFFCF70, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 120.0f, 80.0f, 0xFFBFE8C8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(156.0f, 319.2f, 55.2f, 0xFF8AD0A0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(620.0f, 335.0f, 40.0f, 0xFFFFCF70, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 70.0f, 80.0f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(560.0f, 160.0f, 0xFFFF3A5A, 0.5f, 300.0f, 80.0f, 0.6f, false, P.FUNDO),
                fl(215.0f, 150.0f, 0xFFFFCF70, 0.5f, 240.0f, 40.0f, 0.2f, false, P.FUNDO),
                fl(120.0f, 120.0f, 0xFFBFE8C8, 0.3f, 360.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(156.0f, 319.2f, 0xFF8AD0A0, 0.5f, 220.0f, 30.0f, 0.5f, false, P.MEIO),
                fl(620.0f, 335.0f, 0xFFFFCF70, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(470.0f, 70.0f, 0xFFFFD070, 0.5f, 320.0f, 60.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 16, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFD890, 0xFFFFD890, 1.1f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 500.0f, 70.0f, 120.0f, 250.0f, 0xFFFF3A5A, 0xFFFF3A5A, 1, 0.1f, 3, 6.0f, false, false),
            ),
)

private fun pato_psicopato_comer(): CenarioDef = def(
    "pato_psicopato", Ambiente.COMER, "comer", 0xFF0E0A1AL, 0xFF5A2A3AL, 0xFFC8F0D8L, 0xFF0A0610L,
    listOf(0xFF3A3040L, 0xFF6A5A70L, 0xFF2A2A30L, 0xFF4A3A32L, 0xFF6A6A72L, 0xFFC8A050L, 0xFFFFE090L, 0xFF58E88AL),
    listOf(
                lz(470.0f, 240.0f, 110.0f, 0xFFC8F0D8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 167.0f, 110.0f, 0xFF58E88A, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(75.0f, 80.0f, 70.0f, 0xFFFFD860, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(740.0f, 328.0f, 59.8f, 0xFFBFE8C8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 328.0f, 59.8f, 0xFFC8E0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(470.0f, 240.0f, 0xFFC8F0D8, 0.5f, 280.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(460.0f, 167.0f, 0xFF58E88A, 0.5f, 260.0f, 60.0f, 0.5f, false, P.FUNDO),
                fl(740.0f, 328.0f, 0xFFBFE8C8, 0.4f, 240.0f, 30.0f, 0.5f, false, P.MEIO),
                fl(800.0f, 328.0f, 0xFFC8E0FF, 0.4f, 240.0f, 30.0f, 0.5f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFC8F0D8, 0xFFC8F0D8, 1.2f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 160.0f, 1000.0f, 380.0f, 0xFFC8FF90, 0xFF58E88A, 1.3f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 120.0f, 0xFF3A2038, 0xFF3A2038, 3, 0.8f, 7, 55.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 40.0f, 140.0f, 160.0f, 170.0f, 0xFFC8F0D8, 0xFFC8F0D8, 1, 0.1f, 3, 6.0f, false, false),
            ),
)

private fun pato_punho_fogo_trabalho(): CenarioDef = def(
    "pato_punho_fogo", Ambiente.TRABALHO, "trabalho", 0xFF3A0E2AL, 0xFFE8701CL, 0xFFFF9A50L, 0xFF200808L,
    listOf(0xFF3A2A2AL, 0xFF6A4A42L, 0xFF2A2024L, 0xFF4A2418L, 0xFF3A3A44L, 0xFFE8A030L, 0xFFFFB060L, 0xFFFF7A30L),
    listOf(
                lz(20.0f, 224.0f, 56.0f, 0xFFFF9A40, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(250.0f, 224.0f, 56.0f, 0xFFFF9A40, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(520.0f, 224.0f, 56.0f, 0xFFFF9A40, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(748.0f, 224.0f, 56.0f, 0xFFFF9A40, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(384.0f, 56.0f, 36.0f, 0xFFFF6A1C, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(384.0f, 250.0f, 260.0f, 0xFFFF8A40, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 220.0f, 150.0f, 0xFFFF7A30, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 332.0f, 36.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(940.0f, 332.0f, 36.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(20.0f, 224.0f, 0xFFFF9A40, 0.6f, 320.0f, 50.0f, 0.8f, false, P.FUNDO),
                fl(250.0f, 224.0f, 0xFFFF9A40, 0.6f, 320.0f, 50.0f, 0.8f, false, P.FUNDO),
                fl(520.0f, 224.0f, 0xFFFF9A40, 0.6f, 320.0f, 50.0f, 0.8f, false, P.FUNDO),
                fl(748.0f, 224.0f, 0xFFFF9A40, 0.6f, 320.0f, 50.0f, 0.8f, false, P.FUNDO),
                fl(384.0f, 56.0f, 0xFFFF6A1C, 0.5f, 320.0f, 50.0f, 0.8f, false, P.FUNDO),
                fl(384.0f, 250.0f, 0xFFFF8A40, 0.6f, 1170.0f, 110.0f, 0.1f, false, P.FUNDO),
                fl(560.0f, 220.0f, 0xFFFF7A30, 0.4f, 675.0f, 140.0f, 0.1f, false, P.FUNDO),
                fl(130.0f, 332.0f, 0xFFFF7A30, 0.6f, 234.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(940.0f, 332.0f, 0xFFFF7A30, 0.6f, 234.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 40, 0.0f, 120.0f, 1024.0f, 380.0f, 0xFFFFA040, 0xFFFF5A20, 1.5f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 12, 100.0f, 280.0f, 960.0f, 350.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.LONGE, 330.0f, 270.0f, 140.0f, 30.0f, 0xFF3A1A1E, 0xFF3A1A1E, 5, 0.5f, 3, 9.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 90.0f, 0xFF5A1A28, 0xFF5A1A28, 3, 0.7f, 5, 50.0f, false, false),
            ),
)

private fun pato_punho_fogo_lazer(): CenarioDef = def(
    "pato_punho_fogo", Ambiente.LAZER, "lazer", 0xFF3A0E2AL, 0xFFE8701CL, 0xFFFF9A50L, 0xFF200808L,
    listOf(0xFF3A2A2AL, 0xFF6A4A42L, 0xFF2A2024L, 0xFF4A2418L, 0xFF3A3A44L, 0xFFE8A030L, 0xFFFFB060L, 0xFFFF7A30L),
    listOf(
                lz(400.0f, 90.0f, 260.0f, 0xFFFF8A40, 0.7f, TipoLuz.PULSO, P.FUNDO),
                lz(180.0f, 400.0f, 65.0f, 0xFFFF6A1C, 0.6f, TipoLuz.BRASA, P.MEIO),
                lz(860.0f, 400.0f, 57.2f, 0xFFFF6A1C, 0.6f, TipoLuz.BRASA, P.MEIO),
                lz(720.0f, 352.0f, 40.0f, 0xFFFF7A30, 0.6f, TipoLuz.BRASA, P.MEIO),
                lz(220.0f, 350.0f, 56.0f, 0xFFFF9A40, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(800.0f, 350.0f, 56.0f, 0xFFFF9A40, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(400.0f, 90.0f, 0xFFFF8A40, 0.7f, 1170.0f, 160.0f, 0.1f, false, P.FUNDO),
                fl(180.0f, 400.0f, 0xFFFF6A1C, 0.5f, 350.0f, 15.0f, 0.8f, false, P.MEIO),
                fl(860.0f, 400.0f, 0xFFFF6A1C, 0.5f, 308.0f, 15.0f, 0.8f, false, P.MEIO),
                fl(720.0f, 352.0f, 0xFFFF7A30, 0.7f, 220.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(220.0f, 350.0f, 0xFFFF9A40, 0.6f, 320.0f, 50.0f, 0.8f, false, P.MEIO),
                fl(800.0f, 350.0f, 0xFFFF9A40, 0.6f, 320.0f, 50.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRASA, 60, 0.0f, 60.0f, 1024.0f, 390.0f, 0xFFFFA040, 0xFFFF5A20, 1.6f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 14, 100.0f, 330.0f, 900.0f, 400.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.FUNDO, 400.0f, 40.0f, 180.0f, 40.0f, 0xFF3A1A1E, 0xFF3A1A1E, 6, 0.5f, 3, 9.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 720.0f, 330.0f, 70.0f, 14.0f, 0xFF8A7A78, 0xFF8A7A78, 4, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 170.0f, 355.0f, 60.0f, 22.0f, 0xFFFFA040, 0xFFFF5A20, 3, 0.6f, 2, 6.0f, false, false),
            ),
)

private fun pato_punho_fogo_casa(): CenarioDef = def(
    "pato_punho_fogo", Ambiente.CASA, "casa", 0xFF3A0E2AL, 0xFF4A2418L, 0xFFFF9A50L, 0xFF180606L,
    listOf(0xFF3A2A2AL, 0xFF6A4A42L, 0xFF2A2024L, 0xFF4A2418L, 0xFF3A3A44L, 0xFFE8A030L, 0xFFFFB060L, 0xFFFF7A30L),
    listOf(
                lz(610.0f, 114.6f, 32.4f, 0xFFFF6A1C, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(375.0f, 160.0f, 170.0f, 0xFFFF8A40, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 334.0f, 34.0f, 0xFFFF7A30, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(672.8f, 107.0f, 20.0f, 0xFFFF9A40, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(686.4f, 107.0f, 20.0f, 0xFFFF9A40, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(700.0f, 107.0f, 20.0f, 0xFFFF9A40, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(713.6f, 107.0f, 20.0f, 0xFFFF9A40, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(727.2f, 107.0f, 20.0f, 0xFFFF9A40, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(720.0f, 327.0f, 22.0f, 0xFFFFCF70, 0.2f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(610.0f, 114.6f, 0xFFFF6A1C, 0.5f, 320.0f, 50.0f, 0.8f, false, P.FUNDO),
                fl(375.0f, 160.0f, 0xFFFF8A40, 0.6f, 765.0f, 100.0f, 0.1f, false, P.FUNDO),
                fl(440.0f, 334.0f, 0xFFFF7A30, 0.6f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 12, 410.0f, 300.0f, 470.0f, 345.0f, 0xFFFFC060, 0xFFFF8030, 1.0f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRASA, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFA040, 0xFFFF5A20, 1.2f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 250.0f, 70.0f, 190.0f, 270.0f, 0xFFFF8A30, 0xFFFF8A30, 1, 0.1f, 3, 6.0f, false, false),
            ),
)

private fun pato_punho_fogo_comer(): CenarioDef = def(
    "pato_punho_fogo", Ambiente.COMER, "comer", 0xFF3A0E2AL, 0xFFE8701CL, 0xFFFF9A50L, 0xFF200808L,
    listOf(0xFF3A2A2AL, 0xFF6A4A42L, 0xFF2A2024L, 0xFF4A2418L, 0xFF3A3A44L, 0xFFE8A030L, 0xFFFFB060L, 0xFFFF7A30L),
    listOf(
                lz(190.0f, 130.0f, 220.0f, 0xFFFF8A40, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 240.0f, 150.0f, 0xFFFFB060, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 372.0f, 88.0f, 0xFFFF6A1C, 0.7f, TipoLuz.BRASA, P.MEIO),
                lz(520.0f, 404.0f, 52.0f, 0xFFFF6A1C, 0.6f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(190.0f, 130.0f, 0xFFFF8A40, 0.6f, 990.0f, 140.0f, 0.1f, false, P.FUNDO),
                fl(560.0f, 240.0f, 0xFFFFB060, 0.4f, 675.0f, 100.0f, 0.1f, false, P.FUNDO),
                fl(700.0f, 372.0f, 0xFFFF6A1C, 0.9f, 770.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(520.0f, 404.0f, 0xFFFF6A1C, 0.5f, 280.0f, 15.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 18, 640.0f, 290.0f, 760.0f, 350.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRASA, 40, 0.0f, 100.0f, 1024.0f, 390.0f, 0xFFFFA040, 0xFFFF5A20, 1.5f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 700.0f, 320.0f, 100.0f, 16.0f, 0xFF9A8A88, 0xFF9A8A88, 5, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.COLUNA, P.LONGE, 190.0f, 270.0f, 140.0f, 30.0f, 0xFF3A1A1E, 0xFF3A1A1E, 5, 0.5f, 3, 9.0f, false, false),
            ),
)

private fun pato_ricaco_trabalho(): CenarioDef = def(
    "pato_ricaco", Ambiente.TRABALHO, "trabalho", 0xFF3A1E14L, 0xFF4A3A30L, 0xFFFFE8B0L, 0xFF1A0E08L,
    listOf(0xFF6A5A48L, 0xFFA89878L, 0xFFD8C8A8L, 0xFF4A2A1CL, 0xFF8A8A96L, 0xFFE0B840L, 0xFFFFE8B0L, 0xFFFFC060L),
    listOf(
                lz(80.0f, 100.0f, 100.0f, 0xFF58E88A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 100.0f, 100.0f, 0xFF58E88A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(80.0f, 170.0f, 100.0f, 0xFFFF6A6A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 170.0f, 100.0f, 0xFF58E88A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(590.0f, 100.0f, 100.0f, 0xFF58E88A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 100.0f, 100.0f, 0xFFFF6A6A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 150.0f, 150.0f, 0xFFFFC890, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(860.0f, 310.0f, 80.6f, 0xFFFFB040, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(250.0f, 50.0f, 80.0f, 0xFFFFE8A0, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 150.0f, 0xFFFFC890, 0.6f, 675.0f, 110.0f, 0.1f, true, P.FUNDO),
                fl(860.0f, 310.0f, 0xFFFFC050, 0.7f, 372.0f, 70.0f, 0.2f, false, P.MEIO),
                fl(250.0f, 50.0f, 0xFFFFE8A0, 0.5f, 320.0f, 60.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 28, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 6, 820.0f, 280.0f, 900.0f, 340.0f, 0xFFFFE890, 0xFFE0B840, 1.0f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 270.0f, 40.0f, 200.0f, 280.0f, 0xFFFFD890, 0xFFFFD890, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 20.0f, 60.0f, 230.0f, 150.0f, 0xFF58E88A, 0xFF58E88A, 8, 0.7f, 4, 6.0f, false, false),
            ),
)

private fun pato_ricaco_lazer(): CenarioDef = def(
    "pato_ricaco", Ambiente.LAZER, "lazer", 0xFF3A5AA8L, 0xFFFFB870L, 0xFFFFE0A0L, 0xFF2A2038L,
    listOf(0xFF6A5A48L, 0xFFA89878L, 0xFFD8C8A8L, 0xFF4A2A1CL, 0xFF8A8A96L, 0xFFE0B840L, 0xFFFFE8B0L, 0xFFFFC060L),
    listOf(
                lz(400.0f, 130.0f, 170.0f, 0xFFFFE8B0, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(30.0f, 271.2f, 30.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(740.0f, 271.2f, 30.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 340.3f, 30.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 340.3f, 30.0f, 0xFFFFE0A0, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 130.0f, 0xFFFFE8B0, 0.7f, 765.0f, 140.0f, 0.1f, true, P.FUNDO),
                fl(30.0f, 271.2f, 0xFFFFE0A0, 0.2f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(740.0f, 271.2f, 0xFFFFE0A0, 0.2f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(440.0f, 340.3f, 0xFFFFE0A0, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(640.0f, 340.3f, 0xFFFFE0A0, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 120.0f, 1024.0f, 400.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF6AA04A, 0xFFA8D870, 1.8f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFFFD8A0, 0xFFFFD8A0, 3, 0.7f, 5, 50.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 110.0f, 0xFF4A3A3A, 0xFF4A3A3A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 0.0f, 90.0f, 300.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1, 0.2f, 2, 6.0f, false, false),
            ),
)

private fun pato_ricaco_casa(): CenarioDef = def(
    "pato_ricaco", Ambiente.CASA, "casa", 0xFF7A2A3AL, 0xFF5A3A2AL, 0xFFFFE0A0L, 0xFF1A0A10L,
    listOf(0xFF6A5A48L, 0xFFA89878L, 0xFFD8C8A8L, 0xFF4A2A1CL, 0xFF8A8A96L, 0xFFE0B840L, 0xFFFFE8B0L, 0xFFFFC060L),
    listOf(
                lz(585.0f, 170.0f, 140.0f, 0xFFA8B8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(525.7f, 107.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(537.1f, 107.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(548.6f, 107.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(560.0f, 107.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(571.4f, 107.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(582.9f, 107.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(594.3f, 107.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(900.0f, 334.0f, 40.0f, 0xFFFFE0A0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(391.0f, 306.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(400.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(409.0f, 306.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(585.0f, 170.0f, 0xFFA8B8FF, 0.4f, 630.0f, 100.0f, 0.1f, false, P.FUNDO),
                fl(900.0f, 334.0f, 0xFFFFE0A0, 0.4f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(400.0f, 310.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 520.0f, 50.0f, 130.0f, 270.0f, 0xFFFFD890, 0xFFFFD890, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 520.0f, 100.0f, 80.0f, 40.0f, 0xFFFFF0C0, 0xFFFFF0C0, 8, 0.8f, 4, 6.0f, false, false),
            ),
)

private fun pato_ricaco_comer(): CenarioDef = def(
    "pato_ricaco", Ambiente.COMER, "comer", 0xFFC8A868L, 0xFF5A4A3AL, 0xFFFFE0A0L, 0xFF1A0A10L,
    listOf(0xFF6A5A48L, 0xFFA89878L, 0xFFD8C8A8L, 0xFF4A2A1CL, 0xFF8A8A96L, 0xFFE0B840L, 0xFFFFE8B0L, 0xFFFFC060L),
    listOf(
                lz(431.0f, 284.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(440.0f, 280.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(449.0f, 284.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(591.0f, 284.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(600.0f, 280.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(609.0f, 284.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(110.0f, 294.0f, 133.0f, 0xFFFF9040, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(476.2f, 97.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(488.8f, 97.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(501.2f, 97.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(513.8f, 97.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(526.2f, 97.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(538.8f, 97.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(551.2f, 97.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(563.8f, 97.0f, 20.0f, 0xFFFFE8B0, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(862.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(871.0f, 296.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(880.0f, 292.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(889.0f, 296.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(898.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(440.0f, 288.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(600.0f, 288.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(110.0f, 294.0f, 0xFFFF9040, 0.9f, 448.0f, 85.0f, 1.0f, false, P.MEIO),
                fl(880.0f, 300.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 10, 60.0f, 280.0f, 160.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 28, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 420.0f, 90.0f, 200.0f, 50.0f, 0xFFFFF0C0, 0xFFFFF0C0, 10, 0.8f, 4, 6.0f, false, false),
            ),
)

private fun pinguim_classico_trabalho(): CenarioDef = def(
    "pinguim_classico", Ambiente.TRABALHO, "trabalho", 0xFF4A90D0L, 0xFFEAF4FCL, 0xFFFFF0C8L, 0xFF3A5A80L,
    listOf(0xFF7A98B8L, 0xFFB8D4ECL, 0xFFDCEAF6L, 0xFF6A4A30L, 0xFF8A98A8L, 0xFFE8C060L, 0xFFFFF0C8L, 0xFFFFB060L),
    listOf(
                lz(280.0f, 100.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 140.0f, 150.0f, 0xFFD8ECFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(655.0f, 140.0f, 140.0f, 0xFFD8ECFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(70.0f, 249.0f, 30.0f, 0xFFFF5A4A, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(200.0f, 318.0f, 54.4f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 334.0f, 34.0f, 0xFFFFB060, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(280.0f, 100.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(120.0f, 140.0f, 0xFFD8ECFF, 0.4f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(655.0f, 140.0f, 0xFFD8ECFF, 0.3f, 630.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(560.0f, 334.0f, 0xFFFFB060, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0C8, 0xFFFFF0C8, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 540.0f, 300.0f, 580.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.FUNDO, 40.0f, 40.0f, 160.0f, 200.0f, 0xFFFFFFFF, 0xFFFFFFFF, 16, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 100.0f, 50.0f, 70.0f, 290.0f, 0xFFFFF4D0, 0xFFFFF4D0, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 520.0f, 270.0f, 140.0f, 90.0f, 0xFFFFD890, 0xFFFFD890, 8, 0.7f, 4, 7.0f, false, true),
            ),
)

private fun pinguim_classico_lazer(): CenarioDef = def(
    "pinguim_classico", Ambiente.LAZER, "lazer", 0xFF4A90D0L, 0xFFEAF4FCL, 0xFFFFF4D8L, 0xFF3A5A80L,
    listOf(0xFF7A98B8L, 0xFFB8D4ECL, 0xFFDCEAF6L, 0xFF6A4A30L, 0xFF8A98A8L, 0xFFE8C060L, 0xFFFFF0C8L, 0xFFFFB060L),
    listOf(
                lz(634.7f, 340.4f, 28.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(828.4f, 370.2f, 39.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(990.0f, 356.0f, 36.0f, 0xFF9AD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(634.7f, 340.4f, 0xFFFFD890, 0.6f, 154.0f, 25.0f, 0.3f, false, P.FUNDO),
                fl(620.0f, -40.0f, 0xFFFFF0C0, 0.5f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(150.0f, 200.0f, 0xFFD8ECFF, 0.2f, 700.0f, 100.0f, 0.1f, false, P.MEIO),
                fl(828.4f, 370.2f, 0xFFFFD890, 0.6f, 214.5f, 25.0f, 0.3f, false, P.MEIO),
                fl(990.0f, 356.0f, 0xFF9AD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.NUVEM, 6, 0.0f, 280.0f, 1024.0f, 392.0f, 0xFFFFFFFF, 0xFFDCEAF6, 1.0f, 14.0f, false, 0.3f, P.MEIO),
                em(TipoParticula.BRILHO, 40, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 1024.0f, 392.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 4, 7.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 90.0f, 0xFF2A4A6A, 0xFF2A4A6A, 3, 1.0f, 6, 6.0f, false, false),
            ),
)

private fun pinguim_classico_casa(): CenarioDef = def(
    "pinguim_classico", Ambiente.CASA, "casa", 0xFF4A90D0L, 0xFFEAF4FCL, 0xFFFFC070L, 0xFF2A4A70L,
    listOf(0xFF7A98B8L, 0xFFB8D4ECL, 0xFFDCEAF6L, 0xFF6A4A30L, 0xFF8A98A8L, 0xFFE8C060L, 0xFFFFF0C8L, 0xFFFFB060L),
    listOf(
                lz(210.0f, 177.0f, 26.0f, 0xFFFFD890, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(600.0f, 202.0f, 26.0f, 0xFFFFB870, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(230.0f, 110.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 100.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(370.0f, 140.0f, 120.0f, 0xFFCFE4FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(190.4f, 46.3f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(311.2f, 50.1f, 34.0f, 0xFFFFB870, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 366.0f, 46.0f, 0xFFFFB060, 0.7f, TipoLuz.BRASA, P.MEIO),
                lz(540.0f, 353.2f, 30.4f, 0xFFC8803A, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(210.0f, 177.0f, 0xFFFFD890, 0.3f, 143.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(600.0f, 202.0f, 0xFFFFB870, 0.3f, 143.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(230.0f, 110.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 100.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(370.0f, 140.0f, 0xFFCFE4FF, 0.3f, 540.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(480.0f, 366.0f, 0xFFFFB060, 0.9f, 322.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(540.0f, 353.2f, 0xFFC8803A, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 12, 450.0f, 290.0f, 510.0f, 345.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0C8, 0xFFFFF0C8, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 480.0f, 335.0f, 80.0f, 12.0f, 0xFFE8E8F0, 0xFFE8E8F0, 5, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun pinguim_classico_comer(): CenarioDef = def(
    "pinguim_classico", Ambiente.COMER, "comer", 0xFF4A90D0L, 0xFFEAF4FCL, 0xFFFFF0D0L, 0xFF3A5A80L,
    listOf(0xFF7A98B8L, 0xFFB8D4ECL, 0xFFDCEAF6L, 0xFF6A4A30L, 0xFF8A98A8L, 0xFFE8C060L, 0xFFFFF0C8L, 0xFFFFB060L),
    listOf(
                lz(330.0f, 180.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(740.0f, 366.0f, 46.0f, 0xFFFFB060, 0.7f, TipoLuz.BRASA, P.MEIO),
                lz(700.0f, 357.8f, 26.6f, 0xFFC8803A, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(330.0f, 180.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(540.0f, -40.0f, 0xFFFFF0D0, 0.5f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(740.0f, 366.0f, 0xFFFFB060, 0.9f, 322.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(700.0f, 357.8f, 0xFFC8803A, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 12, 700.0f, 290.0f, 780.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 150.0f, 1024.0f, 340.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.0f, 8.0f, false, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 740.0f, 330.0f, 90.0f, 12.0f, 0xFFC8C8D0, 0xFFC8C8D0, 5, 0.2f, 6, 5.0f, false, false),
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 1024.0f, 392.0f, 0xFFFFFFFF, 0xFFFFFFFF, 26, 0.9f, 7, 7.0f, false, false),
            ),
)

private fun pinguim_cosmico_trabalho(): CenarioDef = def(
    "pinguim_cosmico", Ambiente.TRABALHO, "trabalho", 0xFF05103AL, 0xFF2A5AA0L, 0xFF7FE8FFL, 0xFF0A1440L,
    listOf(0xFF4A68A0L, 0xFF9CC4F0L, 0xFF7AA4D8L, 0xFF4A5A8AL, 0xFF9AB4E0L, 0xFFCFEAFFL, 0xFFCFEAFFL, 0xFF7FE8FFL),
    listOf(
                lz(180.0f, 230.0f, 32.4f, 0xFF7FE8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(590.0f, 230.0f, 32.4f, 0xFF7FE8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(279.9f, 39.4f, 34.0f, 0xFFA08AFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(395.6f, 44.9f, 34.0f, 0xFFCFEAFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(511.3f, 37.0f, 34.0f, 0xFF7FE8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(590.0f, 284.6f, 84.0f, 0xFF7FE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 150.0f, 160.0f, 0xFFCFEAFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(284.0f, 328.0f, 35.2f, 0xFF7FE8FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 294.0f, 74.8f, 0xFFFFE8A0, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(780.0f, 350.0f, 48.0f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 324.0f, 44.0f, 0xFF7FE8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(180.0f, 230.0f, 0xFF7FE8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(590.0f, 230.0f, 0xFF7FE8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(384.0f, 150.0f, 0xFFCFEAFF, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(284.0f, 328.0f, 0xFF7FE8FF, 0.8f, 193.6f, 30.0f, 0.3f, false, P.MEIO),
                fl(640.0f, 294.0f, 0xFFFFE8A0, 0.6f, 411.4f, 30.0f, 0.3f, false, P.MEIO),
                fl(780.0f, 350.0f, 0xFF7FE8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(880.0f, 324.0f, 0xFF7FE8FF, 0.6f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 40.0f, 1024.0f, 370.0f, 0xFFCFEAFF, 0xFF7FE8FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 8, 200.0f, 330.0f, 830.0f, 392.0f, 0xFF7FE8FF, 0xFFCFEAFF, 1.3f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 220.0f, 30.0f, 330.0f, 260.0f, 0xFFCFEAFF, 0xFFCFEAFF, 26, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.FUNDO, 100.0f, 60.0f, 420.0f, 120.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1, 0.9f, 4, 9.0f, false, false),
            ),
)

private fun pinguim_cosmico_lazer(): CenarioDef = def(
    "pinguim_cosmico", Ambiente.LAZER, "lazer", 0xFF05103AL, 0xFF2A5AA0L, 0xFFCFEAFFL, 0xFF0A1440L,
    listOf(0xFF4A68A0L, 0xFF9CC4F0L, 0xFF7AA4D8L, 0xFF4A5A8AL, 0xFF9AB4E0L, 0xFFCFEAFFL, 0xFFCFEAFFL, 0xFF7FE8FFL),
    listOf(
                lz(90.0f, 344.0f, 64.0f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(840.9f, 369.4f, 33.0f, 0xFF7FE8FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 276.0f, 48.0f, 0xFFA08AFF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(1000.0f, 271.0f, 30.0f, 0xFF7FE8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(90.0f, 344.0f, 0xFF7FE8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(840.9f, 369.4f, 0xFF7FE8FF, 0.6f, 181.5f, 25.0f, 0.3f, false, P.MEIO),
                fl(700.0f, 276.0f, 0xFFA08AFF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 50, 0.0f, 40.0f, 1024.0f, 380.0f, 0xFFCFEAFF, 0xFF7FE8FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.NUVEM, 6, 0.0f, 330.0f, 1024.0f, 392.0f, 0xFFE8F4FF, 0xFF9AC4F0, 1.0f, 14.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 250.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 40.0f, 40.0f, 400.0f, 140.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1, 0.9f, 6, 8.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 80.0f, 250.0f, 110.0f, 140.0f, 0xFF7FE8FF, 0xFF7FE8FF, 8, 0.9f, 7, 6.0f, false, false),
            ),
)

private fun pinguim_cosmico_casa(): CenarioDef = def(
    "pinguim_cosmico", Ambiente.CASA, "casa", 0xFF05103AL, 0xFF2A5AA0L, 0xFF7FE8FFL, 0xFF0A1440L,
    listOf(0xFF4A68A0L, 0xFF9CC4F0L, 0xFF7AA4D8L, 0xFF4A5A8AL, 0xFF9AB4E0L, 0xFFCFEAFFL, 0xFFCFEAFFL, 0xFF7FE8FFL),
    listOf(
                lz(230.0f, 100.0f, 28.8f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(540.0f, 100.0f, 28.8f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 207.0f, 26.0f, 0xFF7FE8FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(580.0f, 217.0f, 26.0f, 0xFFA08AFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(110.0f, 42.4f, 34.0f, 0xFFA08AFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 49.9f, 34.0f, 0xFFCFEAFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 49.9f, 34.0f, 0xFF7FE8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 42.4f, 34.0f, 0xFFA08AFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 150.0f, 160.0f, 0xFFCFEAFF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 320.0f, 40.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA_COR, P.MEIO),
            ),
    listOf(
                fl(230.0f, 100.0f, 0xFF7FE8FF, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(540.0f, 100.0f, 0xFF7FE8FF, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(160.0f, 207.0f, 0xFF7FE8FF, 0.3f, 143.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(580.0f, 217.0f, 0xFFA08AFF, 0.3f, 143.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(385.0f, 150.0f, 0xFFCFEAFF, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(460.0f, 320.0f, 0xFF6FD8FF, 0.6f, 260.0f, 20.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFCFEAFF, 0xFFCFEAFF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 440.0f, 300.0f, 480.0f, 345.0f, 0xFF9AE8FF, 0xFFCFEAFF, 1.2f, 4.0f, false, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 270.0f, 60.0f, 230.0f, 200.0f, 0xFFFFFFFF, 0xFFFFFFFF, 22, 0.9f, 8, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 458.0f, 320.0f, 14.0f, 26.0f, 0xFF6FD8FF, 0xFFCFF4FF, 1, 0.8f, 2, 6.0f, false, false),
            ),
)

private fun pinguim_cosmico_comer(): CenarioDef = def(
    "pinguim_cosmico", Ambiente.COMER, "comer", 0xFF05103AL, 0xFF2A5AA0L, 0xFFCFEAFFL, 0xFF0A1440L,
    listOf(0xFF4A68A0L, 0xFF9CC4F0L, 0xFF7AA4D8L, 0xFF4A5A8AL, 0xFF9AB4E0L, 0xFFCFEAFFL, 0xFFCFEAFFL, 0xFF7FE8FFL),
    listOf(
                lz(320.0f, 170.0f, 28.8f, 0xFF7FE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(269.4f, 201.5f, 34.0f, 0xFF7FE8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(408.3f, 212.3f, 34.0f, 0xFFCFEAFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(547.2f, 209.4f, 34.0f, 0xFF7FE8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(686.1f, 194.7f, 34.0f, 0xFFCFEAFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 318.0f, 36.0f, 0xFF6FD8FF, 0.6f, TipoLuz.CHAMA_COR, P.MEIO),
            ),
    listOf(
                fl(320.0f, 170.0f, 0xFF7FE8FF, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 318.0f, 0xFF6FD8FF, 0.6f, 234.0f, 20.0f, 0.6f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 40.0f, 1024.0f, 380.0f, 0xFFCFEAFF, 0xFFCFEAFF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 120.0f, 1024.0f, 300.0f, 0xFFE8F4FF, 0xFFE8F4FF, 1.0f, 9.0f, false, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 250.0f, 0xFFFFFFFF, 0xFFFFFFFF, 36, 0.9f, 9, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 940.0f, 330.0f, 60.0f, 10.0f, 0xFF9AE8FF, 0xFF9AE8FF, 4, 0.2f, 6, 5.0f, false, false),
            ),
)

private fun pinguim_imperador_trabalho(): CenarioDef = def(
    "pinguim_imperador", Ambiente.TRABALHO, "trabalho", 0xFF0A1A4AL, 0xFFC8E0F8L, 0xFFFFF0C0L, 0xFF10205AL,
    listOf(0xFF4A70B0L, 0xFF9CC4F0L, 0xFF8AB0E0L, 0xFF3A4A7AL, 0xFFD8B04AL, 0xFFE8C050L, 0xFFFFF0C0L, 0xFF7FD8FFL),
    listOf(
                lz(120.0f, 47.2f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(320.0f, 52.7f, 34.0f, 0xFFBFEAFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 51.2f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 43.9f, 34.0f, 0xFFBFEAFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 140.0f, 150.0f, 0xFFCFE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(356.0f, 77.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(368.0f, 77.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(380.0f, 77.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(392.0f, 77.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(404.0f, 77.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(262.0f, 326.0f, 40.0f, 0xFFBFEAFF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(181.0f, 304.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(190.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(199.0f, 304.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(620.0f, 324.0f, 44.0f, 0xFF7FD8FF, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(470.0f, 140.0f, 0xFFCFE8FF, 0.3f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(262.0f, 326.0f, 0xFFBFEAFF, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(190.0f, 308.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(620.0f, 324.0f, 0xFF7FD8FF, 0.6f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 28, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0C0, 0xFFBFEAFF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 6, 200.0f, 330.0f, 830.0f, 392.0f, 0xFF7FD8FF, 0xFFE8C050, 1.2f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 440.0f, 60.0f, 70.0f, 290.0f, 0xFFE8F4FF, 0xFFE8F4FF, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 190.0f, 300.0f, 14.0f, 22.0f, 0xFFFFB050, 0xFFFFE090, 1, 0.9f, 2, 6.0f, false, false),
            ),
)

private fun pinguim_imperador_lazer(): CenarioDef = def(
    "pinguim_imperador", Ambiente.LAZER, "lazer", 0xFF0A1A4AL, 0xFFC8E0F8L, 0xFFFFF0D0L, 0xFF1A3A7AL,
    listOf(0xFF4A70B0L, 0xFF9CC4F0L, 0xFF8AB0E0L, 0xFF3A4A7AL, 0xFFD8B04AL, 0xFFE8C050L, 0xFFFFF0C0L, 0xFF7FD8FFL),
    listOf(
                lz(260.0f, 305.0f, 30.0f, 0xFFFFF0C0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 305.0f, 30.0f, 0xFFFFF0C0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 200.0f, 160.0f, 0xFFFFF0C0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(820.0f, 352.0f, 44.0f, 0xFF7FD8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(660.0f, 329.4f, 30.0f, 0xFFFFF0C0, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(260.0f, 305.0f, 0xFFFFF0C0, 0.3f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(520.0f, 305.0f, 0xFFFFF0C0, 0.3f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(384.0f, 200.0f, 0xFFFFF0C0, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(820.0f, 352.0f, 0xFF7FD8FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(660.0f, 329.4f, 0xFFFFF0C0, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 160.0f, 1024.0f, 340.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.0f, 8.0f, false, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 1024.0f, 392.0f, 0xFFFFFFFF, 0xFFFFFFFF, 32, 0.9f, 4, 7.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 780.0f, 300.0f, 90.0f, 80.0f, 0xFF7FD8FF, 0xFF7FD8FF, 7, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 100.0f, 0xFF1A2A5A, 0xFF1A2A5A, 3, 1.0f, 6, 6.0f, false, false),
            ),
)

private fun pinguim_imperador_casa(): CenarioDef = def(
    "pinguim_imperador", Ambiente.CASA, "casa", 0xFF0A1A4AL, 0xFFC8E0F8L, 0xFF9AD8FFL, 0xFF10205AL,
    listOf(0xFF4A70B0L, 0xFF9CC4F0L, 0xFF8AB0E0L, 0xFF3A4A7AL, 0xFFD8B04AL, 0xFFE8C050L, 0xFFFFF0C0L, 0xFF7FD8FFL),
    listOf(
                lz(150.0f, 190.0f, 32.4f, 0xFF7FD8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(620.0f, 190.0f, 32.4f, 0xFF7FD8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(380.0f, 140.0f, 150.0f, 0xFFCFE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(366.0f, 47.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(378.0f, 47.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(390.0f, 47.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(402.0f, 47.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(640.0f, 300.8f, 142.5f, 0xFF6FD8FF, 0.5f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(781.0f, 308.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(790.0f, 304.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(799.0f, 308.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(150.0f, 190.0f, 0xFF7FD8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(620.0f, 190.0f, 0xFF7FD8FF, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(380.0f, 140.0f, 0xFFCFE8FF, 0.3f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(640.0f, 300.8f, 0xFF6FD8FF, 0.9f, 480.0f, 85.0f, 1.0f, false, P.MEIO),
                fl(790.0f, 312.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFBFEAFF, 0xFFBFEAFF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 590.0f, 280.0f, 690.0f, 340.0f, 0xFF6FD8FF, 0xFFCFF4FF, 1.1f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.MEIO, 640.0f, 290.0f, 40.0f, 40.0f, 0xFF4FC8FF, 0xFFCFF4FF, 2, 0.8f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 50.0f, 70.0f, 290.0f, 0xFFBFE0FF, 0xFFBFE0FF, 1, 0.2f, 4, 6.0f, false, false),
            ),
)

private fun pinguim_imperador_comer(): CenarioDef = def(
    "pinguim_imperador", Ambiente.COMER, "comer", 0xFF0A1A4AL, 0xFFC8E0F8L, 0xFFFFF0C0L, 0xFF10205AL,
    listOf(0xFF4A70B0L, 0xFF9CC4F0L, 0xFF8AB0E0L, 0xFF3A4A7AL, 0xFFD8B04AL, 0xFFE8C050L, 0xFFFFF0C0L, 0xFF7FD8FFL),
    listOf(
                lz(130.0f, 180.0f, 34.2f, 0xFF7FD8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(640.0f, 180.0f, 34.2f, 0xFF7FD8FF, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(140.5f, 57.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(153.5f, 57.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(166.5f, 57.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(179.5f, 57.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(590.5f, 57.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(603.5f, 57.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(616.5f, 57.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(629.5f, 57.0f, 20.0f, 0xFFBFEAFF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(110.0f, 30.1f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 34.4f, 34.0f, 0xFFBFEAFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 34.4f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 30.1f, 34.0f, 0xFFBFEAFF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 150.0f, 140.0f, 0xFFCFE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(121.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(130.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(139.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(130.0f, 180.0f, 0xFF7FD8FF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(640.0f, 180.0f, 0xFF7FD8FF, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(384.0f, 150.0f, 0xFFCFE8FF, 0.3f, 630.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(130.0f, 306.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 150.0f, 290.0f, 340.0f, 340.0f, 0xFFFFFFFF, 0xFFDCEAF6, 1.2f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 250.0f, 330.0f, 60.0f, 10.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.1f, 5, 5.0f, false, false),
                vv(TipoVivo.CHAMA, P.FUNDO, 130.0f, 160.0f, 14.0f, 22.0f, 0xFF7FD8FF, 0xFFE8FAFF, 1, 0.8f, 2, 6.0f, false, false),
            ),
)

private fun pinguim_natal_trabalho(): CenarioDef = def(
    "pinguim_natal", Ambiente.TRABALHO, "trabalho", 0xFF0A1038L, 0xFFA8C0E0L, 0xFFFFE0A0L, 0xFF2A1A10L,
    listOf(0xFF7A6A5AL, 0xFFB8A890L, 0xFF8A5A3AL, 0xFF7A4A2AL, 0xFFC8A040L, 0xFFF0C040L, 0xFFFFE0A0L, 0xFFFFB060L),
    listOf(
                lz(200.0f, 100.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 110.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(370.0f, 150.0f, 140.0f, 0xFFAAC8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(800.0f, 280.5f, 60.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 100.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(470.0f, 110.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(370.0f, 150.0f, 0xFFAAC8FF, 0.3f, 630.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(800.0f, 280.5f, 0xFFFFD890, 0.4f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0A0, 0xFFFFF4C0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 60.0f, 330.0f, 400.0f, 360.0f, 0xFFFFD070, 0xFFFFF4C0, 1.0f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.FUNDO, 330.0f, 70.0f, 100.0f, 140.0f, 0xFFFFFFFF, 0xFFFFFFFF, 10, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 740.0f, 150.0f, 120.0f, 190.0f, 0xFFFFE070, 0xFFFFE070, 12, 0.9f, 2, 6.0f, false, false),
            ),
)

private fun pinguim_natal_lazer(): CenarioDef = def(
    "pinguim_natal", Ambiente.LAZER, "lazer", 0xFF0A1038L, 0xFFA8C0E0L, 0xFFFFE0A0L, 0xFF0A1440L,
    listOf(0xFF7A6A5AL, 0xFFB8A890L, 0xFF8A5A3AL, 0xFF7A4A2AL, 0xFFC8A040L, 0xFFF0C040L, 0xFFFFE0A0L, 0xFFFFB060L),
    listOf(
                lz(90.0f, 275.5f, 86.4f, 0xFFFFD070, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 270.2f, 108.0f, 0xFFFFD070, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 272.5f, 100.8f, 0xFFFFD070, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(670.0f, 275.5f, 90.0f, 0xFFFFD070, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 279.2f, 30.0f, 0xFFFFD070, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(95.0f, 162.0f, 34.0f, 0xFF4AC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(245.0f, 176.3f, 34.0f, 0xFF58D870, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(395.0f, 180.9f, 34.0f, 0xFFFF4A4A, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(545.0f, 174.1f, 34.0f, 0xFFFFE04A, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(695.0f, 158.5f, 34.0f, 0xFF4AC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 160.0f, 160.0f, 0xFFAAC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(800.0f, 255.0f, 60.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 326.1f, 30.0f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 332.0f, 60.0f, 0xFFFFD070, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(460.0f, 279.2f, 0xFFFFD070, 0.3f, 200.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(384.0f, 160.0f, 0xFFAAC8FF, 0.2f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(800.0f, 255.0f, 0xFFFFD890, 0.4f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(640.0f, 326.1f, 0xFFFFD070, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(640.0f, 332.0f, 0xFFFFD070, 0.4f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFFFF4C0, 0xFFFFF4C0, 1.5f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 1024.0f, 392.0f, 0xFFFFFFFF, 0xFFFFFFFF, 48, 0.9f, 4, 7.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 740.0f, 130.0f, 120.0f, 220.0f, 0xFFFFE070, 0xFFFFE070, 14, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 100.0f, 300.0f, 60.0f, 14.0f, 0xFFD8D8E8, 0xFFD8D8E8, 4, 0.2f, 6, 6.0f, false, false),
            ),
)

private fun pinguim_natal_casa(): CenarioDef = def(
    "pinguim_natal", Ambiente.CASA, "casa", 0xFF0A1038L, 0xFFA8C0E0L, 0xFFFFB060L, 0xFF2A1010L,
    listOf(0xFF7A6A5AL, 0xFFB8A890L, 0xFF8A5A3AL, 0xFF7A4A2AL, 0xFFC8A040L, 0xFFF0C040L, 0xFFFFE0A0L, 0xFFFFB060L),
    listOf(
                lz(95.0f, 63.4f, 34.0f, 0xFF4AC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(245.0f, 73.6f, 34.0f, 0xFF58D870, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(395.0f, 77.0f, 34.0f, 0xFFFF4A4A, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(545.0f, 72.0f, 34.0f, 0xFFFFE04A, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(695.0f, 60.9f, 34.0f, 0xFF4AC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(570.0f, 150.0f, 130.0f, 0xFFAAC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 170.0f, 100.0f, 0xFFAAC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 266.0f, 60.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 297.4f, 161.5f, 0xFFFF8030, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(790.0f, 319.2f, 40.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(570.0f, 150.0f, 0xFFAAC8FF, 0.2f, 585.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(130.0f, 170.0f, 0xFFAAC8FF, 0.2f, 450.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(110.0f, 266.0f, 0xFFFFD890, 0.4f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(560.0f, 297.4f, 0xFFFF8030, 0.9f, 544.0f, 85.0f, 1.0f, false, P.MEIO),
                fl(790.0f, 319.2f, 0xFFFFD890, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 14, 490.0f, 280.0f, 630.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.FUNDO, 520.0f, 70.0f, 100.0f, 150.0f, 0xFFFFFFFF, 0xFFFFFFFF, 10, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 30.0f, 150.0f, 170.0f, 190.0f, 0xFFFFE070, 0xFFFFE070, 12, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 560.0f, 220.0f, 70.0f, 14.0f, 0xFF9A9A9A, 0xFF9A9A9A, 5, 0.2f, 5, 5.0f, false, false),
            ),
)

private fun pinguim_natal_comer(): CenarioDef = def(
    "pinguim_natal", Ambiente.COMER, "comer", 0xFF0A1038L, 0xFFA8C0E0L, 0xFFFFE0A0L, 0xFF2A1010L,
    listOf(0xFF7A6A5AL, 0xFFB8A890L, 0xFF8A5A3AL, 0xFF7A4A2AL, 0xFFC8A040L, 0xFFF0C040L, 0xFFFFE0A0L, 0xFFFFB060L),
    listOf(
                lz(145.0f, 150.0f, 120.0f, 0xFFAAC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(635.0f, 150.0f, 120.0f, 0xFFAAC8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(212.0f, 87.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(224.0f, 87.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(236.0f, 87.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(248.0f, 87.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(522.0f, 87.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(534.0f, 87.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(546.0f, 87.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(558.0f, 87.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(880.0f, 302.6f, 24.0f, 0xFFFFC060, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(641.0f, 303.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(650.0f, 299.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(659.0f, 303.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(130.0f, 271.5f, 60.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(145.0f, 150.0f, 0xFFAAC8FF, 0.2f, 540.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(635.0f, 150.0f, 0xFFAAC8FF, 0.2f, 540.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(650.0f, 307.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(130.0f, 271.5f, 0xFFFFD890, 0.4f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 700.0f, 290.0f, 800.0f, 330.0f, 0xFFFFFFFF, 0xFFF0E8D8, 1.1f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 50.0f, 150.0f, 170.0f, 190.0f, 0xFFFFE070, 0xFFFFE070, 12, 0.9f, 2, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 755.0f, 330.0f, 60.0f, 10.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun pinguim_nerd_trabalho(): CenarioDef = def(
    "pinguim_nerd", Ambiente.TRABALHO, "trabalho", 0xFF4A98E0L, 0xFFE8F6E0L, 0xFFFFF8D0L, 0xFF2A3A5AL,
    listOf(0xFF8A9AB8L, 0xFFC8D4E8L, 0xFFC8D0B8L, 0xFF8A6A40L, 0xFF8A98A8L, 0xFFF0C040L, 0xFFFFF8D0L, 0xFF7AFF9AL),
    listOf(
                lz(726.0f, 231.8f, 78.0f, 0xFF58FF9A, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(180.0f, 28.0f, 98.0f, 0xFFF4FAFF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(450.0f, 28.0f, 98.0f, 0xFFF4FAFF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(630.0f, 140.0f, 150.0f, 0xFFFFF4D0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 316.0f, 44.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(150.0f, 316.6f, 39.6f, 0xFFFF6AA8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(175.0f, 317.2f, 35.2f, 0xFFFFD04A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 340.3f, 49.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(180.0f, 28.0f, 0xFFF4FAFF, 0.4f, 490.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(450.0f, 28.0f, 0xFFF4FAFF, 0.4f, 490.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(630.0f, 140.0f, 0xFFFFF4D0, 0.4f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(520.0f, 40.0f, 0xFFFFF8D0, 0.5f, 800.0f, 60.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF8D0, 0xFFFFF8D0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 100.0f, 280.0f, 280.0f, 330.0f, 0xFF9AFFB8, 0xFFE8FFF0, 1.1f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 150.0f, 330.0f, 50.0f, 10.0f, 0xFF9AFFB8, 0xFF9AFFB8, 4, 0.2f, 3, 4.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 570.0f, 50.0f, 100.0f, 290.0f, 0xFFFFF8D0, 0xFFFFF8D0, 1, 0.2f, 2, 6.0f, false, false),
            ),
)

private fun pinguim_nerd_lazer(): CenarioDef = def(
    "pinguim_nerd", Ambiente.LAZER, "lazer", 0xFF4A98E0L, 0xFFE8F6E0L, 0xFFFFF8D0L, 0xFF1A3A2AL,
    listOf(0xFF8A9AB8L, 0xFFC8D4E8L, 0xFFC8D0B8L, 0xFF8A6A40L, 0xFF8A98A8L, 0xFFF0C040L, 0xFFFFF8D0L, 0xFF7AFF9AL),
    listOf(
                lz(280.0f, 230.0f, 120.0f, 0xFFFFF8D0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(870.0f, 337.2f, 35.2f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(896.0f, 337.8f, 30.8f, 0xFFFF6AA8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(24.0f, 341.8f, 30.8f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(52.0f, 341.8f, 30.8f, 0xFFFF6AA8, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(950.0f, 341.8f, 30.8f, 0xFFFFD04A, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(280.0f, 230.0f, 0xFFFFF8D0, 0.2f, 540.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(620.0f, -40.0f, 0xFFFFF0C0, 0.6f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF4AA040, 0xFFA8E070, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 30, 0.0f, 80.0f, 1024.0f, 390.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 5, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A2A, 0xFF2A4A2A, 4, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 100.0f, 0.0f, 80.0f, 340.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 4, 6.0f, false, false),
            ),
)

private fun pinguim_nerd_casa(): CenarioDef = def(
    "pinguim_nerd", Ambiente.CASA, "casa", 0xFF4A98E0L, 0xFFE8F6E0L, 0xFFFFF8D0L, 0xFF1A2A5AL,
    listOf(0xFF8A9AB8L, 0xFFC8D4E8L, 0xFFC8D0B8L, 0xFF8A6A40L, 0xFF8A98A8L, 0xFFF0C040L, 0xFFFFF8D0L, 0xFF7AFF9AL),
    listOf(
                lz(504.6f, 33.1f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(633.8f, 36.2f, 34.0f, 0xFF9AD8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(350.0f, 140.0f, 160.0f, 0xFFFFF8D0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(740.0f, 312.0f, 64.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(790.0f, 316.0f, 48.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(840.0f, 331.8f, 30.8f, 0xFFFFD04A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(135.0f, 326.6f, 40.0f, 0xFFFFF0C0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(765.0f, 312.0f, 60.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(350.0f, 140.0f, 0xFFFFF8D0, 0.4f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(520.0f, 60.0f, 0xFFFFF8D0, 0.4f, 800.0f, 60.0f, 0.1f, false, P.MEIO),
                fl(135.0f, 326.6f, 0xFFFFF0C0, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
                fl(765.0f, 312.0f, 0xFF58FF9A, 0.2f, 330.0f, 30.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF8D0, 0xFFFFF8D0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 60.0f, 100.0f, 290.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 8, 40.0f, false, false),
            ),
)

private fun pinguim_nerd_comer(): CenarioDef = def(
    "pinguim_nerd", Ambiente.COMER, "comer", 0xFF4A98E0L, 0xFFE8F6E0L, 0xFFFFF4D0L, 0xFF3A3A2AL,
    listOf(0xFF8A9AB8L, 0xFFC8D4E8L, 0xFFC8D0B8L, 0xFF8A6A40L, 0xFF8A98A8L, 0xFFF0C040L, 0xFFFFF8D0L, 0xFF7AFF9AL),
    listOf(
                lz(190.0f, 28.0f, 112.0f, 0xFFFFF4D8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 28.0f, 112.0f, 0xFFFFF4D8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 28.0f, 112.0f, 0xFFFFF4D8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(115.0f, 140.0f, 150.0f, 0xFFFFF4D0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(345.0f, 140.0f, 150.0f, 0xFFFFF4D0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(575.0f, 140.0f, 150.0f, 0xFFFFF4D0, 0.2f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(190.0f, 28.0f, 0xFFFFF4D8, 0.4f, 560.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(420.0f, 28.0f, 0xFFFFF4D8, 0.4f, 560.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(650.0f, 28.0f, 0xFFFFF4D8, 0.4f, 560.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(115.0f, 140.0f, 0xFFFFF4D0, 0.4f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(345.0f, 140.0f, 0xFFFFF4D0, 0.4f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(575.0f, 140.0f, 0xFFFFF4D0, 0.4f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(520.0f, 40.0f, 0xFFFFF4D0, 0.5f, 900.0f, 60.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 10, 560.0f, 230.0f, 760.0f, 260.0f, 0xFFFFFFFF, 0xFFE8E8E0, 1.2f, 4.0f, false, 0.3f, P.MEIO),
                em(TipoParticula.BRILHO, 20, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF8D0, 0xFFFFF8D0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 70.0f, 60.0f, 90.0f, 290.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 60.0f, 90.0f, 290.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 4, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 660.0f, 240.0f, 50.0f, 14.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.2f, 5, 5.0f, false, false),
            ),
)

private fun pinguim_surfista_trabalho(): CenarioDef = def(
    "pinguim_surfista", Ambiente.TRABALHO, "trabalho", 0xFF2A8AE0L, 0xFFD8F4F8L, 0xFFFFF0C0L, 0xFF4A3220L,
    listOf(0xFFC8B088L, 0xFFE8D8B0L, 0xFFE8D4A0L, 0xFF8A5A30L, 0xFF8A98A8L, 0xFFF0C040L, 0xFFFFF0C0L, 0xFFFFB060L),
    listOf(
                lz(250.0f, 90.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 90.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(395.0f, 130.0f, 160.0f, 0xFFFFF4C8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 318.6f, 39.6f, 0xFFFF7A3A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(150.0f, 319.8f, 30.8f, 0xFF3AD8E8, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(250.0f, 90.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(470.0f, 90.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(395.0f, 130.0f, 0xFFFFF4C8, 0.5f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 50.0f, 110.0f, 290.0f, 0xFFFFF4C0, 0xFFFFF4C0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 90.0f, 0xFF3A4A5A, 0xFF3A4A5A, 3, 1.0f, 4, 6.0f, false, false),
            ),
)

private fun pinguim_surfista_lazer(): CenarioDef = def(
    "pinguim_surfista", Ambiente.LAZER, "lazer", 0xFF2A8AE0L, 0xFFD8F4F8L, 0xFFFFF4C0L, 0xFF1A4A7AL,
    listOf(0xFFC8B088L, 0xFFE8D8B0L, 0xFFE8D4A0L, 0xFF8A5A30L, 0xFF8A98A8L, 0xFFF0C040L, 0xFFFFF0C0L, 0xFFFFB060L),
    listOf(
                lz(560.0f, 322.0f, 90.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(860.0f, 340.0f, 34.0f, 0xFFFFB060, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(620.0f, -40.0f, 0xFFFFF0C0, 0.6f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(860.0f, 340.0f, 0xFFFFB060, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 140.0f, 1024.0f, 340.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.0f, 8.0f, false, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 5, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A5A, 0xFF2A4A5A, 4, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 0.0f, 230.0f, 768.0f, 110.0f, 0xFFFFFFFF, 0xFFFFFFFF, 24, 0.8f, 7, 6.0f, false, false),
            ),
)

private fun pinguim_surfista_casa(): CenarioDef = def(
    "pinguim_surfista", Ambiente.CASA, "casa", 0xFF2A8AE0L, 0xFFD8F4F8L, 0xFFFFF0C0L, 0xFF4A3220L,
    listOf(0xFFC8B088L, 0xFFE8D8B0L, 0xFFE8D4A0L, 0xFF8A5A30L, 0xFF8A98A8L, 0xFFF0C040L, 0xFFFFF0C0L, 0xFFFFB060L),
    listOf(
                lz(230.0f, 90.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(500.0f, 90.0f, 28.8f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(311.9f, 31.6f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(455.6f, 38.9f, 34.0f, 0xFFFFB870, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(599.4f, 33.9f, 34.0f, 0xFFFFD890, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 150.0f, 170.0f, 0xFFFFF4C8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(95.0f, 160.0f, 100.0f, 0xFFFFF4C8, 0.2f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(230.0f, 90.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(500.0f, 90.0f, 0xFFFFD890, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(385.0f, 150.0f, 0xFFFFF4C8, 0.5f, 765.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(95.0f, 160.0f, 0xFFFFF4C8, 0.3f, 450.0f, 90.0f, 0.1f, true, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 290.0f, 60.0f, 130.0f, 290.0f, 0xFFFFF4C0, 0xFFFFF4C0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 8, 40.0f, false, false),
            ),
)

private fun pinguim_surfista_comer(): CenarioDef = def(
    "pinguim_surfista", Ambiente.COMER, "comer", 0xFF2A8AE0L, 0xFFD8F4F8L, 0xFFFFF4C0L, 0xFF1A4A7AL,
    listOf(0xFFC8B088L, 0xFFE8D8B0L, 0xFFE8D4A0L, 0xFF8A5A30L, 0xFF8A98A8L, 0xFFF0C040L, 0xFFFFF0C0L, 0xFFFFB060L),
    listOf(
                lz(740.0f, 242.0f, 90.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(658.3f, 229.9f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(775.0f, 232.4f, 34.0f, 0xFFFFD890, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 344.0f, 34.0f, 0xFFFFB060, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(990.0f, 344.0f, 34.0f, 0xFFFFB060, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(620.0f, -40.0f, 0xFFFFF0C0, 0.6f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(600.0f, 344.0f, 0xFFFFB060, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(990.0f, 344.0f, 0xFFFFB060, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 120.0f, 1024.0f, 390.0f, 0xFFFFFFFF, 0xFFFFFFFF, 1.5f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF4AB058, 0xFF8AE070, 2.0f, 10.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF2A4A5A, 0xFF2A4A5A, 3, 1.0f, 9, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 10, 40.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 0.0f, 235.0f, 768.0f, 110.0f, 0xFFFFFFFF, 0xFFFFFFFF, 22, 0.8f, 11, 6.0f, false, false),
            ),
)

private fun raposa_nove_caudas_trabalho(): CenarioDef = def(
    "raposa_nove_caudas", Ambiente.TRABALHO, "trabalho", 0xFF2A1A5AL, 0xFF5A2A4AL, 0xFFFFB060L, 0xFF1A0A18L,
    listOf(0xFF6A6A7AL, 0xFF9A9AAAL, 0xFF5A4030L, 0xFF6A3A22L, 0xFFC8A050L, 0xFFE8B850L, 0xFFFFB060L, 0xFF6AD0FFL),
    listOf(
                lz(256.0f, 320.0f, 130.0f, 0xFFFFA860, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(117.0f, 230.0f, 28.8f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(667.0f, 230.0f, 28.8f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 200.0f, 140.0f, 0xFFFFA060, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 80.0f, 160.0f, 0xFFFFA060, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(160.0f, 321.3f, 68.4f, 0xFF6AD0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(870.0f, 321.3f, 68.4f, 0xFF6AD0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(260.0f, 328.1f, 30.0f, 0xFFFFB060, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(770.0f, 328.1f, 30.0f, 0xFFFFB060, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(762.0f, 325.3f, 30.0f, 0xFF6AD0FF, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(818.0f, 325.3f, 30.0f, 0xFF6AD0FF, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(256.0f, 320.0f, 0xFFFFA860, 0.5f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(117.0f, 230.0f, 0xFFFFB060, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(667.0f, 230.0f, 0xFFFFB060, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(384.0f, 200.0f, 0xFFFFA060, 0.5f, 770.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(380.0f, 80.0f, 0xFFFFA060, 0.4f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(260.0f, 328.1f, 0xFFFFB060, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(770.0f, 328.1f, 0xFFFFB060, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFB060, 0xFFFFB060, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFE87A9A, 0xFFF4A0B8, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFC8607A, 0xFFC8607A, 3, 0.6f, 3, 45.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 110.0f, 0xFF1A0A18, 0xFF1A0A18, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 548.0f, 300.0f, 22.0f, 28.0f, 0xFF6AD0FF, 0xFFFFFFFF, 1, 1.0f, 2, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFFFFB060, 0xFFFFB060, 10, 0.6f, 3, 9.0f, false, true),
            ),
)

private fun raposa_nove_caudas_lazer(): CenarioDef = def(
    "raposa_nove_caudas", Ambiente.LAZER, "lazer", 0xFF2A1A5AL, 0xFF5A2A4AL, 0xFF6AD0FFL, 0xFF1A0A18L,
    listOf(0xFF6A6A7AL, 0xFF9A9AAAL, 0xFF5A4030L, 0xFF6A3A22L, 0xFFC8A050L, 0xFFE8B850L, 0xFFFFB060L, 0xFF6AD0FFL),
    listOf(
                lz(256.0f, 320.0f, 130.0f, 0xFFFFA860, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(250.0f, 215.5f, 31.5f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(360.0f, 245.5f, 31.5f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(520.0f, 225.5f, 31.5f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(610.0f, 195.5f, 31.5f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(150.0f, 265.5f, 31.5f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.FUNDO),
                lz(384.0f, 250.0f, 150.0f, 0xFF6AD0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(250.0f, 329.9f, 57.6f, 0xFF6AD0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 329.9f, 57.6f, 0xFF6AD0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 326.0f, 42.0f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(700.0f, 326.0f, 42.0f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(480.0f, 337.9f, 30.0f, 0xFF6AD0FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(256.0f, 320.0f, 0xFFFFA860, 0.5f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(250.0f, 215.5f, 0xFF6AD0FF, 0.4f, 162.0f, 40.0f, 0.6f, false, P.FUNDO),
                fl(360.0f, 245.5f, 0xFF6AD0FF, 0.4f, 162.0f, 40.0f, 0.6f, false, P.FUNDO),
                fl(520.0f, 225.5f, 0xFF6AD0FF, 0.4f, 162.0f, 40.0f, 0.6f, false, P.FUNDO),
                fl(610.0f, 195.5f, 0xFF6AD0FF, 0.4f, 162.0f, 40.0f, 0.6f, false, P.FUNDO),
                fl(150.0f, 265.5f, 0xFF6AD0FF, 0.4f, 162.0f, 40.0f, 0.6f, false, P.FUNDO),
                fl(384.0f, 250.0f, 0xFF6AD0FF, 0.4f, 825.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(330.0f, 326.0f, 0xFF6AD0FF, 0.4f, 216.0f, 40.0f, 0.6f, false, P.MEIO),
                fl(700.0f, 326.0f, 0xFF6AD0FF, 0.4f, 216.0f, 40.0f, 0.6f, false, P.MEIO),
                fl(480.0f, 337.9f, 0xFF6AD0FF, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFB060, 0xFFFFB060, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 14, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFF6AD0FF, 0xFFBFEFFF, 1.6f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.FUNDO, 241.0f, 240.0f, 24.0f, 34.0f, 0xFF6AD0FF, 0xFFFFFFFF, 1, 1.0f, 2, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.FUNDO, 351.0f, 270.0f, 24.0f, 34.0f, 0xFF6AD0FF, 0xFFFFFFFF, 1, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 318.0f, 300.0f, 26.0f, 36.0f, 0xFF6AD0FF, 0xFFFFFFFF, 1, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 688.0f, 300.0f, 26.0f, 36.0f, 0xFF6AD0FF, 0xFFFFFFFF, 1, 1.0f, 5, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFC8607A, 0xFFC8607A, 3, 0.6f, 3, 45.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFF6AD0FF, 0xFF6AD0FF, 12, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun raposa_nove_caudas_casa(): CenarioDef = def(
    "raposa_nove_caudas", Ambiente.CASA, "casa", 0xFF2A1A5AL, 0xFF5A2A4AL, 0xFFFFB060L, 0xFF1A0A18L,
    listOf(0xFF6A6A7AL, 0xFF9A9AAAL, 0xFF5A4030L, 0xFF6A3A22L, 0xFFC8A050L, 0xFFE8B850L, 0xFFFFB060L, 0xFF6AD0FFL),
    listOf(
                lz(256.0f, 320.0f, 130.0f, 0xFFFFA860, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(130.0f, 60.0f, 35.2f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 60.0f, 35.2f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 160.0f, 120.0f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(183.6f, 316.6f, 30.0f, 0xFF6AD0FF, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(256.4f, 316.6f, 30.0f, 0xFF6AD0FF, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(420.0f, 317.0f, 35.0f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(700.0f, 298.0f, 28.0f, 0xFF6AD0FF, 0.4f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(960.0f, 337.9f, 30.0f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(256.0f, 320.0f, 0xFFFFA860, 0.5f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(130.0f, 60.0f, 0xFFFFB060, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(520.0f, 60.0f, 0xFFFFB060, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(384.0f, 160.0f, 0xFFFFB060, 0.4f, 660.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(420.0f, 317.0f, 0xFF6AD0FF, 0.4f, 180.0f, 40.0f, 0.6f, false, P.MEIO),
                fl(700.0f, 298.0f, 0xFF6AD0FF, 0.4f, 144.0f, 40.0f, 0.6f, false, P.MEIO),
                fl(960.0f, 337.9f, 0xFFFFB060, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFB060, 0xFFFFB060, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFF6AD0FF, 0xFFBFEFFF, 1.6f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.MEIO, 410.0f, 310.0f, 22.0f, 30.0f, 0xFF6AD0FF, 0xFFFFFFFF, 1, 1.0f, 2, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 692.0f, 290.0f, 18.0f, 26.0f, 0xFF6AD0FF, 0xFFFFFFFF, 1, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFFB060, 0xFFFFB060, 8, 0.6f, 5, 9.0f, false, true),
            ),
)

private fun raposa_nove_caudas_comer(): CenarioDef = def(
    "raposa_nove_caudas", Ambiente.COMER, "comer", 0xFF2A1A5AL, 0xFF5A2A4AL, 0xFFFFB060L, 0xFF1A0A18L,
    listOf(0xFF6A6A7AL, 0xFF9A9AAAL, 0xFF5A4030L, 0xFF6A3A22L, 0xFFC8A050L, 0xFFE8B850L, 0xFFFFB060L, 0xFF6AD0FFL),
    listOf(
                lz(256.0f, 320.0f, 130.0f, 0xFFFFA860, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(150.0f, 66.0f, 38.4f, 0xFFFF7A50, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 66.0f, 38.4f, 0xFFFF7A50, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(270.0f, 333.0f, 30.0f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(990.0f, 333.0f, 30.0f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(256.0f, 320.0f, 0xFFFFA860, 0.5f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(150.0f, 66.0f, 0xFFFF7A50, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 66.0f, 0xFFFF7A50, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(270.0f, 333.0f, 0xFFFFB060, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(990.0f, 333.0f, 0xFFFFB060, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFB060, 0xFFFFB060, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFE87A9A, 0xFFF4A0B8, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFC8607A, 0xFFC8607A, 3, 0.6f, 3, 45.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 800.0f, 330.0f, 60.0f, 12.0f, 0xFFF0F0F0, 0xFFF0F0F0, 3, 0.1f, 3, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 200.0f, 1024.0f, 190.0f, 0xFFFFB060, 0xFFFFB060, 8, 0.6f, 6, 9.0f, false, true),
            ),
)

private fun slime_azul_trabalho(): CenarioDef = def(
    "slime_azul", Ambiente.TRABALHO, "trabalho", 0xFF040A1EL, 0xFF2A7AB0L, 0xFF8AE0FFL, 0xFF06122EL,
    listOf(0xFF2A4A7AL, 0xFF4A78B0L, 0xFF2A4A78L, 0xFF4A3A2AL, 0xFF7A9AC0L, 0xFFC8E8FFL, 0xFF8AE0FFL, 0xFF58D8FFL),
    listOf(
                lz(250.0f, 130.0f, 32.0f, 0xFFFFB860, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 110.0f, 32.0f, 0xFFFFB860, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(580.0f, 80.0f, 200.0f, 0xFF8AE0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 307.0f, 44.2f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(180.0f, 312.0f, 31.2f, 0xFFA0B8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(230.0f, 319.2f, 35.2f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(400.0f, 342.0f, 78.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 356.4f, 36.4f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(500.0f, 361.2f, 25.2f, 0xFF8A9AFF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 337.0f, 91.0f, 0xFF8A9AFF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 354.0f, 42.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 358.8f, 30.8f, 0xFFFF9A40, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 320.0f, 50.0f, 0xFFFFB860, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(250.0f, 130.0f, 0xFFFFB860, 0.4f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 110.0f, 0xFFFFB860, 0.4f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(580.0f, 80.0f, 0xFF8AE0FF, 0.3f, 900.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(130.0f, 307.0f, 0xFF58D8FF, 0.3f, 170.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(180.0f, 312.0f, 0xFFA0B8FF, 0.3f, 120.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(400.0f, 342.0f, 0xFF58D8FF, 0.3f, 300.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(880.0f, 337.0f, 0xFF8A9AFF, 0.3f, 350.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(330.0f, 320.0f, 0xFFFFB860, 0.3f, 275.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 18, 20.0f, 120.0f, 1000.0f, 380.0f, 0xFF8AE0FF, 0xFFCFF4FF, 1.4f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 520.0f, 300.0f, 600.0f, 345.0f, 0xFFCFF4FF, 0xFFFFFFFF, 1.4f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.FUNDO, 100.0f, 240.0f, 360.0f, 100.0f, 0xFF8AE0FF, 0xFF8AE0FF, 12, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 560.0f, 330.0f, 60.0f, 30.0f, 0xFFCFF4FF, 0xFFCFF4FF, 5, 0.2f, 4, 4.0f, false, false),
            ),
)

private fun slime_azul_lazer(): CenarioDef = def(
    "slime_azul", Ambiente.LAZER, "lazer", 0xFF040A1EL, 0xFF2A7AB0L, 0xFF8AE0FFL, 0xFF06122EL,
    listOf(0xFF2A4A7AL, 0xFF4A78B0L, 0xFF2A4A78L, 0xFF4A3A2AL, 0xFF7A9AC0L, 0xFFC8E8FFL, 0xFF8AE0FFL, 0xFF58D8FFL),
    listOf(
                lz(120.0f, 300.0f, 28.8f, 0xFFFFB860, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(40.0f, 304.0f, 25.6f, 0xFFFFB860, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 345.0f, 70.2f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(430.0f, 355.2f, 39.2f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(360.0f, 360.0f, 28.0f, 0xFFFF9A40, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(650.0f, 322.0f, 50.0f, 0xFFFFB860, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(120.0f, 300.0f, 0xFFFFB860, 0.4f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(40.0f, 304.0f, 0xFFFFB860, 0.4f, 144.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 345.0f, 0xFF58D8FF, 0.3f, 270.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(650.0f, 322.0f, 0xFFFFB860, 0.3f, 275.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 24, 20.0f, 100.0f, 1000.0f, 390.0f, 0xFF8AE0FF, 0xFFCFF4FF, 1.4f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 30, 0.0f, 200.0f, 1024.0f, 400.0f, 0xFFCFF4FF, 0xFFCFF4FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.FUNDO, 330.0f, 160.0f, 320.0f, 100.0f, 0xFF8AE0FF, 0xFF8AE0FF, 12, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 200.0f, 250.0f, 80.0f, 40.0f, 0xFFCFF4FF, 0xFFCFF4FF, 6, 0.3f, 6, 4.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 560.0f, 250.0f, 60.0f, 30.0f, 0xFFCFF4FF, 0xFFCFF4FF, 5, 0.3f, 7, 4.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 320.0f, 0.0f, 90.0f, 330.0f, 0xFFBFE8FF, 0xFFBFE8FF, 1, 0.2f, 4, 6.0f, false, false),
            ),
)

private fun slime_azul_casa(): CenarioDef = def(
    "slime_azul", Ambiente.CASA, "casa", 0xFF040A1EL, 0xFF2A7AB0L, 0xFF8AE0FFL, 0xFF06122EL,
    listOf(0xFF2A4A7AL, 0xFF4A78B0L, 0xFF2A4A78L, 0xFF4A3A2AL, 0xFF7A9AC0L, 0xFFC8E8FFL, 0xFF8AE0FFL, 0xFF58D8FFL),
    listOf(
                lz(180.0f, 280.0f, 88.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 262.0f, 112.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(690.0f, 280.0f, 88.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(250.0f, 120.0f, 32.0f, 0xFFFFB860, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(530.0f, 130.0f, 32.0f, 0xFFFFB860, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 90.0f, 180.0f, 0xFF8AE0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 150.0f, 28.8f, 0xFF58D8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 351.6f, 47.6f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(740.0f, 358.8f, 30.8f, 0xFFA0B8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(950.0f, 340.0f, 83.2f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(300.0f, 351.8f, 40.0f, 0xFFFFB860, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 361.2f, 25.2f, 0xFFFF9A40, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(250.0f, 120.0f, 0xFFFFB860, 0.4f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(530.0f, 130.0f, 0xFFFFB860, 0.4f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(384.0f, 90.0f, 0xFF8AE0FF, 0.3f, 810.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(420.0f, 150.0f, 0xFF58D8FF, 0.3f, 162.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(950.0f, 340.0f, 0xFF58D8FF, 0.3f, 320.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(300.0f, 351.8f, 0xFFFFB860, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 18, 20.0f, 120.0f, 1000.0f, 380.0f, 0xFF58FFA8, 0xFFCFF4FF, 1.4f, 10.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.FUNDO, 500.0f, 200.0f, 260.0f, 120.0f, 0xFF8AE0FF, 0xFF8AE0FF, 10, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 90.0f, 330.0f, 60.0f, 30.0f, 0xFFCFF4FF, 0xFFCFF4FF, 5, 0.2f, 4, 4.0f, false, false),
            ),
)

private fun slime_azul_comer(): CenarioDef = def(
    "slime_azul", Ambiente.COMER, "comer", 0xFF040A1EL, 0xFF2A7AB0L, 0xFF8AE0FFL, 0xFF06122EL,
    listOf(0xFF2A4A7AL, 0xFF4A78B0L, 0xFF2A4A78L, 0xFF4A3A2AL, 0xFF7A9AC0L, 0xFFC8E8FFL, 0xFF8AE0FFL, 0xFF58D8FFL),
    listOf(
                lz(200.0f, 150.0f, 32.0f, 0xFFFFB860, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 130.0f, 32.0f, 0xFFFFB860, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(157.1f, 92.6f, 34.0f, 0xFF58D8FF, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(271.4f, 100.9f, 34.0f, 0xFFFFD890, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(385.7f, 88.9f, 34.0f, 0xFFFFB860, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(170.0f, 351.6f, 47.6f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(215.0f, 357.6f, 33.6f, 0xFFA0B8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(300.0f, 322.0f, 36.0f, 0xFF58D8FF, 0.5f, TipoLuz.CHAMA_COR, P.MEIO),
                lz(970.0f, 347.0f, 65.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(640.0f, 360.0f, 28.0f, 0xFFFF9A40, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(790.0f, 312.0f, 60.0f, 0xFFFFB860, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 150.0f, 0xFFFFB860, 0.4f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(480.0f, 130.0f, 0xFFFFB860, 0.4f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(300.0f, 322.0f, 0xFF58D8FF, 0.5f, 234.0f, 20.0f, 0.6f, false, P.MEIO),
                fl(970.0f, 347.0f, 0xFF58D8FF, 0.3f, 250.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(790.0f, 312.0f, 0xFFFFB860, 0.4f, 330.0f, 40.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 18, 20.0f, 120.0f, 1000.0f, 380.0f, 0xFF8AE0FF, 0xFFCFF4FF, 1.4f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 290.0f, 330.0f, 330.0f, 345.0f, 0xFFCFF4FF, 0xFFFFFFFF, 1.0f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.FUNDO, 620.0f, 235.0f, 70.0f, 36.0f, 0xFFCFF4FF, 0xFFCFF4FF, 6, 0.3f, 6, 4.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 80.0f, 240.0f, 600.0f, 100.0f, 0xFF8AE0FF, 0xFF8AE0FF, 14, 0.9f, 7, 6.0f, false, false),
            ),
)

private fun slime_classico_trabalho(): CenarioDef = def(
    "slime_classico", Ambiente.TRABALHO, "trabalho", 0xFF5AB0E0L, 0xFFC0E090L, 0xFFD8FFB0L, 0xFF143018L,
    listOf(0xFF6A7A5AL, 0xFF9AAA7AL, 0xFF5A8A3AL, 0xFF6A4A2AL, 0xFF8A9A7AL, 0xFFD8C050L, 0xFFD8FFB0L, 0xFFA0FF80L),
    listOf(
                lz(95.2f, 29.3f, 34.0f, 0xFFFFD890, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(265.7f, 38.8f, 34.0f, 0xFFD8FFB0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(436.1f, 40.6f, 34.0f, 0xFFFFE8A0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(606.6f, 33.8f, 34.0f, 0xFFFFD890, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 150.0f, 180.0f, 0xFFFFF4C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 150.0f, 180.0f, 0xFFFFF4C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 337.2f, 35.2f, 0xFFA0FF80, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(160.0f, 150.0f, 0xFFFFF4C0, 0.5f, 810.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(460.0f, 150.0f, 0xFFFFF4C0, 0.5f, 810.0f, 90.0f, 0.1f, true, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 28, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFE8FFA0, 0xFFE8FFA0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 8, 0.0f, 0.0f, 1024.0f, 140.0f, 0xFF4AA048, 0xFFA8E070, 2.0f, 10.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 100.0f, 20.0f, 90.0f, 300.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 400.0f, 20.0f, 90.0f, 300.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.3f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 40.0f, 280.0f, 220.0f, 90.0f, 0xFFE8FFA0, 0xFFE8FFA0, 8, 0.8f, 5, 6.0f, false, true),
            ),
)

private fun slime_classico_lazer(): CenarioDef = def(
    "slime_classico", Ambiente.LAZER, "lazer", 0xFF2A3A6AL, 0xFF8AA860L, 0xFFC8FFA0L, 0xFF102018L,
    listOf(0xFF6A7A5AL, 0xFF9AAA7AL, 0xFF5A8A3AL, 0xFF6A4A2AL, 0xFF8A9A7AL, 0xFFD8C050L, 0xFFD8FFB0L, 0xFFA0FF80L),
    listOf(
                lz(200.0f, 292.0f, 72.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(500.0f, 292.0f, 72.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 292.0f, 72.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(110.0f, 72.2f, 34.0f, 0xFFFFF0A0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 85.2f, 34.0f, 0xFFA0FF80, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 85.2f, 34.0f, 0xFFE8FF90, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 72.2f, 34.0f, 0xFFFFF0A0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 60.0f, 200.0f, 0xFFC8FFA0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 302.0f, 28.8f, 0xFFA0FF80, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 361.9f, 30.0f, 0xFFE8FF90, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(470.0f, 361.2f, 25.2f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 60.0f, 0xFFC8FFA0, 0.2f, 900.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(560.0f, 302.0f, 0xFFA0FF80, 0.3f, 162.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(600.0f, 361.9f, 0xFFE8FF90, 0.3f, 165.0f, 30.0f, 0.5f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAGALUME, 30, 24.0f, 160.0f, 1000.0f, 390.0f, 0xFFE8FF90, 0xFFA0FF80, 1.5f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 10, 0.0f, 330.0f, 1024.0f, 392.0f, 0xFFC8E8B0, 0xFFE8FFE0, 1.5f, 9.0f, false, 0.3f, P.MEIO),
                em(TipoParticula.BRILHO, 20, 0.0f, 100.0f, 1024.0f, 380.0f, 0xFFC8FFA0, 0xFFC8FFA0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFC8D0C0, 0xFFC8D0C0, 3, 0.5f, 5, 44.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 100.0f, 0xFF1A2A2A, 0xFF1A2A2A, 3, 1.0f, 6, 6.0f, false, false),
            ),
)

private fun slime_classico_casa(): CenarioDef = def(
    "slime_classico", Ambiente.CASA, "casa", 0xFF5AB0E0L, 0xFFC0E090L, 0xFFD8FFB0L, 0xFF143018L,
    listOf(0xFF6A7A5AL, 0xFF9AAA7AL, 0xFF5A8A3AL, 0xFF6A4A2AL, 0xFF8A9A7AL, 0xFFD8C050L, 0xFFD8FFB0L, 0xFFA0FF80L),
    listOf(
                lz(240.0f, 150.0f, 28.8f, 0xFFD8FFB0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(530.0f, 150.0f, 28.8f, 0xFFD8FFB0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(355.0f, 190.0f, 160.0f, 0xFFFFF4C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(34.9f, 182.8f, 50.0f, 0xFFFFF0B0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(244.4f, 193.9f, 50.0f, 0xFFFFF0B0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(453.8f, 195.5f, 50.0f, 0xFFFFF0B0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(663.3f, 187.5f, 50.0f, 0xFFFFF0B0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 365.0f, 28.6f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(620.0f, 332.0f, 56.0f, 0xFFC8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(60.0f, 351.8f, 40.0f, 0xFFD8FFB0, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(240.0f, 150.0f, 0xFFD8FFB0, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(530.0f, 150.0f, 0xFFD8FFB0, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(355.0f, 190.0f, 0xFFFFF4C0, 0.5f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(34.9f, 182.8f, 0xFFFFF0B0, 0.2f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(453.8f, 195.5f, 0xFFFFF0B0, 0.2f, 200.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(60.0f, 351.8f, 0xFFD8FFB0, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFE8FFA0, 0xFFE8FFA0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 160.0f, 1000.0f, 380.0f, 0xFFE8FF90, 0xFFA0FF80, 1.4f, 12.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 320.0f, 130.0f, 100.0f, 210.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.3f, 3, 6.0f, false, false),
            ),
)

private fun slime_classico_comer(): CenarioDef = def(
    "slime_classico", Ambiente.COMER, "comer", 0xFF5AB0E0L, 0xFFC0E090L, 0xFFFFF4C0L, 0xFF143018L,
    listOf(0xFF6A7A5AL, 0xFF9AAA7AL, 0xFF5A8A3AL, 0xFF6A4A2AL, 0xFF8A9A7AL, 0xFFD8C050L, 0xFFD8FFB0L, 0xFFA0FF80L),
    listOf(
                lz(230.0f, 90.0f, 32.0f, 0xFFFFF0A0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(540.0f, 90.0f, 32.0f, 0xFFFFF0A0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 40.0f, 220.0f, 0xFFFFF4C0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(50.3f, 74.2f, 60.0f, 0xFFFFF0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(232.3f, 91.5f, 60.0f, 0xFFFFF0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(414.3f, 95.8f, 60.0f, 0xFFFFF0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(596.3f, 87.2f, 60.0f, 0xFFFFF0A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(100.0f, 20.0f, 240.0f, 0xFFFFF4C0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 363.0f, 33.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(390.0f, 363.0f, 30.0f, 0xFFE8FF90, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(230.0f, 90.0f, 0xFFFFF0A0, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(540.0f, 90.0f, 0xFFFFF0A0, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(160.0f, 40.0f, 0xFFFFF4C0, 0.4f, 990.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(50.3f, 74.2f, 0xFFFFF0A0, 0.2f, 240.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(414.3f, 95.8f, 0xFFFFF0A0, 0.2f, 240.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(100.0f, 20.0f, 0xFFFFF4C0, 0.4f, 1320.0f, 60.0f, 0.1f, true, P.FUNDO),
                fl(620.0f, -40.0f, 0xFFFFF0C0, 0.6f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(390.0f, 363.0f, 0xFFE8FF90, 0.3f, 165.0f, 30.0f, 0.5f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 14, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF4AA048, 0xFFA8E070, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 12, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFC8FF90, 1.4f, 12.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 30, 0.0f, 80.0f, 1024.0f, 380.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 0.0f, 200.0f, 1024.0f, 380.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.1f, 8.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 6, 0.0f, 60.0f, 1024.0f, 320.0f, 0xFF6AC058, 0xFFFFD0E0, 1.0f, 10.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 150.0f, 0.0f, 70.0f, 340.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.3f, 2, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 460.0f, 0.0f, 80.0f, 340.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 100.0f, 0xFFF4FFF0, 0xFFF4FFF0, 3, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 380.0f, 260.0f, 300.0f, 120.0f, 0xFFFFF0A0, 0xFFFFF0A0, 10, 0.7f, 12, 9.0f, false, true),
            ),
)

private fun slime_cosmico_trabalho(): CenarioDef = def(
    "slime_cosmico", Ambiente.TRABALHO, "trabalho", 0xFF04021AL, 0xFF1A0C4AL, 0xFF58F0FFL, 0xFF0A0A2EL,
    listOf(0xFF3A3A6AL, 0xFF6A6AA8L, 0xFF2A2A52L, 0xFF4A4A7AL, 0xFF8A94B8L, 0xFFFFD878L, 0xFFC8A8FFL, 0xFF58F0FFL),
    listOf(
                lz(70.0f, 120.0f, 96.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(70.0f, 190.0f, 96.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 120.0f, 96.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 190.0f, 96.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(20.0f, 125.0f, 50.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(20.0f, 255.0f, 50.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(748.0f, 125.0f, 50.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(748.0f, 255.0f, 50.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 56.0f, 84.0f, 0xFFC8F8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 56.0f, 84.0f, 0xFFFFD0F8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 150.0f, 200.0f, 0xFFA8C8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(230.0f, 307.2f, 140.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(660.0f, 298.0f, 68.0f, 0xFFFFD070, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(810.0f, 249.0f, 30.0f, 0xFFFF6AD0, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 333.5f, 78.0f, 0xFF58F0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(980.0f, 323.6f, 56.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(100.0f, 332.0f, 44.0f, 0xFFFF6AD0, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(20.0f, 190.0f, 0xFFFF6AD0, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(748.0f, 190.0f, 0xFF58F0FF, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(120.0f, 56.0f, 0xFFC8F8FF, 0.3f, 420.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(650.0f, 56.0f, 0xFFFFD0F8, 0.3f, 420.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(300.0f, 150.0f, 0xFFA8C8FF, 0.4f, 900.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(660.0f, 298.0f, 0xFFFFD070, 0.6f, 374.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(100.0f, 332.0f, 0xFFFF6AD0, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFC8F8FF, 0xFFFF6AD0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 8, 200.0f, 330.0f, 830.0f, 392.0f, 0xFF58F0FF, 0xFFFF6AD0, 1.2f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 180.0f, 50.0f, 400.0f, 190.0f, 0xFFFFFFFF, 0xFFFFFFFF, 26, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.FUNDO, 180.0f, 60.0f, 380.0f, 120.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1, 0.9f, 4, 9.0f, false, false),
            ),
)

private fun slime_cosmico_lazer(): CenarioDef = def(
    "slime_cosmico", Ambiente.LAZER, "lazer", 0xFF04021AL, 0xFF1A0C4AL, 0xFFC8A8FFL, 0xFF0A0A2EL,
    listOf(0xFF3A3A6AL, 0xFF6A6AA8L, 0xFF2A2A52L, 0xFF4A4A7AL, 0xFF8A94B8L, 0xFFFFD878L, 0xFFC8A8FFL, 0xFF58F0FFL),
    listOf(
                lz(400.0f, 200.0f, 200.0f, 0xFFC8A8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(820.0f, 274.5f, 78.0f, 0xFFFF6AD0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 282.0f, 51.2f, 0xFF58F0FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 281.0f, 30.0f, 0xFF58F0FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(740.0f, 358.0f, 32.0f, 0xFF58F0FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 200.0f, 0xFFC8A8FF, 0.3f, 900.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(820.0f, 274.5f, 0xFFFF6AD0, 0.5f, 300.0f, 40.0f, 0.2f, false, P.MEIO),
                fl(700.0f, 282.0f, 0xFF58F0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(740.0f, 358.0f, 0xFF58F0FF, 0.5f, 220.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 50, 0.0f, 40.0f, 1024.0f, 390.0f, 0xFFC8F8FF, 0xFFFF6AD0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 250.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 5, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 40.0f, 40.0f, 400.0f, 140.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1, 0.9f, 6, 8.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 180.0f, 250.0f, 110.0f, 130.0f, 0xFFFF6AD0, 0xFFFF6AD0, 8, 0.9f, 7, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 300.0f, 340.0f, 420.0f, 80.0f, 0xFF58F0FF, 0xFFFF6AD0, 14, 0.8f, 7, 5.0f, false, true),
            ),
)

private fun slime_cosmico_casa(): CenarioDef = def(
    "slime_cosmico", Ambiente.CASA, "casa", 0xFF04021AL, 0xFF1A0C4AL, 0xFFC8A8FFL, 0xFF0A0A2EL,
    listOf(0xFF3A3A6AL, 0xFF6A6AA8L, 0xFF2A2A52L, 0xFF4A4A7AL, 0xFF8A94B8L, 0xFFFFD878L, 0xFFC8A8FFL, 0xFF58F0FFL),
    listOf(
                lz(111.0f, 60.0f, 50.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(293.0f, 60.0f, 50.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(475.0f, 60.0f, 50.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(657.0f, 60.0f, 50.0f, 0xFFFF6AD0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(355.0f, 150.0f, 160.0f, 0xFFA8C8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 316.0f, 52.8f, 0xFF58F0FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 342.0f, 72.0f, 0xFFFF6AD0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(420.0f, 350.4f, 40.0f, 0xFFFFB0F0, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 60.0f, 0xFFFF6AD0, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(355.0f, 150.0f, 0xFFA8C8FF, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(640.0f, 316.0f, 0xFF58F0FF, 0.8f, 290.4f, 30.0f, 0.3f, false, P.MEIO),
                fl(420.0f, 350.4f, 0xFFFFB0F0, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFC8F8FF, 0xFFC8F8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 90.0f, 60.0f, 600.0f, 200.0f, 0xFFFFFFFF, 0xFFFFFFFF, 20, 0.9f, 8, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.FUNDO, 300.0f, 80.0f, 200.0f, 100.0f, 0xFF9FE8FF, 0xFF9FE8FF, 1, 0.9f, 3, 11.0f, false, false),
            ),
)

private fun slime_cosmico_comer(): CenarioDef = def(
    "slime_cosmico", Ambiente.COMER, "comer", 0xFF04021AL, 0xFF1A0C4AL, 0xFFC8A8FFL, 0xFF0A0A2EL,
    listOf(0xFF3A3A6AL, 0xFF6A6AA8L, 0xFF2A2A52L, 0xFF4A4A7AL, 0xFF8A94B8L, 0xFFFFD878L, 0xFFC8A8FFL, 0xFF58F0FFL),
    listOf(
                lz(110.0f, 300.0f, 50.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(290.0f, 300.0f, 50.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 300.0f, 50.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 300.0f, 50.0f, 0xFF58F0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 56.0f, 112.0f, 0xFFC8F8FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 56.0f, 112.0f, 0xFFFFD0F8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 150.0f, 200.0f, 0xFFA8C8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 330.8f, 84.0f, 0xFFA8FF9A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(210.0f, 339.0f, 84.0f, 0xFFFF6AD0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(260.0f, 344.5f, 84.0f, 0xFF58F0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(380.0f, 323.6f, 70.0f, 0xFFA8FF9A, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 300.0f, 0xFF58F0FF, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(200.0f, 56.0f, 0xFFC8F8FF, 0.4f, 560.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(560.0f, 56.0f, 0xFFFFD0F8, 0.4f, 560.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(380.0f, 150.0f, 0xFFA8C8FF, 0.4f, 900.0f, 90.0f, 0.1f, true, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 28, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFC8F8FF, 0xFFC8F8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 720.0f, 290.0f, 880.0f, 330.0f, 0xFFC8F8FF, 0xFFFFFFFF, 1.1f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 60.0f, 50.0f, 650.0f, 200.0f, 0xFFFFFFFF, 0xFFFFFFFF, 26, 0.9f, 9, 6.0f, false, false),
                vv(TipoVivo.COMETA, P.FUNDO, 100.0f, 70.0f, 500.0f, 110.0f, 0xFFFFB0F0, 0xFFFFB0F0, 1, 0.9f, 5, 10.0f, false, false),
            ),
)

private fun slime_doce_trabalho(): CenarioDef = def(
    "slime_doce", Ambiente.TRABALHO, "trabalho", 0xFF8AD0FFL, 0xFFFFE8C8L, 0xFFFFF0D0L, 0xFF6A2A4AL,
    listOf(0xFFE8B0C8L, 0xFFEEB0C8L, 0xFFF0A0C0L, 0xFF9A5A3AL, 0xFFE8E8F0L, 0xFFFFD870L, 0xFFFFF0D0L, 0xFFFFB0D0L),
    listOf(
                lz(369.3f, 47.0f, 20.0f, 0xFFFFF0A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(384.0f, 47.0f, 20.0f, 0xFFFFF0A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(398.7f, 47.0f, 20.0f, 0xFFFFF0A0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(103.8f, 41.9f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(291.2f, 51.6f, 34.0f, 0xFFFFB0D0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(478.8f, 51.6f, 34.0f, 0xFFFFD890, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(666.2f, 41.9f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 110.0f, 170.0f, 0xFFFFF0D0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(130.0f, 274.6f, 24.0f, 0xFFFFC060, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(630.0f, 322.0f, 90.0f, 0xFFFFB060, 0.4f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(380.0f, 110.0f, 0xFFFFF0D0, 0.5f, 765.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(630.0f, 322.0f, 0xFFFFB060, 0.7f, 400.0f, 40.0f, 0.5f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0F0, 0xFFFFFFFF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 580.0f, 290.0f, 680.0f, 340.0f, 0xFFFFC060, 0xFFFF9040, 1.0f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 630.0f, 300.0f, 50.0f, 10.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.2f, 3, 5.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 50.0f, 100.0f, 290.0f, 0xFFFFF4D0, 0xFFFFF4D0, 1, 0.2f, 2, 6.0f, false, false),
            ),
)

private fun slime_doce_lazer(): CenarioDef = def(
    "slime_doce", Ambiente.LAZER, "lazer", 0xFF8AD0FFL, 0xFFFFE8C8L, 0xFFFFF0D0L, 0xFF6A2A4AL,
    listOf(0xFFE8B0C8L, 0xFFEEB0C8L, 0xFFF0A0C0L, 0xFF9A5A3AL, 0xFFE8E8F0L, 0xFFFFD870L, 0xFFFFF0D0L, 0xFFFFB0D0L),
    listOf(
                lz(560.0f, 276.0f, 70.0f, 0xFFFFD070, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 150.0f, 220.0f, 0xFFFFF0D0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(920.0f, 308.8f, 24.0f, 0xFFFFC060, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(70.0f, 272.0f, 50.0f, 0xFFFFE0F0, 0.2f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 150.0f, 0xFFFFF0D0, 0.3f, 990.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(620.0f, -40.0f, 0xFFFFF0D0, 0.5f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(70.0f, 272.0f, 0xFFFFE0F0, 0.3f, 275.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 80.0f, 1024.0f, 390.0f, 0xFFFFFFFF, 0xFFFFE0F0, 1.6f, 5.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 10, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFFFF7AA8, 0xFFFFE04A, 2.0f, 10.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFF4F8, 0xFFFFF4F8, 4, 0.8f, 5, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 100.0f, 0xFFC07AA0, 0xFFC07AA0, 3, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.FUNDO, 40.0f, 200.0f, 700.0f, 110.0f, 0xFFFFFFFF, 0xFFFFFFFF, 14, 0.7f, 7, 6.0f, false, true),
            ),
)

private fun slime_doce_casa(): CenarioDef = def(
    "slime_doce", Ambiente.CASA, "casa", 0xFF8AD0FFL, 0xFFFFE8C8L, 0xFFFFE0D0L, 0xFF6A2A4AL,
    listOf(0xFFE8B0C8L, 0xFFEEB0C8L, 0xFFF0A0C0L, 0xFF9A5A3AL, 0xFFE8E8F0L, 0xFFFFD870L, 0xFFFFF0D0L, 0xFFFFB0D0L),
    listOf(
                lz(200.0f, 120.0f, 32.0f, 0xFFF0A0C0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(540.0f, 120.0f, 32.0f, 0xFFF0A0C0, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(95.2f, 48.6f, 34.0f, 0xFF8AE0C8, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(265.7f, 57.0f, 34.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(436.1f, 58.6f, 34.0f, 0xFFFFB0D0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(606.6f, 52.6f, 34.0f, 0xFF8AE0C8, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 130.0f, 150.0f, 0xFFFFF0D0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 331.2f, 24.0f, 0xFFFFC060, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(340.0f, 350.4f, 40.0f, 0xFFFFD0E0, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 120.0f, 0xFFF0A0C0, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(540.0f, 120.0f, 0xFFF0A0C0, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(380.0f, 130.0f, 0xFFFFF0D0, 0.4f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(340.0f, 350.4f, 0xFFFFD0E0, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0F0, 0xFFFFE0F0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 70.0f, 100.0f, 270.0f, 0xFFFFF4D0, 0xFFFFF4D0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFFFFF4F8, 0xFFFFF4F8, 3, 0.8f, 8, 40.0f, false, false),
            ),
)

private fun slime_doce_comer(): CenarioDef = def(
    "slime_doce", Ambiente.COMER, "comer", 0xFF8AD0FFL, 0xFFFFE8C8L, 0xFFFFF4E0L, 0xFF2A5A5AL,
    listOf(0xFFE8B0C8L, 0xFFEEB0C8L, 0xFFF0A0C0L, 0xFF9A5A3AL, 0xFFE8E8F0L, 0xFFFFD870L, 0xFFFFF0D0L, 0xFFFFB0D0L),
    listOf(
                lz(328.3f, 112.0f, 50.0f, 0xFFFF5A9A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 112.0f, 50.0f, 0xFFFF5A9A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(441.7f, 112.0f, 50.0f, 0xFFFF5A9A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 100.0f, 38.4f, 0xFFFFB0D0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 150.0f, 38.4f, 0xFF8AE0C8, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 150.0f, 38.4f, 0xFFFFE08A, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(540.0f, 100.0f, 38.4f, 0xFFFFB0D0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(175.0f, 150.0f, 170.0f, 0xFFFFF4E0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(695.0f, 150.0f, 170.0f, 0xFFFFF4E0, 0.3f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(385.0f, 112.0f, 0xFFFF5A9A, 0.3f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(200.0f, 100.0f, 0xFFFFB0D0, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 150.0f, 0xFF8AE0C8, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(440.0f, 150.0f, 0xFFFFE08A, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(540.0f, 100.0f, 0xFFFFB0D0, 0.4f, 216.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(175.0f, 150.0f, 0xFFFFF4E0, 0.5f, 765.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(695.0f, 150.0f, 0xFFFFF4E0, 0.5f, 765.0f, 90.0f, 0.1f, true, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFFFFF, 0xFFFFE0F0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 120.0f, 280.0f, 260.0f, 320.0f, 0xFFE8FFFF, 0xFFFFFFFF, 1.0f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 60.0f, 70.0f, 100.0f, 280.0f, 0xFFFFF4D0, 0xFFFFF4D0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 580.0f, 70.0f, 100.0f, 280.0f, 0xFFFFF4D0, 0xFFFFF4D0, 1, 0.2f, 4, 6.0f, false, false),
            ),
)

private fun slime_metal_trabalho(): CenarioDef = def(
    "slime_metal", Ambiente.TRABALHO, "trabalho", 0xFF5A6A80L, 0xFFE8C888L, 0xFFFFB060L, 0xFF1A1E28L,
    listOf(0xFF5A6272L, 0xFF8A94A8L, 0xFF4A5060L, 0xFF6A4A30L, 0xFF9AA4B4L, 0xFFD8A040L, 0xFFFFB060L, 0xFFFF8A3AL),
    listOf(
                lz(475.0f, 153.0f, 105.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(546.0f, 168.0f, 78.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(111.0f, 332.0f, 50.0f, 0xFFFF8A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(293.0f, 332.0f, 50.0f, 0xFFFF8A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(475.0f, 332.0f, 50.0f, 0xFFFF8A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(657.0f, 332.0f, 50.0f, 0xFFFF8A3A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 73.0f, 70.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 55.0f, 70.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 120.0f, 160.0f, 0xFFFFD8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 317.2f, 35.2f, 0xFFFF8A3A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(734.0f, 238.0f, 30.0f, 0xFFFF8A3A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(880.0f, 340.0f, 81.0f, 0xFFFF8A3A, 0.8f, TipoLuz.BRASA, P.MEIO),
            ),
    listOf(
                fl(384.0f, 332.0f, 0xFFFF8A3A, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(200.0f, 73.0f, 0xFFFFD890, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(480.0f, 55.0f, 0xFFFFD890, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(380.0f, 120.0f, 0xFFFFD8A0, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(880.0f, 340.0f, 0xFFFF8A3A, 0.9f, 585.0f, 40.0f, 0.9f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 14, 850.0f, 290.0f, 920.0f, 350.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 300.0f, 20.0f, 380.0f, 100.0f, 0xFFC8C8D0, 0xFFFFFFFF, 1.2f, 5.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.MEIO, 868.0f, 296.0f, 26.0f, 30.0f, 0xFFFF8A3A, 0xFFFFE090, 1, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 340.0f, 40.0f, 50.0f, 14.0f, 0xFFC8C8D0, 0xFFC8C8D0, 4, 0.2f, 4, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 380.0f, 230.0f, 260.0f, 160.0f, 0xFFFFC060, 0xFFFF8030, 10, 0.7f, 5, 4.0f, false, true),
            ),
)

private fun slime_metal_lazer(): CenarioDef = def(
    "slime_metal", Ambiente.LAZER, "lazer", 0xFF5A6A80L, 0xFFE8C888L, 0xFFFFD8A0L, 0xFF1A1E28L,
    listOf(0xFF5A6272L, 0xFF8A94A8L, 0xFF4A5060L, 0xFF6A4A30L, 0xFF9AA4B4L, 0xFFD8A040L, 0xFFFFB060L, 0xFFFF8A3AL),
    listOf(
                lz(560.0f, 120.0f, 220.0f, 0xFFFFD8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 193.0f, 70.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(580.0f, 334.0f, 34.0f, 0xFFFF8A3A, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(520.0f, 291.0f, 30.0f, 0xFF58FF9A, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(230.0f, 312.0f, 60.0f, 0xFFFFD890, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(560.0f, 120.0f, 0xFFFFD8A0, 0.3f, 990.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(160.0f, 193.0f, 0xFFFFD890, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(620.0f, -40.0f, 0xFFFFD8A0, 0.5f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(580.0f, 334.0f, 0xFFFF8A3A, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
                fl(230.0f, 312.0f, 0xFFFFD890, 0.3f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 10, 560.0f, 300.0f, 600.0f, 350.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 140.0f, 1024.0f, 340.0f, 0xFFB8A890, 0xFFB8A890, 1.0f, 8.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 40.0f, 512.0f, 100.0f, 0xFF8A8A94, 0xFF8A8A94, 3, 0.7f, 5, 40.0f, false, false),
                vv(TipoVivo.COLUNA, P.LONGE, 200.0f, 340.0f, 120.0f, 30.0f, 0xFF6A6A74, 0xFF6A6A74, 4, 0.3f, 6, 7.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 100.0f, 0xFF222630, 0xFF222630, 3, 1.0f, 7, 6.0f, false, false),
            ),
)

private fun slime_metal_casa(): CenarioDef = def(
    "slime_metal", Ambiente.CASA, "casa", 0xFF1A2030L, 0xFFC8884AL, 0xFF58D8FFL, 0xFF10141EL,
    listOf(0xFF5A6272L, 0xFF8A94A8L, 0xFF4A5060L, 0xFF6A4A30L, 0xFF9AA4B4L, 0xFFD8A040L, 0xFFFFB060L, 0xFFFF8A3AL),
    listOf(
                lz(111.0f, 40.0f, 50.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(293.0f, 40.0f, 50.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(475.0f, 40.0f, 50.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(657.0f, 40.0f, 50.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(265.0f, 153.0f, 105.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(70.0f, 270.0f, 90.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 63.0f, 70.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 63.0f, 70.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 150.0f, 150.0f, 0xFF9AE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(160.0f, 324.0f, 180.0f, 0xFF58D8FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 320.7f, 70.0f, 0xFFFF8A3A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(540.0f, 350.4f, 40.0f, 0xFFFFB060, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 40.0f, 0xFF58D8FF, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(120.0f, 63.0f, 0xFFFFD890, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(520.0f, 63.0f, 0xFFFFD890, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(385.0f, 150.0f, 0xFF9AE8FF, 0.3f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(540.0f, 350.4f, 0xFFFFB060, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFF9AE8FF, 0xFF9AE8FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 20.0f, 240.0f, 120.0f, 330.0f, 0xFF9AE8FF, 0xFFFFFFFF, 1.0f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 150.0f, 300.0f, 70.0f, 40.0f, 0xFF58D8FF, 0xFF58D8FF, 6, 0.3f, 3, 3.0f, false, true),
                vv(TipoVivo.ESTRELAS, P.FUNDO, 330.0f, 80.0f, 100.0f, 100.0f, 0xFFFFD8A0, 0xFFFFD8A0, 6, 0.8f, 4, 6.0f, false, false),
            ),
)

private fun slime_metal_comer(): CenarioDef = def(
    "slime_metal", Ambiente.COMER, "comer", 0xFF1A2030L, 0xFFC8884AL, 0xFFFFB060L, 0xFF10141EL,
    listOf(0xFF5A6272L, 0xFF8A94A8L, 0xFF4A5060L, 0xFF6A4A30L, 0xFF9AA4B4L, 0xFFD8A040L, 0xFFFFB060L, 0xFFFF8A3AL),
    listOf(
                lz(94.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(110.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(126.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(384.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(400.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(416.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(634.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(650.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(666.0f, 77.0f, 20.0f, 0xFFFFB060, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(90.0f, 220.0f, 32.4f, 0xFFFF8A3A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(700.0f, 220.0f, 32.4f, 0xFFFF8A3A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(260.0f, 330.0f, 50.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 330.0f, 50.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(500.0f, 330.0f, 50.0f, 0xFF58D8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(245.0f, 98.0f, 135.0f, 0xFFFFD04A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 140.0f, 150.0f, 0xFFFFB060, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(300.0f, 332.0f, 34.0f, 0xFFFF8A3A, 0.6f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(90.0f, 220.0f, 0xFFFF8A3A, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(700.0f, 220.0f, 0xFFFF8A3A, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(380.0f, 330.0f, 0xFF58D8FF, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(380.0f, 140.0f, 0xFFFFB060, 0.2f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(300.0f, 332.0f, 0xFFFF8A3A, 0.5f, 221.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 10, 280.0f, 300.0f, 320.0f, 350.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 8, 650.0f, 290.0f, 900.0f, 330.0f, 0xFFFFFFFF, 0xFFD8D8E0, 1.1f, 4.0f, false, 0.2f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.FUNDO, 88.0f, 190.0f, 18.0f, 26.0f, 0xFFFF8A3A, 0xFFFFE090, 1, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.FUNDO, 698.0f, 190.0f, 18.0f, 26.0f, 0xFFFF8A3A, 0xFFFFE090, 1, 0.9f, 5, 6.0f, false, false),
            ),
)

private fun slime_moedas_trabalho(): CenarioDef = def(
    "slime_moedas", Ambiente.TRABALHO, "trabalho", 0xFF0A1228L, 0xFF5A6A98L, 0xFFFFE8A0L, 0xFF101624L,
    listOf(0xFF5A6478L, 0xFF8A96ACL, 0xFF4A5468L, 0xFF6A4A30L, 0xFFAAB4C8L, 0xFFF0C040L, 0xFFFFE8A0L, 0xFFFFD060L),
    listOf(
                lz(480.0f, 237.0f, 130.0f, 0xFFFFB040, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(336.7f, 47.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(350.0f, 47.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(363.3f, 47.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(325.0f, 82.0f, 105.0f, 0xFF58FF9A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(405.0f, 82.0f, 105.0f, 0xFFF0C040, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(480.0f, 90.0f, 160.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 33.0f, 70.0f, 0xFFFFE090, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 33.0f, 70.0f, 0xFFFFE090, 0.4f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(480.0f, 237.0f, 0xFFFFC050, 0.7f, 600.0f, 70.0f, 0.2f, false, P.FUNDO),
                fl(480.0f, 90.0f, 0xFFFFE8A0, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(150.0f, 33.0f, 0xFFFFE090, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(600.0f, 33.0f, 0xFFFFE090, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 6, 280.0f, 330.0f, 760.0f, 392.0f, 0xFFFFD870, 0xFFFFFFFF, 1.2f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.FUNDO, 390.0f, 270.0f, 180.0f, 60.0f, 0xFFFFE090, 0xFFFFE090, 8, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 40.0f, 80.0f, 300.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1, 0.2f, 2, 6.0f, false, false),
            ),
)

private fun slime_moedas_lazer(): CenarioDef = def(
    "slime_moedas", Ambiente.LAZER, "lazer", 0xFF1A1008L, 0xFFD8A030L, 0xFFFFD060L, 0xFF2A1808L,
    listOf(0xFF5A6478L, 0xFF8A96ACL, 0xFF4A5468L, 0xFF6A4A30L, 0xFFAAB4C8L, 0xFFF0C040L, 0xFFFFE8A0L, 0xFFFFD060L),
    listOf(
                lz(140.0f, 207.0f, 198.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 227.0f, 176.0f, 0xFFFFC050, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 162.0f, 81.6f, 0xFFFFB040, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 150.0f, 220.0f, 0xFFFFD870, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(120.0f, 140.0f, 36.0f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(650.0f, 140.0f, 36.0f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(240.0f, 350.2f, 48.6f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(240.0f, 332.0f, 60.0f, 0xFFFFD870, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(31.0f, 312.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(40.0f, 308.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(49.0f, 312.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(140.0f, 207.0f, 0xFFFFC050, 0.5f, 648.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(600.0f, 227.0f, 0xFFFFC050, 0.5f, 576.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(380.0f, 162.0f, 0xFFFFC050, 0.6f, 320.0f, 60.0f, 0.3f, false, P.FUNDO),
                fl(380.0f, 150.0f, 0xFFFFD870, 0.4f, 990.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(120.0f, 140.0f, 0xFFFFB050, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(650.0f, 140.0f, 0xFFFFB050, 0.4f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(240.0f, 332.0f, 0xFFFFD870, 0.3f, 330.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(40.0f, 316.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 50, 0.0f, 60.0f, 1024.0f, 390.0f, 0xFFFFE080, 0xFFFFFFFF, 1.5f, 5.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.FUNDO, 30.0f, 100.0f, 700.0f, 210.0f, 0xFFFFE080, 0xFFFFE080, 26, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 380.0f, 300.0f, 40.0f, 30.0f, 0xFFFFE8A0, 0xFFFFE8A0, 5, 0.2f, 4, 4.0f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 40.0f, 330.0f, 960.0f, 70.0f, 0xFFFFE080, 0xFFFFD060, 14, 0.8f, 7, 6.0f, false, true),
            ),
)

private fun slime_moedas_casa(): CenarioDef = def(
    "slime_moedas", Ambiente.CASA, "casa", 0xFF0A1228L, 0xFF5A6A98L, 0xFFFFD870L, 0xFF101624L,
    listOf(0xFF5A6478L, 0xFF8A96ACL, 0xFF4A5468L, 0xFF6A4A30L, 0xFFAAB4C8L, 0xFFF0C040L, 0xFFFFE8A0L, 0xFFFFD060L),
    listOf(
                lz(200.0f, 110.0f, 28.8f, 0xFFFFD870, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 140.0f, 150.0f, 0xFFFFE8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(350.0f, 349.0f, 40.0f, 0xFFFFE090, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(200.0f, 110.0f, 0xFFFFD870, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(385.0f, 140.0f, 0xFFFFE8A0, 0.3f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(350.0f, 349.0f, 0xFFFFE090, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.MEIO, 70.0f, 250.0f, 260.0f, 60.0f, 0xFFFFE080, 0xFFFFE080, 10, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.ESTRELAS, P.FUNDO, 330.0f, 80.0f, 100.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 8, 0.9f, 4, 6.0f, false, false),
            ),
)

private fun slime_moedas_comer(): CenarioDef = def(
    "slime_moedas", Ambiente.COMER, "comer", 0xFF0A1228L, 0xFF5A6A98L, 0xFFFFE8B0L, 0xFF101624L,
    listOf(0xFF5A6478L, 0xFF8A96ACL, 0xFF4A5468L, 0xFF6A4A30L, 0xFFAAB4C8L, 0xFFF0C040L, 0xFFFFE8A0L, 0xFFFFD060L),
    listOf(
                lz(186.7f, 27.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(200.0f, 27.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(213.3f, 27.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(586.7f, 27.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(600.0f, 27.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(613.3f, 27.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(88.0f, 17.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(100.0f, 17.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(112.0f, 17.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(688.0f, 17.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(700.0f, 17.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(712.0f, 17.0f, 20.0f, 0xFFFFE090, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(195.0f, 150.0f, 150.0f, 0xFF9AC0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(645.0f, 150.0f, 150.0f, 0xFF9AC0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(730.0f, 192.5f, 81.6f, 0xFFFFB040, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(92.0f, 28.7f, 56.0f, 0xFFFFE090, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(284.0f, 38.7f, 56.0f, 0xFFFFE090, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(476.0f, 38.7f, 56.0f, 0xFFFFE090, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(668.0f, 28.7f, 56.0f, 0xFFFFE090, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(730.0f, 200.0f, 150.0f, 0xFFFFD060, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(30.0f, 362.0f, 70.0f, 0xFFFFD060, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(650.0f, 362.0f, 70.0f, 0xFFFFD060, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(240.0f, 350.4f, 40.0f, 0xFFFFE090, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(195.0f, 150.0f, 0xFF9AC0FF, 0.3f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(645.0f, 150.0f, 0xFF9AC0FF, 0.3f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(730.0f, 192.5f, 0xFFFFC050, 0.6f, 320.0f, 60.0f, 0.3f, false, P.FUNDO),
                fl(92.0f, 28.7f, 0xFFFFE090, 0.2f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(476.0f, 38.7f, 0xFFFFE090, 0.2f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(730.0f, 200.0f, 0xFFFFD060, 0.4f, 825.0f, 60.0f, 0.3f, false, P.FUNDO),
                fl(30.0f, 362.0f, 0xFFFFD060, 0.2f, 385.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(650.0f, 362.0f, 0xFFFFD060, 0.2f, 385.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(240.0f, 350.4f, 0xFFFFE090, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE8A0, 0xFFFFE8A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 700.0f, 270.0f, 780.0f, 300.0f, 0xFFFFFFFF, 0xFFE8E0D0, 1.1f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 70.0f, 60.0f, 700.0f, 170.0f, 0xFFFFE8B0, 0xFFFFE8B0, 14, 0.8f, 5, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 70.0f, 50.0f, 110.0f, 290.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1, 0.2f, 6, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 690.0f, 60.0f, 80.0f, 260.0f, 0xFFFFE080, 0xFFFFE080, 14, 0.9f, 6, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 20.0f, 280.0f, 120.0f, 70.0f, 0xFFFFD060, 0xFFFFD060, 8, 0.7f, 9, 7.0f, false, true),
            ),
)

private fun slime_rei_trabalho(): CenarioDef = def(
    "slime_rei", Ambiente.TRABALHO, "trabalho", 0xFF4A90E0L, 0xFFF8E0A8L, 0xFFFFE0A0L, 0xFF2A1018L,
    listOf(0xFF7A5A5AL, 0xFFB89A8AL, 0xFF8A6A5AL, 0xFF5A3020L, 0xFFE8B83AL, 0xFFE8B83AL, 0xFFFFE0A0L, 0xFFFFA850L),
    listOf(
                lz(129.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(143.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(157.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(171.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(549.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(563.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(577.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(591.0f, 77.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(90.0f, 200.0f, 34.2f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(660.0f, 200.0f, 34.2f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(380.0f, 140.0f, 170.0f, 0xFFFFE8B0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(31.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(40.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(49.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(241.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(250.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(259.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(90.0f, 200.0f, 0xFFFFB050, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(660.0f, 200.0f, 0xFFFFB050, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(380.0f, 140.0f, 0xFFFFE8B0, 0.5f, 765.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(40.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(250.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 28, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 20.0f, 280.0f, 280.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.0f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 40.0f, 100.0f, 300.0f, 0xFFFFE8B0, 0xFFFFE8B0, 1, 0.3f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 140.0f, 300.0f, 40.0f, 10.0f, 0xFFFFE0A0, 0xFFFFE0A0, 4, 0.1f, 4, 5.0f, false, false),
            ),
)

private fun slime_rei_lazer(): CenarioDef = def(
    "slime_rei", Ambiente.LAZER, "lazer", 0xFF4A90E0L, 0xFFF8E0A8L, 0xFFFFF0C0L, 0xFF1A3A20L,
    listOf(0xFF7A5A5AL, 0xFFB89A8AL, 0xFF8A6A5AL, 0xFF5A3020L, 0xFFE8B83AL, 0xFFE8B83AL, 0xFFFFE0A0L, 0xFFFFA850L),
    listOf(
                lz(385.0f, 180.0f, 160.0f, 0xFFFFE0A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 326.1f, 30.0f, 0xFFFFD070, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(385.0f, 180.0f, 0xFFFFE0A0, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(620.0f, -40.0f, 0xFFFFF0C0, 0.6f, 1200.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(640.0f, 326.1f, 0xFFFFD070, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 200.0f, 0xFF4AA048, 0xFFA8E070, 2.0f, 10.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 34, 0.0f, 80.0f, 1024.0f, 380.0f, 0xFFFFF0A0, 0xFFFFF0A0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 50.0f, 512.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.8f, 5, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 100.0f, 0xFF2A3A4A, 0xFF2A3A4A, 4, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.CRISTAL, P.MEIO, 130.0f, 280.0f, 60.0f, 60.0f, 0xFFCFF4FF, 0xFFCFF4FF, 8, 0.9f, 7, 6.0f, false, false),
            ),
)

private fun slime_rei_casa(): CenarioDef = def(
    "slime_rei", Ambiente.CASA, "casa", 0xFF2A1038L, 0xFFF0B068L, 0xFFFFC080L, 0xFF2A1018L,
    listOf(0xFF7A5A5AL, 0xFFB89A8AL, 0xFF8A6A5AL, 0xFF5A3020L, 0xFFE8B83AL, 0xFFE8B83AL, 0xFFFFE0A0L, 0xFFFFA850L),
    listOf(
                lz(366.0f, 27.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(378.0f, 27.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(390.0f, 27.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(402.0f, 27.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(190.0f, 190.0f, 32.4f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(570.0f, 190.0f, 32.4f, 0xFFFFB050, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(385.0f, 150.0f, 150.0f, 0xFFFFD8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(771.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(780.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(789.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(340.0f, 349.0f, 40.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(190.0f, 190.0f, 0xFFFFB050, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(570.0f, 190.0f, 0xFFFFB050, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(385.0f, 150.0f, 0xFFFFD8A0, 0.3f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(780.0f, 306.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(340.0f, 349.0f, 0xFFFFD890, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFE0A0, 0xFFFFE0A0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 740.0f, 280.0f, 820.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.0f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 320.0f, 60.0f, 120.0f, 160.0f, 0xFFFFFFFF, 0xFFFFFFFF, 10, 0.9f, 8, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 320.0f, 50.0f, 100.0f, 290.0f, 0xFFFFD890, 0xFFFFD890, 1, 0.2f, 3, 6.0f, false, false),
            ),
)

private fun slime_rei_comer(): CenarioDef = def(
    "slime_rei", Ambiente.COMER, "comer", 0xFF2A1038L, 0xFFF0B068L, 0xFFFFB060L, 0xFF2A1018L,
    listOf(0xFF7A5A5AL, 0xFFB89A8AL, 0xFF8A6A5AL, 0xFF5A3020L, 0xFFE8B83AL, 0xFFE8B83AL, 0xFFFFE0A0L, 0xFFFFA850L),
    listOf(
                lz(120.0f, 287.2f, 180.5f, 0xFFFF9040, 0.5f, TipoLuz.BRASA, P.FUNDO),
                lz(330.0f, 200.0f, 36.0f, 0xFFFFB050, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(480.0f, 200.0f, 36.0f, 0xFFFFB050, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(620.0f, 200.0f, 36.0f, 0xFFFFB050, 0.6f, TipoLuz.CHAMA, P.FUNDO),
                lz(682.0f, 67.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(694.0f, 67.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(706.0f, 67.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(718.0f, 67.0f, 20.0f, 0xFFFFD070, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(560.0f, 150.0f, 150.0f, 0xFFFFD8A0, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(641.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(650.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(659.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(921.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(930.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(939.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(120.0f, 287.2f, 0xFFFF9040, 0.9f, 608.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(330.0f, 200.0f, 0xFFFFB050, 0.5f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(480.0f, 200.0f, 0xFFFFB050, 0.5f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(620.0f, 200.0f, 0xFFFFB050, 0.5f, 260.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(560.0f, 150.0f, 0xFFFFD8A0, 0.3f, 675.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(650.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(930.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 14, 60.0f, 270.0f, 190.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAPOR, 6, 740.0f, 290.0f, 820.0f, 330.0f, 0xFFFFFFFF, 0xFFF0E8D8, 1.1f, 4.0f, false, 0.3f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.FUNDO, 118.0f, 250.0f, 50.0f, 60.0f, 0xFFFF9040, 0xFFFFE090, 2, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 790.0f, 330.0f, 60.0f, 10.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun slime_trovao_trabalho(): CenarioDef = def(
    "slime_trovao", Ambiente.TRABALHO, "trabalho", 0xFF0A0A1CL, 0xFF5A5A80L, 0xFF9AD0FFL, 0xFF080818L,
    listOf(0xFF3A3A52L, 0xFF6A6A8AL, 0xFF34344CL, 0xFF4A3A2AL, 0xFF8A94B0L, 0xFFFFE84AL, 0xFFFFE84AL, 0xFF9AD0FFL),
    listOf(
                lz(80.0f, 110.0f, 112.0f, 0xFF9AD0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(80.0f, 190.0f, 112.0f, 0xFFFFE84A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(670.0f, 110.0f, 112.0f, 0xFF9AD0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(670.0f, 190.0f, 112.0f, 0xFFFFE84A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(20.0f, 125.0f, 50.0f, 0xFF9AD0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(20.0f, 255.0f, 50.0f, 0xFF9AD0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(748.0f, 125.0f, 50.0f, 0xFFFFE84A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(748.0f, 255.0f, 50.0f, 0xFFFFE84A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(70.0f, 270.0f, 90.0f, 0xFFFFE84A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(670.0f, 270.0f, 90.0f, 0xFF9AD0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 73.0f, 70.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 73.0f, 70.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(370.0f, 150.0f, 200.0f, 0xFFCFE8FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 307.2f, 133.0f, 0xFF9AD0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(90.0f, 234.0f, 60.0f, 0xFF9AD0FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(700.0f, 197.2f, 60.0f, 0xFFFFE84A, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(820.0f, 239.0f, 30.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(900.0f, 333.5f, 78.0f, 0xFFFFE84A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(980.0f, 326.5f, 56.0f, 0xFFFFE84A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(250.0f, 332.0f, 60.0f, 0xFFFFE84A, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(20.0f, 190.0f, 0xFF9AD0FF, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(748.0f, 190.0f, 0xFFFFE84A, 0.2f, 260.0f, 50.0f, 0.1f, false, P.FUNDO),
                fl(200.0f, 73.0f, 0xFFFFE84A, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(560.0f, 73.0f, 0xFFFFE84A, 0.4f, 330.0f, 60.0f, 0.1f, false, P.FUNDO),
                fl(370.0f, 150.0f, 0xFFCFE8FF, 0.5f, 900.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(90.0f, 234.0f, 0xFF9AD0FF, 0.7f, 330.0f, 40.0f, 0.8f, false, P.MEIO),
                fl(700.0f, 197.2f, 0xFFFFE84A, 0.7f, 330.0f, 40.0f, 0.8f, false, P.MEIO),
                fl(250.0f, 332.0f, 0xFFFFE84A, 0.3f, 330.0f, 30.0f, 0.4f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 16, 60.0f, 220.0f, 140.0f, 340.0f, 0xFFFFE84A, 0xFFFFFFFF, 1.1f, 1.6f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 16, 670.0f, 200.0f, 750.0f, 340.0f, 0xFFFFE84A, 0xFFFFFFFF, 1.1f, 1.8f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFCFF0FF, 0xFFCFF0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CRISTAL, P.FUNDO, 250.0f, 50.0f, 240.0f, 250.0f, 0xFFFFFFFF, 0xFFFFFFFF, 8, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 250.0f, 50.0f, 240.0f, 290.0f, 0xFFCFE8FF, 0xFFCFE8FF, 1, 0.2f, 2, 6.0f, false, false),
            ),
)

private fun slime_trovao_lazer(): CenarioDef = def(
    "slime_trovao", Ambiente.LAZER, "lazer", 0xFF0A0A1CL, 0xFF5A5A80L, 0xFF9AD0FFL, 0xFF080818L,
    listOf(0xFF3A3A52L, 0xFF6A6A8AL, 0xFF34344CL, 0xFF4A3A2AL, 0xFF8A94B0L, 0xFFFFE84AL, 0xFFFFE84AL, 0xFF9AD0FFL),
    listOf(
                lz(90.0f, 122.0f, 60.0f, 0xFFFFE84A, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 85.2f, 60.0f, 0xFFFFE84A, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 140.4f, 60.0f, 0xFFFFE84A, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(200.0f, 257.0f, 30.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 257.0f, 30.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 257.0f, 30.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 80.0f, 260.0f, 0xFFCFE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(90.0f, 190.0f, 60.0f, 0xFFFFE84A, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 249.0f, 30.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(190.0f, 282.0f, 60.0f, 0xFFFFE84A, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(90.0f, 122.0f, 0xFFFFE84A, 0.7f, 330.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(330.0f, 85.2f, 0xFFFFE84A, 0.7f, 330.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(600.0f, 140.4f, 0xFFFFE84A, 0.7f, 330.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(380.0f, 80.0f, 0xFFCFE8FF, 0.4f, 1170.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(90.0f, 190.0f, 0xFFFFE84A, 0.7f, 330.0f, 40.0f, 0.8f, false, P.MEIO),
                fl(190.0f, 282.0f, 0xFFFFE84A, 0.4f, 330.0f, 40.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 18, 60.0f, 200.0f, 130.0f, 340.0f, 0xFFFFE84A, 0xFFFFFFFF, 1.1f, 1.6f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 12, 420.0f, 260.0f, 480.0f, 340.0f, 0xFFFFE84A, 0xFFFFFFFF, 1.1f, 2.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VENTO, 8, 0.0f, 120.0f, 1024.0f, 340.0f, 0xFF8AB8E8, 0xFF8AB8E8, 1.0f, 6.0f, false, 0.4f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 1024.0f, 392.0f, 0xFF8AB8E8, 0xFF8AB8E8, 60, 0.6f, 3, 1.2f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 20.0f, 512.0f, 140.0f, 0xFF2A2A46, 0xFF2A2A46, 3, 0.8f, 5, 34.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 320.0f, 0.0f, 70.0f, 300.0f, 0xFFFFF4A0, 0xFFFFF4A0, 1, 0.2f, 4, 6.0f, false, false),
            ),
)

private fun slime_trovao_casa(): CenarioDef = def(
    "slime_trovao", Ambiente.CASA, "casa", 0xFF0A0A1CL, 0xFF5A5A80L, 0xFFFFE84AL, 0xFF080818L,
    listOf(0xFF3A3A52L, 0xFF6A6A8AL, 0xFF34344CL, 0xFF4A3A2AL, 0xFF8A94B0L, 0xFFFFE84AL, 0xFFFFE84AL, 0xFF9AD0FFL),
    listOf(
                lz(190.0f, 110.0f, 28.8f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 110.0f, 28.8f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(550.0f, 270.0f, 90.0f, 0xFF9AD0FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(115.0f, 170.0f, 130.0f, 0xFFCFE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(385.0f, 170.0f, 130.0f, 0xFFCFE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(655.0f, 170.0f, 130.0f, 0xFFCFE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(430.0f, 270.8f, 60.0f, 0xFF9AD0FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 339.8f, 30.8f, 0xFFFFE84A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 342.0f, 72.0f, 0xFFFFE84A, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(340.0f, 350.4f, 40.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(190.0f, 110.0f, 0xFFFFE84A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(460.0f, 110.0f, 0xFFFFE84A, 0.3f, 162.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(115.0f, 170.0f, 0xFFCFE8FF, 0.4f, 585.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(385.0f, 170.0f, 0xFFCFE8FF, 0.4f, 585.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(655.0f, 170.0f, 0xFFCFE8FF, 0.4f, 585.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(430.0f, 270.8f, 0xFF9AD0FF, 0.7f, 330.0f, 40.0f, 0.8f, false, P.MEIO),
                fl(340.0f, 350.4f, 0xFFFFE84A, 0.4f, 220.0f, 40.0f, 0.1f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 12, 400.0f, 270.0f, 460.0f, 340.0f, 0xFF9AD0FF, 0xFFFFFFFF, 1.0f, 1.8f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 16, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFCFF0FF, 0xFFCFF0FF, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.FUNDO, 60.0f, 70.0f, 640.0f, 170.0f, 0xFF8AB8E8, 0xFF8AB8E8, 24, 0.7f, 3, 1.2f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 60.0f, 70.0f, 640.0f, 170.0f, 0xFFFFFFFF, 0xFFFFFFFF, 8, 0.9f, 4, 6.0f, false, false),
            ),
)

private fun slime_trovao_comer(): CenarioDef = def(
    "slime_trovao", Ambiente.COMER, "comer", 0xFF0A0A1CL, 0xFF5A5A80L, 0xFFFFB060L, 0xFF080818L,
    listOf(0xFF3A3A52L, 0xFF6A6A8AL, 0xFF34344CL, 0xFF4A3A2AL, 0xFF8A94B0L, 0xFFFFE84AL, 0xFFFFE84AL, 0xFF9AD0FFL),
    listOf(
                lz(120.0f, 149.6f, 60.0f, 0xFFFFE84A, 0.6f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 257.0f, 30.0f, 0xFFFFE84A, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(380.0f, 100.0f, 240.0f, 0xFFCFE8FF, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(800.0f, 272.0f, 32.0f, 0xFFFFE84A, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(230.0f, 366.0f, 46.0f, 0xFFFFB050, 0.7f, TipoLuz.BRASA, P.MEIO),
                lz(40.0f, 265.6f, 60.0f, 0xFF9AD0FF, 0.6f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(120.0f, 149.6f, 0xFFFFE84A, 0.7f, 330.0f, 40.0f, 0.8f, false, P.FUNDO),
                fl(380.0f, 100.0f, 0xFFCFE8FF, 0.4f, 1080.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(800.0f, 272.0f, 0xFFFFE84A, 0.4f, 180.0f, 40.0f, 0.3f, false, P.MEIO),
                fl(230.0f, 366.0f, 0xFFFFB050, 0.9f, 322.0f, 15.0f, 0.9f, false, P.MEIO),
                fl(40.0f, 265.6f, 0xFF9AD0FF, 0.7f, 330.0f, 40.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 12, 200.0f, 290.0f, 260.0f, 340.0f, 0xFFFFC060, 0xFFFF8030, 1.1f, 3.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 100.0f, 220.0f, 150.0f, 340.0f, 0xFF9AD0FF, 0xFFFFFFFF, 1.0f, 2.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NEVE, P.MEIO, 0.0f, 0.0f, 1024.0f, 392.0f, 0xFF8AB8E8, 0xFF8AB8E8, 60, 0.6f, 3, 1.2f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 212.0f, 300.0f, 36.0f, 40.0f, 0xFFFF9040, 0xFFFFE090, 2, 0.9f, 3, 6.0f, false, false),
            ),
)

private fun slime_vampiro_trabalho(): CenarioDef = def(
    "slime_vampiro", Ambiente.TRABALHO, "trabalho", 0xFF10041AL, 0xFF7A2A3AL, 0xFFFF8A8AL, 0xFF14040EL,
    listOf(0xFF4A2A44L, 0xFF7A4A6AL, 0xFF3A1E38L, 0xFF3A1A1AL, 0xFF9A8AA0L, 0xFFC8A050L, 0xFFFF8A8AL, 0xFFFFA0A0L),
    listOf(
                lz(230.0f, 200.0f, 34.2f, 0xFFFF8A5A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(520.0f, 200.0f, 34.2f, 0xFFFF8A5A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(363.2f, 17.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(373.6f, 17.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(384.0f, 17.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(394.4f, 17.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(404.8f, 17.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(380.0f, 150.0f, 180.0f, 0xFFFF6A6A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(190.0f, 324.0f, 40.0f, 0xFFFF9A8A, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(241.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(250.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(259.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(686.0f, 304.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(695.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(704.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(713.0f, 304.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(856.0f, 304.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(865.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(874.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(883.0f, 304.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(80.0f, 320.0f, 44.0f, 0xFFFF5A6A, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(230.0f, 200.0f, 0xFFFF8A5A, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(520.0f, 200.0f, 0xFFFF8A5A, 0.4f, 247.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(380.0f, 150.0f, 0xFFFF6A6A, 0.4f, 810.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(190.0f, 324.0f, 0xFFFF9A8A, 0.3f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(250.0f, 306.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(700.0f, 306.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(870.0f, 306.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(80.0f, 320.0f, 0xFFFF5A6A, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFB0B0, 0xFFFFB0B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 10, 40.0f, 290.0f, 120.0f, 330.0f, 0xFFFF6A6A, 0xFFFFB0B0, 1.0f, 4.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.FUNDO, 224.0f, 190.0f, 20.0f, 28.0f, 0xFFFF8A5A, 0xFFFFE090, 1, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.FUNDO, 514.0f, 190.0f, 20.0f, 28.0f, 0xFFFF8A5A, 0xFFFFE090, 1, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF10041A, 0xFF10041A, 3, 1.0f, 5, 6.0f, false, false),
            ),
)

private fun slime_vampiro_lazer(): CenarioDef = def(
    "slime_vampiro", Ambiente.LAZER, "lazer", 0xFF10041AL, 0xFF7A2A3AL, 0xFFFF7A7AL, 0xFF14040EL,
    listOf(0xFF4A2A44L, 0xFF7A4A6AL, 0xFF3A1E38L, 0xFF3A1A1AL, 0xFF9A8AA0L, 0xFFC8A050L, 0xFFFF8A8AL, 0xFFFFA0A0L),
    listOf(
                lz(170.0f, 105.2f, 34.0f, 0xFFFF6A6A, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(470.0f, 111.5f, 34.0f, 0xFFFFB0B0, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 140.0f, 220.0f, 0xFFFF5A4A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 324.4f, 30.0f, 0xFFFF7A5A, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(215.0f, 336.0f, 40.0f, 0xFFFF7A5A, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(384.0f, 140.0f, 0xFFFF5A4A, 0.4f, 990.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(640.0f, 324.4f, 0xFFFF7A5A, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(215.0f, 336.0f, 0xFFFF7A5A, 0.3f, 220.0f, 30.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.VAPOR, 12, 0.0f, 320.0f, 1024.0f, 392.0f, 0xFFC8A0B8, 0xFFFFFFFF, 1.6f, 9.0f, false, 0.3f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 200.0f, 1000.0f, 390.0f, 0xFFFF6A6A, 0xFFFFB0B0, 1.3f, 12.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 4.0f, 150.0f, 0xFF10041A, 0xFF10041A, 6, 1.0f, 6, 6.0f, false, false),
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 60.0f, 512.0f, 120.0f, 0xFF3A1030, 0xFF3A1030, 3, 0.7f, 7, 40.0f, false, false),
                vv(TipoVivo.COLUNA, P.FUNDO, 250.0f, 300.0f, 100.0f, 40.0f, 0xFFB898B0, 0xFFB898B0, 6, 0.2f, 8, 8.0f, false, false),
            ),
)

private fun slime_vampiro_casa(): CenarioDef = def(
    "slime_vampiro", Ambiente.CASA, "casa", 0xFF10041AL, 0xFF7A2A3AL, 0xFFFF8A5AL, 0xFF14040EL,
    listOf(0xFF4A2A44L, 0xFF7A4A6AL, 0xFF3A1E38L, 0xFF3A1A1AL, 0xFF9A8AA0L, 0xFFC8A050L, 0xFFFF8A8AL, 0xFFFFA0A0L),
    listOf(
                lz(160.0f, 190.0f, 32.4f, 0xFFFF8A5A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(610.0f, 190.0f, 32.4f, 0xFFFF8A5A, 0.5f, TipoLuz.CHAMA, P.FUNDO),
                lz(384.0f, 150.0f, 160.0f, 0xFFFF5A6A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(71.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(80.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(89.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(281.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(290.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(299.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(941.0f, 308.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(950.0f, 304.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(959.0f, 308.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(160.0f, 190.0f, 0xFFFF8A5A, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(610.0f, 190.0f, 0xFFFF8A5A, 0.4f, 234.0f, 70.0f, 0.8f, false, P.FUNDO),
                fl(384.0f, 150.0f, 0xFFFF5A6A, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(80.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(290.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(950.0f, 312.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFB0B0, 0xFFFFB0B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FAISCA, 8, 60.0f, 280.0f, 110.0f, 330.0f, 0xFFFF8A5A, 0xFFFFE090, 1.0f, 3.4f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.FUNDO, 148.0f, 150.0f, 22.0f, 30.0f, 0xFFFF8A5A, 0xFFFFE090, 1, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.FUNDO, 598.0f, 150.0f, 22.0f, 30.0f, 0xFFFF8A5A, 0xFFFFE090, 1, 0.9f, 4, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 340.0f, 50.0f, 80.0f, 290.0f, 0xFFFF5A6A, 0xFFFF5A6A, 1, 0.2f, 2, 6.0f, false, false),
            ),
)

private fun slime_vampiro_comer(): CenarioDef = def(
    "slime_vampiro", Ambiente.COMER, "comer", 0xFF10041AL, 0xFF7A2A3AL, 0xFFFF8A5AL, 0xFF14040EL,
    listOf(0xFF4A2A44L, 0xFF7A4A6AL, 0xFF3A1E38L, 0xFF3A1A1AL, 0xFF9A8AA0L, 0xFFC8A050L, 0xFFFF8A8AL, 0xFFFFA0A0L),
    listOf(
                lz(640.0f, 294.0f, 161.5f, 0xFFFF7A3A, 0.5f, TipoLuz.BRASA, P.FUNDO),
                lz(277.6f, 27.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(288.8f, 27.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(300.0f, 27.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(311.2f, 27.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(322.4f, 27.0f, 20.0f, 0xFFFF9A6A, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(120.0f, 52.7f, 34.0f, 0xFFFF8A5A, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(320.0f, 57.8f, 34.0f, 0xFFFFB090, 0.1f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 120.0f, 160.0f, 0xFFFF6A5A, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(152.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(161.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(170.0f, 294.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(179.0f, 298.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(188.0f, 302.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(886.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(895.0f, 296.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(904.0f, 296.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(913.0f, 300.0f, 26.0f, 0xFFFFA850, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(640.0f, 294.0f, 0xFFFF7A3A, 0.9f, 544.0f, 85.0f, 1.0f, false, P.FUNDO),
                fl(384.0f, 120.0f, 0xFFFF6A5A, 0.3f, 720.0f, 90.0f, 0.1f, true, P.FUNDO),
                fl(170.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(900.0f, 302.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.FAISCA, 14, 590.0f, 270.0f, 690.0f, 340.0f, 0xFFFFC060, 0xFFFF7030, 1.1f, 3.4f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRILHO, 18, 0.0f, 60.0f, 1024.0f, 370.0f, 0xFFFFB0B0, 0xFFFFB0B0, 1.3f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.FUNDO, 640.0f, 250.0f, 70.0f, 60.0f, 0xFFFF8A3A, 0xFFFFE090, 2, 0.9f, 3, 6.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 170.0f, 330.0f, 40.0f, 10.0f, 0xFFFFE0C0, 0xFFFFE0C0, 4, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun unicornio_classico_trabalho(): CenarioDef = def(
    "unicornio_classico", Ambiente.TRABALHO, "trabalho", 0xFF78B8F0L, 0xFFF8E8D0L, 0xFFFFF8E0L, 0xFF6A3A8AL,
    listOf(0xFFD8C8F0L, 0xFFF4E8FFL, 0xFF7AC870L, 0xFFC8A0D8L, 0xFFC8C8E8L, 0xFFFFD870L, 0xFFFFF8E0L, 0xFFFFD8F0L),
    listOf(
                lz(440.0f, 40.0f, 150.0f, 0xFFFFF4D0, 0.7f, TipoLuz.PULSO, P.LONGE),
                lz(300.0f, 40.0f, 160.0f, 0xFFFFF0D0, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(790.0f, 328.0f, 40.0f, 0xFFFFF8E0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(70.0f, 312.0f, 41.6f, 0xFFFF9AD8, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(440.0f, 40.0f, 0xFFFFF4D0, 0.7f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(300.0f, 40.0f, 0xFFFFF0D0, 0.5f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(790.0f, 328.0f, 0xFFFFF8E0, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(70.0f, 312.0f, 0xFFFF9AD8, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFFFFF, 0xFFFFD8F0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 160.0f, 1000.0f, 390.0f, 0xFFFF9AD8, 0xFF7AC8FF, 1.6f, 11.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 50.0f, 512.0f, 120.0f, 0xFFE4E0F4, 0xFFE4E0F4, 4, 0.8f, 3, 40.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 0.0f, 90.0f, 340.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFD8F0, 0xFFFFD8F0, 10, 0.7f, 3, 9.0f, false, true),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 100.0f, 0xFF6A5A8A, 0xFF6A5A8A, 3, 1.0f, 2, 6.0f, false, false),
            ),
)

private fun unicornio_classico_lazer(): CenarioDef = def(
    "unicornio_classico", Ambiente.LAZER, "lazer", 0xFF78B8F0L, 0xFFF8E8D0L, 0xFFFFF8E0L, 0xFF6A3A8AL,
    listOf(0xFFD8C8F0L, 0xFFF4E8FFL, 0xFF7AC870L, 0xFFC8A0D8L, 0xFFC8C8E8L, 0xFFFFD870L, 0xFFFFF8E0L, 0xFFFFD8F0L),
    listOf(
                lz(440.0f, 40.0f, 150.0f, 0xFFFFF4D0, 0.7f, TipoLuz.PULSO, P.LONGE),
                lz(300.0f, 40.0f, 160.0f, 0xFFFFF0D0, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 252.0f, 48.0f, 0xFFFF9AD8, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 212.0f, 41.6f, 0xFF7AC8FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(440.0f, 40.0f, 0xFFFFF4D0, 0.7f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(300.0f, 40.0f, 0xFFFFF0D0, 0.5f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(600.0f, 252.0f, 0xFFFF9AD8, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(800.0f, 212.0f, 0xFF7AC8FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFFFFF, 0xFFFFD8F0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 160.0f, 1000.0f, 390.0f, 0xFFFF9AD8, 0xFF7AC8FF, 1.6f, 11.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 50.0f, 512.0f, 120.0f, 0xFFE4E0F4, 0xFFE4E0F4, 4, 0.8f, 3, 40.0f, false, false),
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 80.0f, 768.0f, 200.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.6f, 4, 30.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 120.0f, 220.0f, 70.0f, 170.0f, 0xFFFFFFFF, 0xFFFFFFFF, 8, 0.5f, 6, 6.0f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFFFFF, 0xFFFFFFFF, 10, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun unicornio_classico_casa(): CenarioDef = def(
    "unicornio_classico", Ambiente.CASA, "casa", 0xFF78B8F0L, 0xFFF8E8D0L, 0xFFFFF8E0L, 0xFF6A3A8AL,
    listOf(0xFFD8C8F0L, 0xFFF4E8FFL, 0xFF7AC870L, 0xFFC8A0D8L, 0xFFC8C8E8L, 0xFFFFD870L, 0xFFFFF8E0L, 0xFFFFD8F0L),
    listOf(
                lz(170.0f, 160.0f, 100.0f, 0xFFFFF8E0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 160.0f, 100.0f, 0xFFFFF8E0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(960.0f, 322.0f, 44.0f, 0xFFFF9AD8, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(170.0f, 160.0f, 0xFFFFF8E0, 0.5f, 550.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(600.0f, 160.0f, 0xFFFFF8E0, 0.5f, 550.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(960.0f, 322.0f, 0xFFFF9AD8, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFFFFF, 0xFFFFD8F0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 110.0f, 60.0f, 120.0f, 290.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 540.0f, 60.0f, 120.0f, 290.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 5, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFFF8C0, 0xFFFFF8C0, 8, 0.6f, 5, 9.0f, false, true),
            ),
)

private fun unicornio_classico_comer(): CenarioDef = def(
    "unicornio_classico", Ambiente.COMER, "comer", 0xFF78B8F0L, 0xFFF8E8D0L, 0xFFFFF8E0L, 0xFF6A3A8AL,
    listOf(0xFFD8C8F0L, 0xFFF4E8FFL, 0xFF7AC870L, 0xFFC8A0D8L, 0xFFC8C8E8L, 0xFFFFD870L, 0xFFFFF8E0L, 0xFFFFD8F0L),
    listOf(
                lz(440.0f, 40.0f, 150.0f, 0xFFFFF4D0, 0.7f, TipoLuz.PULSO, P.LONGE),
                lz(300.0f, 40.0f, 160.0f, 0xFFFFF0D0, 0.1f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(440.0f, 40.0f, 0xFFFFF4D0, 0.7f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(300.0f, 40.0f, 0xFFFFF0D0, 0.5f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFFFFF, 0xFFFFD8F0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 160.0f, 1000.0f, 390.0f, 0xFFFF9AD8, 0xFF7AC8FF, 1.6f, 11.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 10, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFFF9AC8, 0xFFFFC8E0, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 50.0f, 512.0f, 120.0f, 0xFFE4E0F4, 0xFFE4E0F4, 4, 0.8f, 3, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 80.0f, 3.0f, 110.0f, 0xFF6A4A8A, 0xFF6A4A8A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFD8F0, 0xFFFFD8F0, 8, 0.7f, 6, 9.0f, false, true),
            ),
)

private fun unicornio_cosmico_trabalho(): CenarioDef = def(
    "unicornio_cosmico", Ambiente.TRABALHO, "trabalho", 0xFF04021AL, 0xFF3A2A90L, 0xFFCFC0FFL, 0xFF0E0A34L,
    listOf(0xFF2A2A6AL, 0xFF5A5AA0L, 0xFF2A3A7AL, 0xFF4A3A8AL, 0xFFA0B0E8L, 0xFFFFE08AL, 0xFFCFC0FFL, 0xFF7FF0FFL),
    listOf(
                lz(400.0f, 90.0f, 110.0f, 0xFFCFE8FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(90.0f, 213.0f, 76.0f, 0xFF7FF0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(260.0f, 210.0f, 44.8f, 0xFF7FF0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 200.0f, 44.8f, 0xFF7FF0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(40.0f, 240.0f, 35.2f, 0xFFFF9AD8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 240.0f, 35.2f, 0xFFFF9AD8, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 200.0f, 120.0f, 0xFF7FF0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(1000.0f, 312.0f, 56.0f, 0xFFCFC0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(60.0f, 364.0f, 28.0f, 0xFF7FF0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 332.0f, 39.6f, 0xFF7FF0FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(850.0f, 330.0f, 34.0f, 0xFFCFC0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(940.0f, 326.0f, 48.0f, 0xFF7FF0FF, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(290.0f, 316.0f, 41.6f, 0xFFFF9AD8, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 90.0f, 0xFFCFE8FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(260.0f, 210.0f, 0xFF7FF0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(400.0f, 200.0f, 0xFF7FF0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(40.0f, 240.0f, 0xFFFF9AD8, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(700.0f, 240.0f, 0xFFFF9AD8, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(560.0f, 200.0f, 0xFF7FF0FF, 0.3f, 660.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(800.0f, 332.0f, 0xFF7FF0FF, 0.8f, 217.8f, 30.0f, 0.3f, false, P.MEIO),
                fl(850.0f, 330.0f, 0xFFCFC0FF, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(940.0f, 326.0f, 0xFF7FF0FF, 0.6f, 264.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(290.0f, 316.0f, 0xFFFF9AD8, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 34, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFCFC0FF, 0xFF7FF0FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 12, 24.0f, 120.0f, 1000.0f, 390.0f, 0xFF7FF0FF, 0xFFFF9AD8, 1.5f, 11.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 60.0f, 30.0f, 240.0f, 100.0f, 0xFF7FF0FF, 0xFF7FF0FF, 1, 0.9f, 2, 9.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 240.0f, 180.0f, 200.0f, 100.0f, 0xFFFFFFFF, 0xFFFFFFFF, 10, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFF7FF0FF, 0xFF7FF0FF, 10, 0.7f, 3, 9.0f, false, true),
            ),
)

private fun unicornio_cosmico_lazer(): CenarioDef = def(
    "unicornio_cosmico", Ambiente.LAZER, "lazer", 0xFF04021AL, 0xFF3A2A90L, 0xFF7FF0FFL, 0xFF0E0A34L,
    listOf(0xFF2A2A6AL, 0xFF5A5AA0L, 0xFF2A3A7AL, 0xFF4A3A8AL, 0xFFA0B0E8L, 0xFFFFE08AL, 0xFFCFC0FFL, 0xFF7FF0FFL),
    listOf(
                lz(400.0f, 90.0f, 110.0f, 0xFFCFE8FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(700.0f, 365.0f, 28.0f, 0xFFFFE08A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(740.0f, 367.0f, 28.0f, 0xFF7FF0FF, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(600.0f, 262.0f, 51.2f, 0xFF7FF0FF, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(800.0f, 222.0f, 41.6f, 0xFFFF9AD8, 0.4f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 259.0f, 68.0f, 0xFF7FF0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 90.0f, 0xFFCFE8FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(600.0f, 262.0f, 0xFF7FF0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
                fl(800.0f, 222.0f, 0xFFFF9AD8, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 40, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFCFC0FF, 0xFF7FF0FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 18, 24.0f, 120.0f, 1000.0f, 390.0f, 0xFF7FF0FF, 0xFFFF9AD8, 1.5f, 11.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.COMETA, P.LONGE, 160.0f, 30.0f, 240.0f, 110.0f, 0xFFFFD8FF, 0xFFFFD8FF, 1, 0.9f, 4, 7.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 330.0f, 1024.0f, 80.0f, 0xFF7FF0FF, 0xFF7FF0FF, 14, 0.6f, 5, 6.0f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFCFC0FF, 0xFFCFC0FF, 10, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun unicornio_cosmico_casa(): CenarioDef = def(
    "unicornio_cosmico", Ambiente.CASA, "casa", 0xFF04021AL, 0xFF3A2A90L, 0xFFCFC0FFL, 0xFF0E0A34L,
    listOf(0xFF2A2A6AL, 0xFF5A5AA0L, 0xFF2A3A7AL, 0xFF4A3A8AL, 0xFFA0B0E8L, 0xFFFFE08AL, 0xFFCFC0FFL, 0xFF7FF0FFL),
    listOf(
                lz(90.0f, 90.0f, 35.2f, 0xFFCFC0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(680.0f, 90.0f, 35.2f, 0xFFCFC0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 200.0f, 140.0f, 0xFFCFC0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 365.0f, 28.0f, 0xFFFFE08A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(40.0f, 309.6f, 58.8f, 0xFFCFC0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 322.0f, 44.0f, 0xFF7FF0FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(920.0f, 262.0f, 44.8f, 0xFFFF9AD8, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(90.0f, 90.0f, 0xFFCFC0FF, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(680.0f, 90.0f, 0xFFCFC0FF, 0.3f, 198.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(384.0f, 200.0f, 0xFFCFC0FF, 0.4f, 770.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(330.0f, 322.0f, 0xFF7FF0FF, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(920.0f, 262.0f, 0xFFFF9AD8, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFCFC0FF, 0xFF7FF0FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.FUNDO, 0.0f, 0.0f, 768.0f, 330.0f, 0xFFFFE8A0, 0xFFFFE8A0, 26, 0.8f, 3, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFCFC0FF, 0xFFCFC0FF, 8, 0.7f, 5, 9.0f, false, true),
            ),
)

private fun unicornio_cosmico_comer(): CenarioDef = def(
    "unicornio_cosmico", Ambiente.COMER, "comer", 0xFF04021AL, 0xFF3A2A90L, 0xFFCFC0FFL, 0xFF0E0A34L,
    listOf(0xFF2A2A6AL, 0xFF5A5AA0L, 0xFF2A3A7AL, 0xFF4A3A8AL, 0xFFA0B0E8L, 0xFFFFE08AL, 0xFFCFC0FFL, 0xFF7FF0FFL),
    listOf(
                lz(400.0f, 90.0f, 110.0f, 0xFFCFE8FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(70.0f, 199.0f, 84.0f, 0xFF7FF0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 213.0f, 76.0f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(260.0f, 150.0f, 38.4f, 0xFFCFC0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 90.0f, 38.4f, 0xFFCFC0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(530.0f, 200.0f, 38.4f, 0xFFCFC0FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(60.0f, 60.0f, 32.0f, 0xFF7FF0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 60.0f, 32.0f, 0xFF7FF0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 60.0f, 32.0f, 0xFF7FF0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 60.0f, 32.0f, 0xFF7FF0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(410.0f, 365.0f, 28.0f, 0xFFFFE08A, 0.2f, TipoLuz.PULSO, P.MEIO),
                lz(1000.0f, 314.4f, 53.2f, 0xFFFF9AD8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(300.0f, 292.0f, 44.8f, 0xFF7FF0FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 90.0f, 0xFFCFE8FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(260.0f, 150.0f, 0xFFCFC0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(420.0f, 90.0f, 0xFFCFC0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(530.0f, 200.0f, 0xFFCFC0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.FUNDO),
                fl(60.0f, 60.0f, 0xFF7FF0FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(330.0f, 60.0f, 0xFF7FF0FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(460.0f, 60.0f, 0xFF7FF0FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(700.0f, 60.0f, 0xFF7FF0FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(300.0f, 292.0f, 0xFF7FF0FF, 0.5f, 240.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 34, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFCFC0FF, 0xFF7FF0FF, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 12, 24.0f, 120.0f, 1000.0f, 390.0f, 0xFF7FF0FF, 0xFFFF9AD8, 1.5f, 11.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.ESTRELAS, P.LONGE, 0.0f, 0.0f, 512.0f, 300.0f, 0xFFFFFFFF, 0xFFFFFFFF, 40, 0.9f, 3, 4.0f, false, false),
                vv(TipoVivo.CRISTAL, P.FUNDO, 100.0f, 100.0f, 560.0f, 200.0f, 0xFFFFFFFF, 0xFFFFFFFF, 12, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFE08A, 0xFFFFE08A, 8, 0.7f, 6, 9.0f, false, true),
            ),
)

private fun unicornio_dourado_trabalho(): CenarioDef = def(
    "unicornio_dourado", Ambiente.TRABALHO, "trabalho", 0xFFF0C870L, 0xFFF4D8A0L, 0xFFFFF0B0L, 0xFF5A3A10L,
    listOf(0xFFD8B868L, 0xFFD8B068L, 0xFFC8A050L, 0xFF8A5A28L, 0xFFD8B050L, 0xFFFFD860L, 0xFFFFF0B0L, 0xFFFFC860L),
    listOf(
                lz(367.5f, 27.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(378.5f, 27.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(389.5f, 27.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(400.5f, 27.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(600.0f, 352.0f, 16.0f, 0xFFFF9A5A, 0.2f, TipoLuz.BRASA, P.MEIO),
                lz(93.6f, 316.6f, 30.0f, 0xFFFFC860, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(166.4f, 316.6f, 30.0f, 0xFFFFC860, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(470.0f, 333.0f, 30.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(470.0f, 333.0f, 0xFFFFD890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 300.0f, 20.0f, 170.0f, 320.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.CHAMA, P.MEIO, 100.0f, 305.0f, 14.0f, 22.0f, 0xFFFFB040, 0xFFFFF0B0, 1, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFF0B0, 0xFFFFF0B0, 9, 0.7f, 3, 9.0f, false, true),
                vv(TipoVivo.COLUNA, P.MEIO, 600.0f, 300.0f, 30.0f, 14.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.1f, 5, 5.0f, false, false),
            ),
)

private fun unicornio_dourado_lazer(): CenarioDef = def(
    "unicornio_dourado", Ambiente.LAZER, "lazer", 0xFFF0C870L, 0xFFF4D8A0L, 0xFFFFF0B0L, 0xFF5A3A10L,
    listOf(0xFFD8B868L, 0xFFD8B068L, 0xFFC8A050L, 0xFF8A5A28L, 0xFFD8B050L, 0xFFFFD860L, 0xFFFFF0B0L, 0xFFFFC860L),
    listOf(
                lz(256.0f, 120.0f, 150.0f, 0xFFFFF0B0, 0.6f, TipoLuz.PULSO, P.LONGE),
                lz(256.0f, 80.0f, 160.0f, 0xFFFFF0C0, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 328.1f, 30.0f, 0xFFFFD890, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(256.0f, 120.0f, 0xFFFFF0B0, 0.6f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(256.0f, 80.0f, 0xFFFFF0C0, 0.5f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(330.0f, 328.1f, 0xFFFFD890, 0.4f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFD8A830, 0xFFFFD860, 2.0f, 10.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 50.0f, 512.0f, 100.0f, 0xFFFFF4D0, 0xFFFFF4D0, 3, 0.7f, 3, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 100.0f, 0xFF8A5A18, 0xFF8A5A18, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 150.0f, 0.0f, 80.0f, 340.0f, 0xFFFFF8C0, 0xFFFFF8C0, 1, 0.2f, 5, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFD860, 0xFFFFD860, 9, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun unicornio_dourado_casa(): CenarioDef = def(
    "unicornio_dourado", Ambiente.CASA, "casa", 0xFFF0C870L, 0xFFF4D8A0L, 0xFFFFC860L, 0xFF5A3A10L,
    listOf(0xFFD8B868L, 0xFFD8B068L, 0xFFC8A050L, 0xFF8A5A28L, 0xFFD8B050L, 0xFFFFD860L, 0xFFFFF0B0L, 0xFFFFC860L),
    listOf(
                lz(360.0f, 54.0f, 32.0f, 0xFFFFD890, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 160.0f, 140.0f, 0xFFFFE9A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 352.0f, 16.0f, 0xFFFF9A5A, 0.2f, TipoLuz.BRASA, P.MEIO),
                lz(760.0f, 334.0f, 40.0f, 0xFFFFB040, 0.6f, TipoLuz.CHAMA, P.MEIO),
                lz(872.0f, 322.8f, 30.0f, 0xFFFFC860, 0.3f, TipoLuz.CHAMA, P.MEIO),
                lz(928.0f, 322.8f, 30.0f, 0xFFFFC860, 0.3f, TipoLuz.CHAMA, P.MEIO),
            ),
    listOf(
                fl(360.0f, 54.0f, 0xFFFFD890, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 160.0f, 0xFFFFE9A0, 0.5f, 770.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(760.0f, 334.0f, 0xFFFFB040, 0.5f, 260.0f, 20.0f, 0.8f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.BRASA, 8, 730.0f, 280.0f, 790.0f, 340.0f, 0xFFFFB040, 0xFFFFB040, 1.2f, 3.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.CHAMA, P.MEIO, 748.0f, 322.0f, 26.0f, 34.0f, 0xFFFF9A30, 0xFFFFE070, 1, 1.0f, 2, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFE9A0, 0xFFFFE9A0, 9, 0.7f, 5, 9.0f, false, true),
                vv(TipoVivo.COLUNA, P.MEIO, 400.0f, 300.0f, 30.0f, 14.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.1f, 6, 5.0f, false, false),
            ),
)

private fun unicornio_dourado_comer(): CenarioDef = def(
    "unicornio_dourado", Ambiente.COMER, "comer", 0xFFF0C870L, 0xFFF4D8A0L, 0xFFFFF0B0L, 0xFF5A3A10L,
    listOf(0xFFD8B868L, 0xFFD8B068L, 0xFFC8A050L, 0xFF8A5A28L, 0xFFD8B050L, 0xFFFFD860L, 0xFFFFF0B0L, 0xFFFFC860L),
    listOf(
                lz(109.2f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(119.6f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(130.0f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(140.4f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(150.8f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(379.2f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(389.6f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(400.0f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(410.4f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(420.8f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(639.2f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(649.6f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(660.0f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(670.4f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(680.8f, 43.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(130.0f, 70.0f, 120.0f, 0xFFFFE9A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 70.0f, 120.0f, 0xFFFFE9A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(660.0f, 70.0f, 120.0f, 0xFFFFE9A0, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 160.0f, 140.0f, 0xFFFFD860, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(400.0f, 90.0f, 140.0f, 0xFFFFD860, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 160.0f, 140.0f, 0xFFFFD860, 0.3f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(150.0f, 160.0f, 0xFFFFD860, 0.3f, 770.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(400.0f, 90.0f, 0xFFFFD860, 0.3f, 770.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(650.0f, 160.0f, 0xFFFFD860, 0.3f, 770.0f, 60.0f, 0.2f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0B0, 0xFFFFF0B0, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 780.0f, 330.0f, 60.0f, 14.0f, 0xFFFFFFFF, 0xFFFFFFFF, 4, 0.1f, 3, 5.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFF0B0, 0xFFFFF0B0, 9, 0.7f, 6, 9.0f, false, true),
            ),
)

private fun unicornio_princesa_trabalho(): CenarioDef = def(
    "unicornio_princesa", Ambiente.TRABALHO, "trabalho", 0xFFA8A0F0L, 0xFFF8E0E8L, 0xFFFFF0D0L, 0xFF8A2A5AL,
    listOf(0xFFE8A8C8L, 0xFFE8A0C0L, 0xFFF0C0D8L, 0xFFC8788AL, 0xFFE8D0A0L, 0xFFF0C860L, 0xFFFFF0D0L, 0xFFE8A8D0L),
    listOf(
                lz(172.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(184.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(196.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(208.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(562.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(574.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(586.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(598.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(160.0f, 170.0f, 110.0f, 0xFFFFD0A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 170.0f, 110.0f, 0xFFFFD0A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(800.0f, 326.0f, 40.0f, 0xFFFFF0D0, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(260.0f, 326.0f, 48.0f, 0xFFFF90C0, 0.6f, TipoLuz.PULSO, P.MEIO),
                lz(970.0f, 320.0f, 44.0f, 0xFFFF90C0, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(160.0f, 170.0f, 0xFFFFD0A0, 0.5f, 605.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(610.0f, 170.0f, 0xFFFFD0A0, 0.5f, 605.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(800.0f, 326.0f, 0xFFFFF0D0, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(260.0f, 326.0f, 0xFFFF90C0, 0.6f, 264.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(970.0f, 320.0f, 0xFFFF90C0, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0D0, 0xFFFFD0E8, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 60.0f, 60.0f, 100.0f, 280.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 2, 6.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 560.0f, 60.0f, 100.0f, 280.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFFF0D0, 0xFFFFF0D0, 10, 0.7f, 3, 9.0f, false, true),
            ),
)

private fun unicornio_princesa_lazer(): CenarioDef = def(
    "unicornio_princesa", Ambiente.LAZER, "lazer", 0xFFA8A0F0L, 0xFFF8E0E8L, 0xFFFFF0D0L, 0xFF8A2A5AL,
    listOf(0xFFE8A8C8L, 0xFFE8A0C0L, 0xFFF0C0D8L, 0xFFC8788AL, 0xFFE8D0A0L, 0xFFF0C860L, 0xFFFFF0D0L, 0xFFE8A8D0L),
    listOf(
                lz(400.0f, 300.0f, 140.0f, 0xFFFFD8A0, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(380.0f, 40.0f, 160.0f, 0xFFFFF0D0, 0.1f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 246.0f, 60.0f, 0xFFFFF0B0, 0.5f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(400.0f, 300.0f, 0xFFFFD8A0, 0.5f, 1400.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(380.0f, 40.0f, 0xFFFFF0D0, 0.5f, 900.0f, 80.0f, 0.0f, true, P.MEIO),
                fl(560.0f, 246.0f, 0xFFFFF0B0, 0.4f, 330.0f, 40.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 36, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0D0, 0xFFFFD0E8, 1.5f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.FOLHA, 12, 0.0f, 0.0f, 1024.0f, 220.0f, 0xFFFF8AB8, 0xFFFFB8D4, 2.0f, 10.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 10, 24.0f, 160.0f, 1000.0f, 390.0f, 0xFFFFF0A0, 0xFFFF9AC8, 1.5f, 11.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.LONGE, 0.0f, 50.0f, 512.0f, 100.0f, 0xFFFFF0F8, 0xFFFFF0F8, 4, 0.8f, 3, 40.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 70.0f, 3.0f, 100.0f, 0xFF8A4A8A, 0xFF8A4A8A, 4, 1.0f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 760.0f, 290.0f, 80.0f, 70.0f, 0xFFBFE4FF, 0xFFBFE4FF, 8, 0.6f, 5, 6.0f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFFFF0D0, 0xFFFFF0D0, 10, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun unicornio_princesa_casa(): CenarioDef = def(
    "unicornio_princesa", Ambiente.CASA, "casa", 0xFFA8A0F0L, 0xFFF8E0E8L, 0xFFFFF0D0L, 0xFF8A2A5AL,
    listOf(0xFFE8A8C8L, 0xFFE8A0C0L, 0xFFF0C0D8L, 0xFFC8788AL, 0xFFE8D0A0L, 0xFFF0C860L, 0xFFFFF0D0L, 0xFFE8A8D0L),
    listOf(
                lz(363.5f, 37.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(374.5f, 37.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(385.5f, 37.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(396.5f, 37.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(410.0f, 160.0f, 120.0f, 0xFFFFD0A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
            ),
    listOf(
                fl(410.0f, 160.0f, 0xFFFFD0A0, 0.5f, 660.0f, 40.0f, 0.1f, true, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0D0, 0xFFFFD0E8, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 290.0f, 60.0f, 110.0f, 280.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 4, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFFF0D0, 0xFFFFF0D0, 8, 0.7f, 5, 9.0f, false, true),
            ),
)

private fun unicornio_princesa_comer(): CenarioDef = def(
    "unicornio_princesa", Ambiente.COMER, "comer", 0xFFA8A0F0L, 0xFFF8E0E8L, 0xFFFFF0D0L, 0xFF8A2A5AL,
    listOf(0xFFE8A8C8L, 0xFFE8A0C0L, 0xFFF0C0D8L, 0xFFC8788AL, 0xFFE8D0A0L, 0xFFF0C860L, 0xFFFFF0D0L, 0xFFE8A8D0L),
    listOf(
                lz(167.6f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(178.8f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(190.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(201.2f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(212.4f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(547.6f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(558.8f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(570.0f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(581.2f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(592.4f, 47.0f, 20.0f, 0xFFFFF0B0, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(130.0f, 170.0f, 100.0f, 0xFFFFD0A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(370.0f, 170.0f, 100.0f, 0xFFFFD0A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 170.0f, 100.0f, 0xFFFFD0A0, 0.5f, TipoLuz.PULSO, P.FUNDO),
                lz(340.0f, 320.0f, 44.0f, 0xFFFF90C0, 0.7f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(130.0f, 170.0f, 0xFFFFD0A0, 0.5f, 550.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(370.0f, 170.0f, 0xFFFFD0A0, 0.5f, 550.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(610.0f, 170.0f, 0xFFFFD0A0, 0.5f, 550.0f, 40.0f, 0.1f, true, P.FUNDO),
                fl(340.0f, 320.0f, 0xFFFF90C0, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 24, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFFFF0D0, 0xFFFFD0E8, 1.5f, 6.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.COLUNA, P.MEIO, 760.0f, 330.0f, 50.0f, 12.0f, 0xFFFFFFFF, 0xFFFFFFFF, 3, 0.1f, 3, 5.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 320.0f, 60.0f, 110.0f, 280.0f, 0xFFFFF0C0, 0xFFFFF0C0, 1, 0.2f, 5, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFFFF0D0, 0xFFFFF0D0, 8, 0.7f, 6, 9.0f, false, true),
            ),
)

private fun unicornio_sombrio_trabalho(): CenarioDef = def(
    "unicornio_sombrio", Ambiente.TRABALHO, "trabalho", 0xFF06040EL, 0xFF2A1A46L, 0xFFC080FFL, 0xFF0A0614L,
    listOf(0xFF2A2038L, 0xFF4A3A5AL, 0xFF2A2A3AL, 0xFF3A2A30L, 0xFF8A8AA0L, 0xFFB898D8L, 0xFFC080FFL, 0xFF80FFC8L),
    listOf(
                lz(170.0f, 326.0f, 44.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(440.0f, 319.0f, 59.4f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(610.0f, 328.0f, 39.6f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 200.0f, 140.0f, 0xFFA070FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(720.0f, 330.0f, 30.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(230.0f, 351.0f, 55.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(260.0f, 363.0f, 33.0f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(960.0f, 344.0f, 70.4f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(560.0f, 324.0f, 44.0f, 0xFFC080FF, 0.7f, TipoLuz.PULSO, P.MEIO),
                lz(930.0f, 374.0f, 28.0f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(930.0f, 354.0f, 38.0f, 0xFF80FFC8, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(384.0f, 200.0f, 0xFFA070FF, 0.4f, 770.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(720.0f, 330.0f, 0xFFC080FF, 0.2f, 220.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(560.0f, 324.0f, 0xFFC080FF, 0.8f, 242.0f, 30.0f, 0.3f, false, P.MEIO),
                fl(930.0f, 354.0f, 0xFF80FFC8, 0.3f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFC080FF, 0xFFC080FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 14, 24.0f, 120.0f, 1000.0f, 390.0f, 0xFF80FFC8, 0xFFC080FF, 1.5f, 11.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 10, 400.0f, 330.0f, 640.0f, 392.0f, 0xFF80FFC8, 0xFF80FFC8, 1.3f, 7.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 200.0f, 768.0f, 140.0f, 0xFF5A3A8A, 0xFF5A3A8A, 3, 0.2f, 3, 50.0f, false, false),
                vv(TipoVivo.FEIXE, P.FUNDO, 330.0f, 0.0f, 80.0f, 340.0f, 0xFFA070FF, 0xFFA070FF, 1, 0.1f, 2, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFC080FF, 0xFFC080FF, 10, 0.7f, 3, 9.0f, false, true),
            ),
)

private fun unicornio_sombrio_lazer(): CenarioDef = def(
    "unicornio_sombrio", Ambiente.LAZER, "lazer", 0xFF06040EL, 0xFF2A1A46L, 0xFFC080FFL, 0xFF0A0614L,
    listOf(0xFF2A2038L, 0xFF4A3A5AL, 0xFF2A2A3AL, 0xFF3A2A30L, 0xFF8A8AA0L, 0xFFB898D8L, 0xFFC080FFL, 0xFF80FFC8L),
    listOf(
                lz(380.0f, 130.0f, 120.0f, 0xFFA070FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(200.0f, 270.0f, 66.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(520.0f, 260.0f, 88.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(640.0f, 275.0f, 55.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(384.0f, 300.0f, 160.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(460.0f, 365.0f, 33.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(520.0f, 365.0f, 33.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(330.0f, 333.0f, 99.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(400.0f, 358.0f, 48.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(1000.0f, 333.0f, 30.0f, 0xFFC080FF, 0.4f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 130.0f, 0xFFA070FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(384.0f, 300.0f, 0xFFC080FF, 0.4f, 880.0f, 40.0f, 0.1f, false, P.FUNDO),
                fl(1000.0f, 333.0f, 0xFFC080FF, 0.3f, 200.0f, 30.0f, 0.2f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 30, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFC080FF, 0xFFC080FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 18, 24.0f, 120.0f, 1000.0f, 390.0f, 0xFF80FFC8, 0xFFC080FF, 1.5f, 11.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 200.0f, 768.0f, 140.0f, 0xFF5A3A8A, 0xFF5A3A8A, 3, 0.2f, 3, 50.0f, false, false),
                vv(TipoVivo.COLUNA, P.MEIO, 540.0f, 400.0f, 90.0f, 60.0f, 0xFF8A7AC0, 0xFF8A7AC0, 5, 0.2f, 4, 6.0f, false, false),
                vv(TipoVivo.PASSAROS, P.LONGE, 0.0f, 60.0f, 3.0f, 100.0f, 0xFF0A0614, 0xFF0A0614, 3, 1.0f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFF80FFC8, 0xFF80FFC8, 10, 0.7f, 4, 9.0f, false, true),
            ),
)

private fun unicornio_sombrio_casa(): CenarioDef = def(
    "unicornio_sombrio", Ambiente.CASA, "casa", 0xFF06040EL, 0xFF2A1A46L, 0xFFC080FFL, 0xFF0A0614L,
    listOf(0xFF2A2038L, 0xFF4A3A5AL, 0xFF2A2A3AL, 0xFF3A2A30L, 0xFF8A8AA0L, 0xFFB898D8L, 0xFFC080FFL, 0xFF80FFC8L),
    listOf(
                lz(390.0f, 56.0f, 40.0f, 0xFFC080FF, 0.3f, TipoLuz.CHAMA, P.FUNDO),
                lz(480.0f, 160.0f, 110.0f, 0xFFC080FF, 0.4f, TipoLuz.PULSO, P.FUNDO),
                lz(80.0f, 189.0f, 24.2f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(700.0f, 259.0f, 24.2f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(660.0f, 248.0f, 40.0f, 0xFF80FFC8, 0.2f, TipoLuz.CHAMA, P.MEIO),
                lz(220.0f, 343.0f, 77.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(300.0f, 358.0f, 44.0f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(480.0f, 160.0f, 0xFFC080FF, 0.4f, 605.0f, 40.0f, 0.1f, false, P.FUNDO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 22, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFC080FF, 0xFFC080FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 24.0f, 120.0f, 1000.0f, 390.0f, 0xFF80FFC8, 0xFFC080FF, 1.5f, 11.0f, true, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.FEIXE, P.FUNDO, 460.0f, 60.0f, 100.0f, 280.0f, 0xFFA070FF, 0xFFA070FF, 1, 0.1f, 3, 6.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 100.0f, 100.0f, 800.0f, 260.0f, 0xFFC080FF, 0xFFC080FF, 10, 0.7f, 5, 9.0f, false, true),
            ),
)

private fun unicornio_sombrio_comer(): CenarioDef = def(
    "unicornio_sombrio", Ambiente.COMER, "comer", 0xFF06040EL, 0xFF2A1A46L, 0xFFC080FFL, 0xFF0A0614L,
    listOf(0xFF2A2038L, 0xFF4A3A5AL, 0xFF2A2A3AL, 0xFF3A2A30L, 0xFF8A8AA0L, 0xFFB898D8L, 0xFFC080FFL, 0xFF80FFC8L),
    listOf(
                lz(380.0f, 130.0f, 120.0f, 0xFFA070FF, 0.5f, TipoLuz.PULSO, P.LONGE),
                lz(60.0f, 334.0f, 26.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(150.0f, 334.0f, 26.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(240.0f, 334.0f, 26.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 334.0f, 26.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(420.0f, 334.0f, 26.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(510.0f, 334.0f, 26.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(600.0f, 334.0f, 26.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(690.0f, 334.0f, 26.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(180.0f, 120.0f, 32.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(560.0f, 120.0f, 32.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(330.0f, 96.0f, 40.0f, 0xFFC080FF, 0.2f, TipoLuz.CHAMA, P.FUNDO),
                lz(32.0f, 158.8f, 56.0f, 0xFFD0A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(224.0f, 178.8f, 56.0f, 0xFFD0A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(416.0f, 183.8f, 56.0f, 0xFFD0A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(608.0f, 173.8f, 56.0f, 0xFFD0A0FF, 0.3f, TipoLuz.PULSO, P.FUNDO),
                lz(100.0f, 210.0f, 120.0f, 0xFFFFCF70, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(650.0f, 210.0f, 120.0f, 0xFFFFCF70, 0.2f, TipoLuz.PULSO, P.FUNDO),
                lz(191.0f, 296.0f, 26.0f, 0xFFFFA850, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(200.0f, 292.0f, 26.0f, 0xFFFFA850, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(209.0f, 296.0f, 26.0f, 0xFFFFA850, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(291.0f, 296.0f, 26.0f, 0xFFFFA850, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(300.0f, 292.0f, 26.0f, 0xFFFFA850, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(309.0f, 296.0f, 26.0f, 0xFFFFA850, 0.4f, TipoLuz.CHAMA, P.MEIO),
                lz(330.0f, 335.4f, 49.0f, 0xFFFFD060, 0.2f, TipoLuz.BRASA, P.MEIO),
                lz(760.0f, 370.0f, 36.4f, 0xFFFF8A30, 0.5f, TipoLuz.BRASA, P.MEIO),
                lz(760.0f, 342.2f, 49.4f, 0xFFA060FF, 0.5f, TipoLuz.PULSO, P.MEIO),
                lz(920.0f, 369.2f, 77.0f, 0xFFFFD060, 0.2f, TipoLuz.BRASA, P.MEIO),
                lz(950.0f, 371.6f, 56.0f, 0xFFFFD060, 0.2f, TipoLuz.BRASA, P.MEIO),
                lz(622.3f, 373.0f, 17.7f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(638.3f, 366.5f, 30.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(656.7f, 373.4f, 19.0f, 0xFFD8A0FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(480.0f, 367.0f, 28.6f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(540.0f, 367.0f, 28.6f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(200.0f, 343.0f, 77.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(260.0f, 358.0f, 44.0f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(950.0f, 338.0f, 88.0f, 0xFFC080FF, 0.3f, TipoLuz.PULSO, P.MEIO),
                lz(990.0f, 356.0f, 48.4f, 0xFF80FFC8, 0.3f, TipoLuz.PULSO, P.MEIO),
            ),
    listOf(
                fl(380.0f, 130.0f, 0xFFA070FF, 0.5f, 1300.0f, 60.0f, 0.1f, true, P.LONGE),
                fl(180.0f, 120.0f, 0xFFC080FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(560.0f, 120.0f, 0xFFC080FF, 0.3f, 180.0f, 40.0f, 0.3f, false, P.FUNDO),
                fl(32.0f, 158.8f, 0xFFD0A0FF, 0.2f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(416.0f, 183.8f, 0xFFD0A0FF, 0.2f, 224.0f, 50.0f, 0.2f, false, P.FUNDO),
                fl(100.0f, 210.0f, 0xFFFFCF70, 0.3f, 660.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(650.0f, 210.0f, 0xFFFFCF70, 0.3f, 660.0f, 60.0f, 0.2f, false, P.FUNDO),
                fl(200.0f, 300.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(300.0f, 300.0f, 0xFFFFA850, 0.5f, 220.0f, 40.0f, 0.7f, false, P.MEIO),
                fl(760.0f, 342.2f, 0xFFA060FF, 0.4f, 220.0f, 15.0f, 0.3f, false, P.MEIO),
            ),
    listOf(
                em(TipoParticula.BRILHO, 26, 0.0f, 60.0f, 1024.0f, 380.0f, 0xFFC080FF, 0xFFC080FF, 1.4f, 6.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 16, 24.0f, 120.0f, 1000.0f, 390.0f, 0xFF80FFC8, 0xFFC080FF, 1.5f, 11.0f, true, 1.0f, P.MEIO),
                em(TipoParticula.RUNA, 10, 540.0f, 340.0f, 880.0f, 392.0f, 0xFF80FFC8, 0xFF80FFC8, 1.3f, 7.0f, false, 1.0f, P.MEIO),
                em(TipoParticula.VAGALUME, 8, 0.0f, 200.0f, 1024.0f, 380.0f, 0xFFD0A0FF, 0xFFD0A0FF, 1.1f, 8.0f, false, 1.0f, P.MEIO),
            ),
    listOf(
                vv(TipoVivo.NUVENS, P.FUNDO, 0.0f, 200.0f, 768.0f, 140.0f, 0xFF5A3A8A, 0xFF5A3A8A, 3, 0.2f, 3, 50.0f, false, false),
                vv(TipoVivo.SOBE, P.MEIO, 0.0f, 150.0f, 1024.0f, 240.0f, 0xFFC080FF, 0xFFC080FF, 8, 0.7f, 6, 9.0f, false, true),
                vv(TipoVivo.SOBE, P.MEIO, 180.0f, 250.0f, 700.0f, 120.0f, 0xFFC8A0FF, 0xFFC8A0FF, 12, 0.8f, 21, 9.0f, false, true),
            ),
)

