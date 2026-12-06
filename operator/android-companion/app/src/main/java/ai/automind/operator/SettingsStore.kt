package ai.automind.operator

import android.content.Context
import android.content.SharedPreferences
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import kotlinx.coroutines.flow.MutableStateFlow
import java.util.UUID

data class CompanionStatus(
    val connected: Boolean = false,
    val message: String = "Not paired",
    val lastPackage: String = "",
    val lastEvent: String = "",
)

class SettingsStore(context: Context) {
    private val appContext = context.applicationContext
    private val masterKey = MasterKey.Builder(appContext).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
    private val preferences: SharedPreferences = EncryptedSharedPreferences.create(
        appContext,
        "automind-owner-settings",
        masterKey,
        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM,
    )

    var serverUrl: String
        get() = preferences.getString("server", "http://10.0.2.2:3000")!!.trimEnd('/')
        set(value) = preferences.edit().putString("server", value.trim().trimEnd('/')).apply()
    var agentToken: String
        get() = preferences.getString("token", "")!!
        set(value) = preferences.edit().putString("token", value.trim()).apply()
    val deviceId: String = preferences.getString("device", null) ?: UUID.randomUUID().toString().also {
        preferences.edit().putString("device", it).apply()
    }
    var paused: Boolean
        get() = preferences.getBoolean("paused", true)
        set(value) = preferences.edit().putBoolean("paused", value).apply()
    var screenshots: Boolean
        get() = preferences.getBoolean("screenshots", false)
        set(value) = preferences.edit().putBoolean("screenshots", value).apply()
    var floatingEnabled: Boolean
        get() = preferences.getBoolean("floating", false)
        set(value) = preferences.edit().putBoolean("floating", value).apply()
    var interactionEnabled: Boolean
        get() = preferences.getBoolean("interaction", false)
        set(value) = preferences.edit().putBoolean("interaction", value).apply()
    var downloadsEnabled: Boolean
        get() = preferences.getBoolean("downloads", false)
        set(value) = preferences.edit().putBoolean("downloads", value).apply()
    var excludedPackages: Set<String>
        get() = preferences.getStringSet("excluded", emptySet()) ?: emptySet()
        set(value) = preferences.edit().putStringSet("excluded", value).apply()

    val status = MutableStateFlow(CompanionStatus())
    fun updateStatus(connected: Boolean? = null, message: String? = null, packageName: String? = null, event: String? = null) {
        val current = status.value
        status.value = current.copy(
            connected = connected ?: current.connected,
            message = message ?: current.message,
            lastPackage = packageName ?: current.lastPackage,
            lastEvent = event ?: current.lastEvent,
        )
    }
}
