package ai.automind.operator

import android.app.Application
import android.app.NotificationChannel
import android.app.NotificationManager
import android.os.Build

class AutoMindApplication : Application() {
    lateinit var settings: SettingsStore
        private set
    lateinit var api: ApiClient
        private set
    lateinit var observations: ObservationBus
        private set

    override fun onCreate() {
        super.onCreate()
        settings = SettingsStore(this)
        api = ApiClient(settings)
        observations = ObservationBus(this, settings, api)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = getSystemService(NotificationManager::class.java)
            manager.createNotificationChannel(NotificationChannel("awareness", getString(R.string.capture_channel), NotificationManager.IMPORTANCE_LOW))
            manager.createNotificationChannel(NotificationChannel("controls", getString(R.string.control_channel), NotificationManager.IMPORTANCE_DEFAULT))
        }
        DownloadMonitor.startIfAuthorized(this)
    }
}
