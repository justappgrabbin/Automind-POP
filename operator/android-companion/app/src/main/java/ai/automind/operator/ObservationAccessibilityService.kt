package ai.automind.operator

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import org.json.JSONObject

class ObservationAccessibilityService : AccessibilityService() {
    private lateinit var observations: ObservationBus
    private var lastEventAt = 0L
    private var lastPackage = ""

    override fun onServiceConnected() {
        super.onServiceConnected()
        instance = this
        observations = (application as AutoMindApplication).observations
        (application as AutoMindApplication).settings.updateStatus(message = "Accessibility permission active")
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent) {
        val packageName = event.packageName?.toString() ?: return
        val settings = (application as AutoMindApplication).settings
        if (settings.paused || packageName in settings.excludedPackages) return
        val now = System.currentTimeMillis()
        val appChanged = packageName != lastPackage
        val minimumInterval = if (appChanged) 250L else 1400L
        if (now - lastEventAt < minimumInterval) return
        lastEventAt = now
        lastPackage = packageName
        val hierarchy = rootInActiveWindow?.let { root ->
            val text = StringBuilder()
            var passwordFields = 0
            collectText(root, text, 0) { passwordFields++ }
            if (passwordFields > 0) text.append("\n[${passwordFields} password field(s) redacted]")
            text.toString()
        } ?: event.text.joinToString("\n")
        observations.submit(Observation(
            kind = "accessibility",
            packageName = packageName,
            text = hierarchy.take(60000),
            metadata = mapOf("event_type" to event.eventType, "app_changed" to appChanged),
        ))
    }

    private fun collectText(node: AccessibilityNodeInfo, output: StringBuilder, depth: Int, onPassword: () -> Unit) {
        if (depth > 24 || output.length > 58000) return
        if (node.isPassword) onPassword() else {
            node.text?.toString()?.trim()?.takeIf { it.isNotEmpty() }?.let { output.append(it).append('\n') }
            node.contentDescription?.toString()?.trim()?.takeIf { it.isNotEmpty() }?.let { output.append("[$it]\n") }
            node.viewIdResourceName?.let { output.append("id:$it\n") }
        }
        for (index in 0 until node.childCount) node.getChild(index)?.let { collectText(it, output, depth + 1, onPassword) }
    }

    fun performApprovedAction(action: JSONObject, callback: (Boolean, String) -> Unit) {
        val handler = Handler(Looper.getMainLooper())
        when (action.optString("type")) {
            "global" -> {
                val operation = when (action.optString("operation")) {
                    "back" -> GLOBAL_ACTION_BACK
                    "home" -> GLOBAL_ACTION_HOME
                    "recents" -> GLOBAL_ACTION_RECENTS
                    "notifications" -> GLOBAL_ACTION_NOTIFICATIONS
                    "quick_settings" -> GLOBAL_ACTION_QUICK_SETTINGS
                    else -> null
                }
                val success = operation?.let(::performGlobalAction) ?: false
                callback(success, if (success) "Global action completed" else "Unsupported global action")
            }
            "tap", "swipe" -> {
                val path = Path().apply { moveTo(action.optDouble("x", 0.0).toFloat(), action.optDouble("y", 0.0).toFloat()) }
                val duration = if (action.optString("type") == "swipe") {
                    path.lineTo(action.optDouble("x2", 0.0).toFloat(), action.optDouble("y2", 0.0).toFloat())
                    action.optLong("duration", 450L)
                } else 80L
                val gesture = GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(path, 0, duration)).build()
                dispatchGesture(gesture, object : GestureResultCallback() {
                    override fun onCompleted(gestureDescription: GestureDescription?) = callback(true, "Gesture completed")
                    override fun onCancelled(gestureDescription: GestureDescription?) = callback(false, "Gesture cancelled")
                }, handler)
            }
            "click_text" -> {
                val target = action.optString("text")
                val nodes = rootInActiveWindow?.findAccessibilityNodeInfosByText(target).orEmpty()
                val node = nodes.firstOrNull { it.isClickable || it.parent?.isClickable == true }
                val success = if (node?.isClickable == true) node.performAction(AccessibilityNodeInfo.ACTION_CLICK) else node?.parent?.performAction(AccessibilityNodeInfo.ACTION_CLICK) ?: false
                callback(success, if (success) "Text control clicked" else "Clickable text not found")
            }
            "input_text" -> {
                val focused = rootInActiveWindow?.findFocus(AccessibilityNodeInfo.FOCUS_INPUT)
                val arguments = Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, action.optString("text")) }
                val success = focused?.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, arguments) ?: false
                callback(success, if (success) "Text entered into focused field" else "No focused input field")
            }
            else -> callback(false, "Unsupported action type")
        }
    }

    override fun onInterrupt() = Unit
    override fun onUnbind(intent: android.content.Intent?): Boolean {
        if (instance === this) instance = null
        return super.onUnbind(intent)
    }

    companion object { @Volatile var instance: ObservationAccessibilityService? = null; private set }
}
