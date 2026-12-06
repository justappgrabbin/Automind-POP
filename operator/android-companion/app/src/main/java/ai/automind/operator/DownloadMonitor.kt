package ai.automind.operator

import android.content.Context
import android.os.Build
import android.os.Environment
import android.os.FileObserver
import android.provider.Settings
import java.io.File

object DownloadMonitor {
    private var observer: FileObserver? = null

    fun authorized(context: Context): Boolean = Build.VERSION.SDK_INT < Build.VERSION_CODES.R || Environment.isExternalStorageManager()

    fun startIfAuthorized(context: Context) {
        val app = context.applicationContext as AutoMindApplication
        if (!app.settings.downloadsEnabled || !authorized(context) || observer != null) return
        val directory = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS)
        observer = object : FileObserver(directory, CLOSE_WRITE or MOVED_TO) {
            override fun onEvent(event: Int, path: String?) {
                if (path.isNullOrBlank() || path.endsWith(".crdownload") || path.endsWith(".part")) return
                val file = File(directory, path)
                if (!file.isFile) return
                app.observations.submit(Observation(
                    kind = "download_complete",
                    packageName = "com.android.providers.downloads",
                    text = "Download complete: ${file.name}",
                    metadata = mapOf("filename" to file.name, "size" to file.length()),
                ))
            }
        }.also { it.startWatching() }
    }

    fun permissionIntent(context: Context) = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
        android.content.Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION).apply {
            data = android.net.Uri.parse("package:${context.packageName}")
        }
    } else android.content.Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS).apply {
        data = android.net.Uri.parse("package:${context.packageName}")
    }
}
