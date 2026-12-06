package ai.automind.operator

import android.app.Notification
import android.app.Service
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.PixelFormat
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.media.ImageReader
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.Handler
import android.os.HandlerThread
import android.os.IBinder
import android.util.Base64
import android.util.DisplayMetrics
import androidx.core.app.NotificationCompat
import com.google.android.gms.tasks.Tasks
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import java.io.ByteArrayOutputStream
import java.util.concurrent.atomic.AtomicBoolean

class ScreenCaptureService : Service() {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val capturing = AtomicBoolean(false)
    private val recognizer by lazy { TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS) }
    private var projection: MediaProjection? = null
    private var virtualDisplay: VirtualDisplay? = null
    private var reader: ImageReader? = null
    private var handlerThread: HandlerThread? = null
    private var lastCapture = 0L
    private var lastContext = 0L
    private var currentPackage = ""

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent, flags: Int, startId: Int): Int {
        startForeground(41, notification("Authorized screen awareness is active"))
        if (intent.action == ACTION_STOP) { stopSelf(); return START_NOT_STICKY }
        if (projection != null) return START_STICKY
        val resultCode = intent.getIntExtra(EXTRA_RESULT_CODE, 0)
        val resultData: Intent = intent.getParcelableExtra(EXTRA_RESULT_DATA) ?: run { stopSelf(); return START_NOT_STICKY }
        val manager = getSystemService(MediaProjectionManager::class.java)
        projection = manager.getMediaProjection(resultCode, resultData)
        val app = application as AutoMindApplication
        app.observations.captureService = this
        startCapturePipeline()
        return START_STICKY
    }

    private fun startCapturePipeline() {
        val metrics = resources.displayMetrics
        val scale = minOf(1f, 1280f / metrics.widthPixels)
        val width = (metrics.widthPixels * scale).toInt().coerceAtLeast(320)
        val height = (metrics.heightPixels * scale).toInt().coerceAtLeast(480)
        handlerThread = HandlerThread("automind-screen").also { it.start() }
        val handler = Handler(handlerThread!!.looper)
        reader = ImageReader.newInstance(width, height, PixelFormat.RGBA_8888, 2).also { imageReader ->
            imageReader.setOnImageAvailableListener({ source ->
                if (!capturing.compareAndSet(true, false)) return@setOnImageAvailableListener
                val image = try { source.acquireLatestImage() } catch (_: Exception) { null } ?: return@setOnImageAvailableListener
                try {
                    val plane = image.planes[0]
                    val rowPadding = plane.rowStride - plane.pixelStride * image.width
                    val bitmap = Bitmap.createBitmap(image.width + rowPadding / plane.pixelStride, image.height, Bitmap.Config.ARGB_8888)
                    bitmap.copyPixelsFromBuffer(plane.buffer)
                    val cropped = Bitmap.createBitmap(bitmap, 0, 0, image.width, image.height)
                    scope.launch { processFrame(cropped) }
                } catch (_: Exception) {
                } finally { image.close() }
            }, handler)
            virtualDisplay = projection?.createVirtualDisplay(
                "AutoMindObservation", width, height, metrics.densityDpi,
                DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR, imageReader.surface, null, handler,
            )
        }
        projection?.registerCallback(object : MediaProjection.Callback() {
            override fun onStop() { stopSelf() }
        }, handler)
    }

    private suspend fun processFrame(bitmap: Bitmap) {
        val app = application as AutoMindApplication
        if (app.settings.paused || currentPackage in app.settings.excludedPackages) return
        val text = runCatching { Tasks.await(recognizer.process(InputImage.fromBitmap(bitmap, 0))).text }.getOrDefault("")
        val stream = ByteArrayOutputStream()
        bitmap.compress(Bitmap.CompressFormat.PNG, 100, stream)
        val encoded = Base64.encodeToString(stream.toByteArray(), Base64.NO_WRAP)
        app.observations.submit(Observation(
            kind = "screen",
            packageName = currentPackage,
            text = text.take(60000),
            screenshotBase64 = encoded,
            metadata = mapOf("adaptive_capture" to true, "ocr" to "mlkit"),
        ))
    }

    fun onContextChanged(packageName: String) {
        currentPackage = packageName
        lastContext = System.currentTimeMillis()
        val app = application as AutoMindApplication
        if (!app.settings.screenshots || app.settings.paused || packageName in app.settings.excludedPackages) return
        val now = System.currentTimeMillis()
        val interval = if (now - lastContext < 2500) 2500L else 9000L
        if (now - lastCapture >= interval && capturing.compareAndSet(false, true)) {
            lastCapture = now
            // Accessibility events admit the next available ImageReader frame; no fixed-rate screen polling.
            Handler(android.os.Looper.getMainLooper()).postDelayed({ capturing.set(false) }, 3000)
            if (reader == null) capturing.set(false)
        }
    }

    private fun notification(text: String): Notification = NotificationCompat.Builder(this, "awareness")
        .setSmallIcon(R.drawable.ic_automind)
        .setContentTitle("AutoMind screen awareness")
        .setContentText(text)
        .setOngoing(true)
        .build()

    override fun onDestroy() {
        (application as AutoMindApplication).observations.captureService = null
        virtualDisplay?.release()
        reader?.close()
        projection?.stop()
        handlerThread?.quitSafely()
        recognizer.close()
        scope.cancel()
        super.onDestroy()
    }

    companion object {
        const val ACTION_START = "ai.automind.operator.START_CAPTURE"
        const val ACTION_STOP = "ai.automind.operator.STOP_CAPTURE"
        const val EXTRA_RESULT_CODE = "result_code"
        const val EXTRA_RESULT_DATA = "result_data"
    }
}
