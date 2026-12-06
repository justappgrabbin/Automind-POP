package ai.automind.operator

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

class ApiClient(private val settings: SettingsStore) {
    private val jsonType = "application/json; charset=utf-8".toMediaType()
    private val client = OkHttpClient.Builder().connectTimeout(12, TimeUnit.SECONDS).readTimeout(45, TimeUnit.SECONDS).build()

    private fun request(path: String, method: String = "GET", body: JSONObject? = null): JSONObject {
        if (settings.agentToken.isBlank()) throw IllegalStateException("Agent token is not configured")
        val builder = Request.Builder().url("${settings.serverUrl}$path").header("X-AutoMind-Token", settings.agentToken)
        when (method) {
            "POST" -> builder.post((body?.toString() ?: "{}").toRequestBody(jsonType))
            "PUT" -> builder.put((body?.toString() ?: "{}").toRequestBody(jsonType))
        }
        client.newCall(builder.build()).execute().use { response ->
            val text = response.body?.string() ?: "{}"
            if (!response.isSuccessful) throw IllegalStateException("Linux operator returned HTTP ${response.code}")
            return JSONObject(text)
        }
    }

    suspend fun checkConnection(): JSONObject = withContext(Dispatchers.IO) { request("/api/observation-mode") }

    suspend fun sendObservation(observation: Observation): List<String> = withContext(Dispatchers.IO) {
        val payload = JSONObject()
            .put("device_id", settings.deviceId)
            .put("kind", observation.kind)
            .put("package_name", observation.packageName)
            .put("text", observation.text.take(190000))
            .put("screenshot_base64", observation.screenshotBase64 ?: "")
            .put("metadata", JSONObject(observation.metadata))
        val response = request("/api/observations", "POST", payload)
        val suggestions = response.optJSONArray("suggestions") ?: JSONArray()
        buildList {
            for (index in 0 until suggestions.length()) {
                val item = suggestions.getJSONObject(index)
                add("${item.optString("title")}\n${item.optString("detail")}")
            }
        }
    }

    suspend fun pendingActions(): JSONArray = withContext(Dispatchers.IO) {
        request("/api/device-actions/pending?device_id=${settings.deviceId}").optJSONArray("actions") ?: JSONArray()
    }

    suspend fun reportAction(id: String, status: String, result: JSONObject = JSONObject()) = withContext(Dispatchers.IO) {
        request("/api/device-actions/$id/result", "POST", JSONObject().put("status", status).put("result", result))
    }
}
