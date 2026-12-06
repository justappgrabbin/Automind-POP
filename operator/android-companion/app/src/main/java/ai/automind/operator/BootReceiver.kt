package ai.automind.operator

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import androidx.core.content.ContextCompat

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_BOOT_COMPLETED) return
        val app = context.applicationContext as AutoMindApplication
        if (app.settings.floatingEnabled && android.provider.Settings.canDrawOverlays(context)) {
            ContextCompat.startForegroundService(context, Intent(context, FloatingControlService::class.java))
        }
        DownloadMonitor.startIfAuthorized(context)
    }
}
