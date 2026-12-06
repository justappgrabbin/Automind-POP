package ai.automind.operator

import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.provider.Settings
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject

class FloatingControlService : Service() {
    private lateinit var windowManager: WindowManager
    private lateinit var app: AutoMindApplication
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val main = Handler(Looper.getMainLooper())
    private var bubble: View? = null
    private var panel: LinearLayout? = null
    private var suggestionView: TextView? = null
    private var actionView: TextView? = null
    private var allowButton: Button? = null
    private var denyButton: Button? = null
    private var pendingAction: JSONObject? = null
    private var expanded = false

    private val suggestionReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            val title = intent.getStringExtra("title") ?: return
            val detail = intent.getStringExtra("detail").orEmpty()
            main.post { suggestionView?.text = "$title\n$detail"; if (!expanded) togglePanel() }
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        app = application as AutoMindApplication
        if (!Settings.canDrawOverlays(this)) { stopSelf(); return }
        startForeground(42, NotificationCompat.Builder(this, "controls").setSmallIcon(R.drawable.ic_automind).setContentTitle("AutoMind floating control").setContentText("Tap the bubble for context and approved actions").setOngoing(true).build())
        windowManager = getSystemService(WINDOW_SERVICE) as WindowManager
        ContextCompat.registerReceiver(this, suggestionReceiver, IntentFilter(ObservationBus.ACTION_SUGGESTION), ContextCompat.RECEIVER_NOT_EXPORTED)
        createBubble()
        pollDeviceActions()
    }

    private fun createBubble() {
        val size = dp(56)
        val view = TextView(this).apply {
            text = "AM"
            textSize = 15f
            setTextColor(Color.rgb(34, 211, 238))
            gravity = Gravity.CENTER
            background = GradientDrawable().apply { shape = GradientDrawable.OVAL; setColor(Color.rgb(12, 18, 32)); setStroke(dp(1), Color.rgb(34, 211, 238)) }
        }
        val params = WindowManager.LayoutParams(size, size, WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE, PixelFormat.TRANSLUCENT).apply {
            gravity = Gravity.TOP or Gravity.START
            x = resources.displayMetrics.widthPixels - size - dp(12)
            y = resources.displayMetrics.heightPixels / 3
        }
        var downX = 0f; var downY = 0f; var startX = 0; var startY = 0; var moved = false
        view.setOnTouchListener { _, event ->
            when (event.action) {
                MotionEvent.ACTION_DOWN -> { downX = event.rawX; downY = event.rawY; startX = params.x; startY = params.y; moved = false; true }
                MotionEvent.ACTION_MOVE -> { val dx = (event.rawX - downX).toInt(); val dy = (event.rawY - downY).toInt(); moved = moved || kotlin.math.abs(dx) + kotlin.math.abs(dy) > 12; params.x = startX + dx; params.y = startY + dy; windowManager.updateViewLayout(view, params); true }
                MotionEvent.ACTION_UP -> { if (!moved) togglePanel(); true }
                else -> false
            }
        }
        windowManager.addView(view, params)
        bubble = view
    }

    private fun togglePanel() {
        if (expanded) { panel?.let(windowManager::removeView); panel = null; expanded = false; return }
        val context = this
        val layout = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(14), dp(16), dp(14))
            background = GradientDrawable().apply { setColor(Color.rgb(12, 18, 32)); cornerRadius = dp(12).toFloat(); setStroke(dp(1), Color.rgb(34, 211, 238)) }
        }
        fun label(text: String, size: Float = 12f) = TextView(context).apply { this.text = text; textSize = size; setTextColor(Color.rgb(224, 230, 240)); setPadding(0, dp(5), 0, dp(5)) }
        fun button(text: String, onClick: () -> Unit) = Button(context).apply { this.text = text; setOnClickListener { onClick() } }
        layout.addView(label("AUTOMIND · OWNER CONTROL", 11f))
        suggestionView = label("No open contextual suggestion", 12f).also(layout::addView)
        actionView = label("", 12f).also(layout::addView)
        allowButton = button("Allow this approved action once") { confirmPending(true) }.also(layout::addView)
        denyButton = button("Deny action") { confirmPending(false) }.also(layout::addView)
        layout.addView(button(if (app.settings.paused) "Resume observation" else "Pause observation") {
            app.settings.paused = !app.settings.paused
            togglePanel(); togglePanel()
        })
        layout.addView(button("Open mission control") {
            startActivity(Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        })
        layout.addView(button("Hide floating control") { stopSelf() })
        val width = minOf(dp(330), resources.displayMetrics.widthPixels - dp(20))
        val params = WindowManager.LayoutParams(width, WindowManager.LayoutParams.WRAP_CONTENT, WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY, WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL, PixelFormat.TRANSLUCENT).apply { gravity = Gravity.CENTER }
        windowManager.addView(layout, params)
        panel = layout
        expanded = true
        renderPending()
    }

    private fun pollDeviceActions() {
        scope.launch {
            while (isActive) {
                if (app.settings.interactionEnabled && !app.settings.paused && pendingAction == null) {
                    runCatching { app.api.pendingActions() }.onSuccess { actions ->
                        if (actions.length() > 0) withContext(Dispatchers.Main) {
                            pendingAction = actions.getJSONObject(0)
                            if (!expanded) togglePanel()
                            renderPending()
                        }
                    }
                }
                delay(4000)
            }
        }
    }

    private fun renderPending() {
        val pending = pendingAction
        actionView?.text = pending?.let { "Approved mission action:\n${it.optJSONObject("action")?.toString(2)}" }.orEmpty()
        allowButton?.visibility = if (pending == null) View.GONE else View.VISIBLE
        denyButton?.visibility = if (pending == null) View.GONE else View.VISIBLE
    }

    private fun confirmPending(allow: Boolean) {
        val pending = pendingAction ?: return
        val id = pending.optString("id")
        val action = pending.optJSONObject("action") ?: JSONObject()
        pendingAction = null
        renderPending()
        if (!allow) { scope.launch { runCatching { app.api.reportAction(id, "rejected") } }; return }
        val service = ObservationAccessibilityService.instance
        if (service == null) {
            scope.launch { app.api.reportAction(id, "failed", JSONObject().put("error", "Accessibility service is not active")) }
            return
        }
        service.performApprovedAction(action) { success, message ->
            scope.launch { runCatching { app.api.reportAction(id, if (success) "completed" else "failed", JSONObject().put("message", message)) } }
        }
    }

    override fun onDestroy() {
        app.settings.floatingEnabled = false
        scope.cancel()
        runCatching { unregisterReceiver(suggestionReceiver) }
        bubble?.let { runCatching { windowManager.removeView(it) } }
        panel?.let { runCatching { windowManager.removeView(it) } }
        super.onDestroy()
    }

    private fun dp(value: Int): Int = (value * resources.displayMetrics.density).toInt()
}
