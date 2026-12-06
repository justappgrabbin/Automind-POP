package ai.automind.operator

import android.service.notification.NotificationListenerService
import android.service.notification.StatusBarNotification

class NotificationMonitorService : NotificationListenerService() {
    override fun onNotificationPosted(sbn: StatusBarNotification) {
        val app = application as AutoMindApplication
        val packageName = sbn.packageName ?: return
        if (app.settings.paused || packageName in app.settings.excludedPackages || sbn.isOngoing) return
        val extras = sbn.notification.extras
        val title = extras.getCharSequence("android.title")?.toString().orEmpty()
        val text = extras.getCharSequence("android.text")?.toString().orEmpty()
        if (title.isBlank() && text.isBlank()) return
        app.observations.submit(Observation(
            kind = "notification",
            packageName = packageName,
            text = "$title\n$text",
            metadata = mapOf("post_time" to sbn.postTime, "notification_key" to sbn.key),
        ))
    }
}
