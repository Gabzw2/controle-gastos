package br.casal.gastos.data

import android.content.Context
import android.content.SharedPreferences
import br.casal.gastos.mascot.MascotAura

class UserPrefs(context: Context) {
    private val prefs: SharedPreferences =
        context.applicationContext.getSharedPreferences("gastos_prefs", Context.MODE_PRIVATE)

    var personName: String
        get() = prefs.getString(KEY_PERSON, null) ?: "Eu"
        set(value) = prefs.edit().putString(KEY_PERSON, value).apply()

    var captureEnabled: Boolean
        get() = prefs.getBoolean(KEY_CAPTURE, true)
        set(value) = prefs.edit().putBoolean(KEY_CAPTURE, value).apply()

    /** Id interno (longo) da casa no Firestore. Trocar a casa zera o cursor de sincronização e o convite. */
    var householdCode: String?
        get() = prefs.getString(KEY_HOUSEHOLD, null)
        set(value) {
            val e = prefs.edit()
                .remove(KEY_SYNC_CURSOR)
                .remove(KEY_INVITE)
                .remove(KEY_INVITE_EXPIRES)
            if (value == null) e.remove(KEY_HOUSEHOLD) else e.putString(KEY_HOUSEHOLD, value)
            e.apply()
        }

    /** Maior updatedAt (servidor, em ms) já aplicado; o listener só pede o que veio depois (menos uma margem). */
    var syncCursorMillis: Long
        get() = prefs.getLong(KEY_SYNC_CURSOR, 0L)
        set(value) = prefs.edit().putLong(KEY_SYNC_CURSOR, value).apply()

    /** Último código de convite gerado neste celular (só para exibir; expira e é de uso único). */
    var inviteCode: String?
        get() = prefs.getString(KEY_INVITE, null)
        set(value) {
            if (value == null) prefs.edit().remove(KEY_INVITE).remove(KEY_INVITE_EXPIRES).apply()
            else prefs.edit().putString(KEY_INVITE, value).apply()
        }

    var inviteExpiresAtMillis: Long
        get() = prefs.getLong(KEY_INVITE_EXPIRES, 0L)
        set(value) = prefs.edit().putLong(KEY_INVITE_EXPIRES, value).apply()

    /** Chave da skin do mascote escolhido (ex.: "pato_detetive" = "<especie>_<skin>"; valores antigos como "mascotes/pato_detetive.<ext>" ainda são entendidos); skin inexistente ou null = padrão. */
    var mascotFile: String?
        get() = prefs.getString(KEY_MASCOT, null)
        set(value) {
            if (value == null) prefs.edit().remove(KEY_MASCOT).apply()
            else prefs.edit().putString(KEY_MASCOT, value).apply()
        }

    /**
     * Aura do mascote serializada como "TIPO:COR" (ex.: "LUZ:DOURADO"); null = nunca escolhida (padrão
     * [MascotAura.DEFAULT], LUZ:Dourado). Vale para qualquer mascote.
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

    /** Cenário atrás do mascote: "AUTO" (rotina por horário, padrão) ou o nome do Ambiente (RotinaCenario.codificar). */
    var mascotAmbiente: String?
        get() = prefs.getString(KEY_MASCOT_AMBIENTE, null)
        set(value) {
            if (value == null) prefs.edit().remove(KEY_MASCOT_AMBIENTE).apply()
            else prefs.edit().putString(KEY_MASCOT_AMBIENTE, value).apply()
        }

    /** Estação/evento sazonal do cenário: "AUTO" (segue a data, padrão), "PADRAO" (sem sazonalidade) ou o nome da Estacao. */
    var mascotEstacao: String?
        get() = prefs.getString(KEY_MASCOT_ESTACAO, null)
        set(value) {
            if (value == null) prefs.edit().remove(KEY_MASCOT_ESTACAO).apply()
            else prefs.edit().putString(KEY_MASCOT_ESTACAO, value).apply()
        }

    /** Rotina do usuário serializada (RotinaUsuario.serializar); null = nunca editada (vale o preset padrão). */
    var mascotRotina: String?
        get() = prefs.getString(KEY_MASCOT_ROTINA, null)
        set(value) {
            if (value == null) prefs.edit().remove(KEY_MASCOT_ROTINA).apply()
            else prefs.edit().putString(KEY_MASCOT_ROTINA, value).apply()
        }

    /** Ouvintes de mudança (o ouvinte deve ser mantido por quem registra: o SharedPreferences só guarda referência fraca). */
    fun registrarOuvinte(l: SharedPreferences.OnSharedPreferenceChangeListener) =
        prefs.registerOnSharedPreferenceChangeListener(l)

    fun removerOuvinte(l: SharedPreferences.OnSharedPreferenceChangeListener) =
        prefs.unregisterOnSharedPreferenceChangeListener(l)

    private companion object {
        const val KEY_MASCOT_ROTINA = "mascot_rotina"
        const val KEY_MASCOT_ESTACAO = "mascot_estacao"
        const val KEY_MASCOT_AMBIENTE = "mascot_ambiente"
        const val KEY_PERSON = "person_name"
        const val KEY_CAPTURE = "capture_enabled"
        const val KEY_HOUSEHOLD = "household_code"
        const val KEY_SYNC_CURSOR = "sync_cursor_millis"
        const val KEY_INVITE = "invite_code"
        const val KEY_INVITE_EXPIRES = "invite_expires_at"
        const val KEY_MASCOT = "mascot_file"
        const val KEY_MASCOT_AURA = "mascot_aura"
    }
}
