package br.casal.gastos.data

import android.content.Context
import android.content.SharedPreferences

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

    private companion object {
        const val KEY_PERSON = "person_name"
        const val KEY_CAPTURE = "capture_enabled"
        const val KEY_HOUSEHOLD = "household_code"
        const val KEY_MASCOT = "mascot_file"
    }
}
