// Stubs SO do harness JVM (sem Android SDK): deixam o MascotCatalog real compilar e rodar nos testes.
// org.json.* sobre o MiniJson do app; android.content.Context/AssetManager abrem arquivos de app/src/main/assets.
package org.json

import br.casal.gastos.mascot.MiniJson

class JSONArray(private val l: List<*>) {
    fun length() = l.size
    fun optJSONObject(i: Int): JSONObject? = (l.getOrNull(i) as? Map<*, *>)?.let { JSONObject(it) }
}

class JSONObject(private val m: Map<*, *>) {
    constructor(text: String) : this(MiniJson.parse(text) as? Map<*, *> ?: throw IllegalArgumentException("json"))
    fun optJSONArray(k: String): JSONArray? = (m[k] as? List<*>)?.let { JSONArray(it) }
    fun optString(k: String): String = (m[k] as? String) ?: ""
    fun optString(k: String, d: String): String = (m[k] as? String) ?: d
    fun optBoolean(k: String, d: Boolean): Boolean = (m[k] as? Boolean) ?: d
}
