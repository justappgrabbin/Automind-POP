package ai.automind.operator

import android.content.Context
import android.content.Intent
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch

data class Observation(
    val kind: String,
    val packageName: String = "",
    val text: String = "",
    val screenshotBase64: String? = null,
    val metadata: Map<String, Any?> = emptyMap(),
)

class ObservationBus(
    private val context: Context,
    private val settings: SettingsStore,
    private val api: ApiClient,
) {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    var captureService: ScreenCaptureService? = null

    fun submit(observation: Observation) {
        if (settings.paused || observation.packageName in settings.excludedPackages) return
        settings.updateStatus(packageName = observation.packageName, event = observation.kind)
        if (observation.kind == "accessibility") captureService?.onContextChanged(observation.packageName)
        scope.launch {
            runCatching { api.sendObservation(observation) }
                .onSuccess { suggestions ->
                    settings.updateStatus(connected = true, message = "Connected · observation accepted")
                    suggestions.forEach { suggestion ->
                        val parts = suggestion.split("\n", limit = 2)
                        val intent = Intent(ACTION_SUGGESTION).apply {
                            setPackage(context.packageName)
                            putExtra("title", parts.firstOrNull() ?: "AutoMind suggestion")
                            putExtra("detail", parts.getOrElse(1) { "" })
                        }
                        context.sendBroadcast(intent)
                    }
                }
                .onFailure { settings.updateStatus(connected = false, message = it.message ?: "Observation upload failed") }
        }
    }

    companion object { const val ACTION_SUGGESTION = "ai.automind.operator.SUGGESTION" }
}
