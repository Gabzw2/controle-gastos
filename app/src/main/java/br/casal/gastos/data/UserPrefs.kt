package br.casal.gastos.data

import android.content.Context
import android.content.SharedPreferences
import br.casal.gastos.core.cenario.AgendaCenarios
import br.casal.gastos.core.cenario.Fixacao
import br.casal.gastos.core.cenario.Lugar
import br.casal.gastos.mascot.MascotAura
import java.time.LocalDateTime

class UserPrefs(context: Context) {
    private val prefs: SharedPreferences =
        context.applicationContext.getSharedPreferences("gastos_prefs", Context.MODE_PRIVATE)

    var personName: String
        get() = prefs.getString(KEY_PERSON, null) ?: "Eu"
        set(value) = prefs.edit().putString(KEY_PERSON, value).apply()

    var captureEnabled: Boolean
        get() = prefs.getBoolean(KEY_CAPTURE, true)
        set(value) = prefs.edit().putBoolean(KEY_CAPTURE, value).apply()

    var householdCode: String?
        get() = prefs.getString(KEY_HOUSEHOLD, null)
        set(value) {
            if (value == null) prefs.edit().remove(KEY_HOUSEHOLD).apply()
            else prefs.edit().putString(KEY_HOUSEHOLD, value).apply()
        }

    /** Caminho do .glb do mascote escolhido (ex.: "mascotes/pato_detetive.glb"); null = padrão. */
    var mascotFile: String?
        get() = prefs.getString(KEY_MASCOT, null)
        set(value) {
            if (value == null) prefs.edit().remove(KEY_MASCOT).apply()
            else prefs.edit().putString(KEY_MASCOT, value).apply()
        }

    /**
     * Aura do mascote serializada como "TIPO:COR" (ex.: "BRILHO:DOURADO"); null = nunca escolhida (padrão
     * [MascotAura.DEFAULT], BRILHO:Dourado). Vale para qualquer mascote.
     */
    var mascotAura: String?
        get() = prefs.getString(KEY_MASCOT_AURA, null)
        set(value) {
            if (value == null) prefs.edit().remove(KEY_MASCOT_AURA).apply()
            else prefs.edit().putString(KEY_MASCOT_AURA, value).apply()
        }

    /** Aura já interpretada; valor ausente ou inválido vira o padrão. */
    var mascotAuraValue: MascotAura
        get() = MascotAura.parse(mascotAura)
        set(value) {
            mascotAura = value.serialize()
        }

    /**
     * Agenda semanal do mascote (onde ele está em cada horário), guardada neste aparelho com
     * [AgendaCenarios.codificar]; ausente ou inválida = [AgendaCenarios.PADRAO].
     */
    var agendaCenarios: AgendaCenarios
        get() = AgendaCenarios.decodificar(prefs.getString(KEY_AGENDA_CENARIOS, null)) ?: AgendaCenarios.PADRAO
        set(value) = prefs.edit().putString(KEY_AGENDA_CENARIOS, value.codificar()).apply()

    /**
     * "Levar para..." (toque longo no cenário): lugar fixado até uma data/hora, serializado como
     * "LUGAR|2026-12-12T18:00". Valor ausente ou inválido = null (vale a agenda).
     */
    var fixacaoCenario: Fixacao?
        get() = prefs.getString(KEY_FIXACAO_CENARIO, null)?.let { s ->
            runCatching {
                val i = s.indexOf('|')
                Fixacao(Lugar.valueOf(s.substring(0, i)), LocalDateTime.parse(s.substring(i + 1)))
            }.getOrNull()
        }
        set(value) {
            if (value == null) prefs.edit().remove(KEY_FIXACAO_CENARIO).apply()
            else prefs.edit().putString(KEY_FIXACAO_CENARIO, "${value.lugar.name}|${value.ate}").apply()
        }

    private companion object {
        const val KEY_PERSON = "person_name"
        const val KEY_CAPTURE = "capture_enabled"
        const val KEY_HOUSEHOLD = "household_code"
        const val KEY_MASCOT = "mascot_file"
        const val KEY_MASCOT_AURA = "mascot_aura"
        const val KEY_AGENDA_CENARIOS = "agenda_cenarios"
        const val KEY_FIXACAO_CENARIO = "fixacao_cenario"
    }
}
