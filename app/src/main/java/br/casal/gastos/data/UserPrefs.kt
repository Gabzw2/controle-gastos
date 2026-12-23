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
                .remove(KEY_SYNC_CURSOR_TREINADOR)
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

    // ---------------------------------------------------------------- treinador (tudo local do aparelho)

    /** Cursor da escuta de households/{casa}/treinador (zerado junto com [syncCursorMillis] ao trocar de casa). */
    var syncCursorTreinadorMillis: Long
        get() = prefs.getLong(KEY_SYNC_CURSOR_TREINADOR, 0L)
        set(value) = prefs.edit().putLong(KEY_SYNC_CURSOR_TREINADOR, value).apply()

    /** A partir de quanto um gasto é "grande" (pergunta do motivo). Padrão R$ 150,00. */
    var gastoGrandeCents: Long
        get() = prefs.getLong(KEY_GASTO_GRANDE, 15000L)
        set(value) = prefs.edit().putLong(KEY_GASTO_GRANDE, value).apply()

    var resumoDomingoAtivo: Boolean
        get() = prefs.getBoolean(KEY_RESUMO_DOMINGO, true)
        set(value) = prefs.edit().putBoolean(KEY_RESUMO_DOMINGO, value).apply()

    /** Lembretes de conta fixa vencendo. */
    var lembretesAtivos: Boolean
        get() = prefs.getBoolean(KEY_LEMBRETES, true)
        set(value) = prefs.edit().putBoolean(KEY_LEMBRETES, value).apply()

    /** Notificação "Bom dia, hoje dá R$ X" (desligada por padrão: o padrão é a fala no app). */
    var bomDiaAtivo: Boolean
        get() = prefs.getBoolean(KEY_BOM_DIA, false)
        set(value) = prefs.edit().putBoolean(KEY_BOM_DIA, value).apply()

    /** epochDay do último resumo semanal enviado (0 = nunca). */
    var ultimoResumoSemanalEpochDay: Long
        get() = prefs.getLong(KEY_ULTIMO_RESUMO, 0L)
        set(value) = prefs.edit().putLong(KEY_ULTIMO_RESUMO, value).apply()

    /** epochDay da última fala/notificação "pode gastar" da manhã (0 = nunca). */
    var ultimoPodeGastarDia: Long
        get() = prefs.getLong(KEY_ULTIMO_PODE_GASTAR, 0L)
        set(value) = prefs.edit().putLong(KEY_ULTIMO_PODE_GASTAR, value).apply()

    /** Avisos de envelope já dados, chave "2026-12|Mercado|80" (as de outros meses podem ser limpas). */
    var avisosEnvelope: Set<String>
        get() = prefs.getStringSet(KEY_AVISOS_ENVELOPE, null)?.toSet() ?: emptySet()
        set(value) = prefs.edit().putStringSet(KEY_AVISOS_ENVELOPE, HashSet(value)).apply()

    /**
     * Extras que o usuário já tinha antes das conquistas (nunca são tirados). Hoje vazio: skins e estações seguem
     * livres e as conquistas só liberam extras novos (títulos, molduras, emblemas).
     */
    var recompensasLegado: Set<String>
        get() = prefs.getStringSet(KEY_RECOMPENSAS_LEGADO, null)?.toSet() ?: emptySet()
        set(value) = prefs.edit().putStringSet(KEY_RECOMPENSAS_LEGADO, HashSet(value)).apply()

    /** Já pediu POST_NOTIFICATIONS uma vez (Android 13+). */
    var notificacaoPedida: Boolean
        get() = prefs.getBoolean(KEY_NOTIFICACAO_PEDIDA, false)
        set(value) = prefs.edit().putBoolean(KEY_NOTIFICACAO_PEDIDA, value).apply()

    /** Passos do cartão "Falta ligar" que a pessoa dispensou (nomes de PassoPreparo); seguem disponíveis nos Ajustes. */
    var preparoDispensado: Set<String>
        get() = prefs.getStringSet(KEY_PREPARO_DISPENSADO, null)?.toSet() ?: emptySet()
        set(value) = prefs.edit().putStringSet(KEY_PREPARO_DISPENSADO, HashSet(value)).apply()

    /** Ouvintes de mudança (o ouvinte deve ser mantido por quem registra: o SharedPreferences só guarda referência fraca). */
    /** Entrou numa casa: o treinador mostra "Confiram itens repetidos" (se houver) até o casal dispensar. */
    var conferirRepetidos: Boolean
        get() = prefs.getBoolean(KEY_CONFERIR_REPETIDOS, false)
        set(value) = prefs.edit().putBoolean(KEY_CONFERIR_REPETIDOS, value).apply()

    /** Chaves que o painel do treinador lê (nome, gasto grande, avisos): só elas pedem recálculo. */
    val chavesDoPainel: Set<String> get() = setOf(KEY_PERSON, KEY_GASTO_GRANDE, KEY_AVISOS_ENVELOPE)

    fun registrarOuvinte(l: SharedPreferences.OnSharedPreferenceChangeListener) =
        prefs.registerOnSharedPreferenceChangeListener(l)

    fun removerOuvinte(l: SharedPreferences.OnSharedPreferenceChangeListener) =
        prefs.unregisterOnSharedPreferenceChangeListener(l)

    private companion object {
        const val KEY_SYNC_CURSOR_TREINADOR = "sync_cursor_treinador_millis"
        const val KEY_GASTO_GRANDE = "treinador_gasto_grande_cents"
        const val KEY_RESUMO_DOMINGO = "treinador_resumo_domingo"
        const val KEY_LEMBRETES = "treinador_lembretes"
        const val KEY_BOM_DIA = "treinador_bom_dia"
        const val KEY_ULTIMO_RESUMO = "treinador_ultimo_resumo_epoch_day"
        const val KEY_ULTIMO_PODE_GASTAR = "treinador_ultimo_pode_gastar_dia"
        const val KEY_AVISOS_ENVELOPE = "treinador_avisos_envelope"
        const val KEY_RECOMPENSAS_LEGADO = "treinador_recompensas_legado"
        const val KEY_NOTIFICACAO_PEDIDA = "treinador_notificacao_pedida"
        const val KEY_CONFERIR_REPETIDOS = "treinador_conferir_repetidos"
        const val KEY_PREPARO_DISPENSADO = "preparo_dispensado"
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
