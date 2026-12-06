package ai.automind.operator

import android.Manifest
import android.app.Activity
import android.content.ClipDescription
import android.content.Intent
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    private lateinit var app: AutoMindApplication

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        app = application as AutoMindApplication
        setContent {
            MaterialTheme(colorScheme = darkColorScheme(primary = Color(0xFF22D3EE), background = Color(0xFF050810), surface = Color(0xFF0C1220), onBackground = Color(0xFFE0E6F0), onSurface = Color(0xFFE0E6F0))) {
                CompanionScreen(app)
            }
        }
    }

    override fun onResume() {
        super.onResume()
        DownloadMonitor.startIfAuthorized(this)
    }
}

@Composable
fun CompanionScreen(app: AutoMindApplication) {
    val activity = androidx.compose.ui.platform.LocalContext.current as ComponentActivity
    val scope = rememberCoroutineScope()
    val status by app.settings.status.collectAsStateWithLifecycle()
    var server by remember { mutableStateOf(app.settings.serverUrl) }
    var token by remember { mutableStateOf(app.settings.agentToken) }
    var paused by remember { mutableStateOf(app.settings.paused) }
    var screenshots by remember { mutableStateOf(app.settings.screenshots) }
    var interaction by remember { mutableStateOf(app.settings.interactionEnabled) }
    var downloads by remember { mutableStateOf(app.settings.downloadsEnabled) }
    var exclusions by remember { mutableStateOf(app.settings.excludedPackages.joinToString(",")) }
    var refresh by remember { mutableStateOf(0) }
    val projectionLauncher = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        if (result.resultCode == Activity.RESULT_OK && result.data != null) {
            val intent = Intent(activity, ScreenCaptureService::class.java).apply {
                action = ScreenCaptureService.ACTION_START
                putExtra(ScreenCaptureService.EXTRA_RESULT_CODE, result.resultCode)
                putExtra(ScreenCaptureService.EXTRA_RESULT_DATA, result.data)
            }
            ContextCompat.startForegroundService(activity, intent)
        }
    }
    val notificationPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { refresh++ }

    Column(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background).verticalScroll(rememberScrollState()).padding(18.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Spacer(Modifier.height(18.dp))
        Text("AUTOMIND · R1.2", color = MaterialTheme.colorScheme.primary, fontFamily = FontFamily.Monospace, fontSize = 11.sp, letterSpacing = 2.sp)
        Text("Native companion", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.SemiBold)
        Text("Phone permissions feed the Linux authority. Observation starts paused; every capability has its own switch.", color = Color(0xFF9AA6B8), fontSize = 14.sp)
        StatusCard(status)
        Section("PAIR LINUX AUTHORITY") {
            OutlinedTextField(server, { server = it }, Modifier.fillMaxWidth(), label = { Text("Operator URL") }, singleLine = true)
            OutlinedTextField(token, { token = it }, Modifier.fillMaxWidth(), label = { Text("Agent token") }, visualTransformation = PasswordVisualTransformation(), singleLine = true)
            Button({
                app.settings.serverUrl = server; app.settings.agentToken = token
                scope.launch { runCatching { app.api.checkConnection() }.onSuccess { app.settings.updateStatus(connected = true, message = "Agent connection verified") }.onFailure { app.settings.updateStatus(connected = false, message = it.message ?: "Connection failed") } }
            }, Modifier.fillMaxWidth().height(48.dp)) { Text("Save and verify connection") }
            Text("Device ID: ${app.settings.deviceId}", fontFamily = FontFamily.Monospace, fontSize = 10.sp, color = Color(0xFF7E8A9E))
        }
        Section("OBSERVATION") {
            SwitchRow("Observation paused", "No events leave this device while paused", paused) { paused = it; app.settings.paused = it }
            PermissionButton("Enable accessibility context", "Reads foreground app and interface hierarchy; password fields are redacted") {
                activity.startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)); refresh++
            }
            PermissionButton("Enable notification context", "Receives posted notification titles and text") {
                activity.startActivity(Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)); refresh++
            }
            SwitchRow("Adaptive screen capture + OCR", "Requires a fresh MediaProjection consent; sensitive app captures can be excluded", screenshots) { screenshots = it; app.settings.screenshots = it }
            Button({
                val manager = activity.getSystemService(MediaProjectionManager::class.java)
                projectionLauncher.launch(manager.createScreenCaptureIntent())
            }, Modifier.fillMaxWidth().height(48.dp), enabled = screenshots) { Text("Authorize screen capture") }
            OutlinedButton({ activity.stopService(Intent(activity, ScreenCaptureService::class.java)) }, Modifier.fillMaxWidth().height(48.dp)) { Text("Stop active screen capture") }
        }
        Section("FLOATING CONTROL + DEVICE ACTIONS") {
            PermissionButton("Allow floating control", "Creates the movable bubble used for suggestions and one-time action confirmation") {
                if (!Settings.canDrawOverlays(activity)) activity.startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, android.net.Uri.parse("package:${activity.packageName}")))
                else ContextCompat.startForegroundService(activity, Intent(activity, FloatingControlService::class.java))
                app.settings.floatingEnabled = true
            }
            SwitchRow("Approved device interaction", "Still requires an unexpired Linux mission action and a local Allow once tap", interaction) { interaction = it; app.settings.interactionEnabled = it }
            OutlinedButton({ activity.stopService(Intent(activity, FloatingControlService::class.java)) }, Modifier.fillMaxWidth().height(48.dp)) { Text("Hide floating control") }
        }
        Section("FILES + CLIPBOARD") {
            SwitchRow("Monitor authorized Downloads", "Uses all-files access only when you grant it through Android settings", downloads) {
                downloads = it; app.settings.downloadsEnabled = it
                if (it && !DownloadMonitor.authorized(activity)) activity.startActivity(DownloadMonitor.permissionIntent(activity)) else DownloadMonitor.startIfAuthorized(activity)
            }
            Button({
                val clipboard = activity.getSystemService(android.content.ClipboardManager::class.java)
                val clip = clipboard.primaryClip
                val text = if (clip != null && clip.description.hasMimeType(ClipDescription.MIMETYPE_TEXT_PLAIN)) clip.getItemAt(0).coerceToText(activity).toString() else ""
                if (text.isNotBlank()) app.observations.submit(Observation(kind = "clipboard", packageName = activity.packageName, text = text))
            }, Modifier.fillMaxWidth().height(48.dp)) { Text("Share current clipboard explicitly") }
            Text("Android does not permit unrestricted background clipboard reads. This button works only while the companion is in the foreground.", color = Color(0xFF9AA6B8), fontSize = 12.sp)
        }
        Section("APPLICATION EXCLUSIONS") {
            OutlinedTextField(exclusions, { exclusions = it }, Modifier.fillMaxWidth(), label = { Text("Comma-separated package names") }, minLines = 2)
            Button({ app.settings.excludedPackages = exclusions.split(',').map(String::trim).filter(String::isNotBlank).toSet() }, Modifier.fillMaxWidth().height(48.dp)) { Text("Save exclusions") }
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            OutlinedButton({ notificationPermission.launch(Manifest.permission.POST_NOTIFICATIONS) }, Modifier.fillMaxWidth().height(48.dp)) { Text("Allow Android service notifications") }
        }
        Spacer(Modifier.height(36.dp))
    }
}

@Composable
private fun StatusCard(status: CompanionStatus) {
    Card(colors = CardDefaults.cardColors(containerColor = Color(0xFF111A2B))) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
            Text(if (status.connected) "● CONNECTED" else "○ NOT CONNECTED", color = if (status.connected) Color(0xFF34D399) else Color(0xFFFBBF24), fontFamily = FontFamily.Monospace, fontSize = 11.sp)
            Text(status.message, fontWeight = FontWeight.Medium)
            if (status.lastPackage.isNotBlank()) Text("${status.lastEvent}: ${status.lastPackage}", color = Color(0xFF9AA6B8), fontSize = 12.sp)
        }
    }
}

@Composable
private fun Section(title: String, content: @Composable () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(title, color = Color(0xFF9AA6B8), fontFamily = FontFamily.Monospace, fontSize = 10.sp, letterSpacing = 1.5.sp)
        HorizontalDivider(color = Color(0xFF1A2540))
        content()
    }
}

@Composable
private fun SwitchRow(title: String, detail: String, checked: Boolean, onChange: (Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Column(Modifier.weight(1f)) { Text(title, fontWeight = FontWeight.Medium, fontSize = 14.sp); Text(detail, color = Color(0xFF9AA6B8), fontSize = 11.sp) }
        Switch(checked, onChange)
    }
}

@Composable
private fun PermissionButton(title: String, detail: String, onClick: () -> Unit) {
    OutlinedButton(onClick, Modifier.fillMaxWidth().height(48.dp)) { Text(title) }
    Text(detail, color = Color(0xFF9AA6B8), fontSize = 11.sp)
}
