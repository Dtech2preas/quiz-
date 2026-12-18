package com.dtech.quizzes

import android.annotation.SuppressLint
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.os.Message
import android.provider.MediaStore
import android.provider.Settings
import androidx.core.app.NotificationManagerCompat
import android.util.Base64
import android.view.ViewGroup
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient

import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebViewClient
import java.net.URLEncoder
import android.widget.FrameLayout
import android.widget.Toast
import android.view.View

import android.webkit.ValueCallback
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import android.view.Window
import android.graphics.Color
import android.view.WindowManager
import android.widget.LinearLayout

import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout
import com.google.firebase.messaging.FirebaseMessaging
import java.io.File
import java.io.FileOutputStream
import java.io.OutputStream

class MainActivity : AppCompatActivity() {

    lateinit var webView: WebView
    private lateinit var swipeRefresh: SwipeRefreshLayout
    private var splashOverlay: LinearLayout? = null
    private var splashHidden = false
    private var lastBackPressMs = 0L
    private var fileChooserCallback: ValueCallback<Array<Uri>>? = null

    private val fileChooserLauncher = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        if (result.resultCode == RESULT_OK) {
            val data = result.data
            val results = if (data?.data != null) {
                arrayOf(data.data!!)
            } else if (data?.clipData != null) {
                val clipData = data.clipData!!
                val uris = mutableListOf<Uri>()
                for (i in 0 until clipData.itemCount) {
                    uris.add(clipData.getItemAt(i).uri)
                }
                uris.toTypedArray()
            } else {
                null
            }
            fileChooserCallback?.onReceiveValue(results)
        } else {
            fileChooserCallback?.onReceiveValue(null)
        }
        fileChooserCallback = null
    }


    private fun isQuizUrl(url: String?): Boolean {
        if (url.isNullOrBlank()) return false
        return url.contains("quiz.html") || url.contains("weekly_quiz.html") || url.contains("test_run_quiz.html")
    }

    private fun isRefreshDisabledUrl(url: String?): Boolean {
        if (url.isNullOrBlank()) return true
        return isQuizUrl(url) || url.contains("login.html") || url.contains("signup.html") || url.startsWith("file://")
    }

    private fun updatePageSecurityAndAwake(url: String?) {
        runOnUiThread {
            if (isQuizUrl(url)) {
                window.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
                window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
            } else {
                window.clearFlags(WindowManager.LayoutParams.FLAG_SECURE)
                window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
            }
            if (::swipeRefresh.isInitialized) {
                swipeRefresh.isEnabled = !isRefreshDisabledUrl(url)
            }
        }
    }

    private fun resolveLaunchUrl(launchIntent: Intent?): String? {
        if (Intent.ACTION_VIEW == launchIntent?.action && launchIntent.data != null) {
            val uri = launchIntent.data!!
            if (uri.scheme == "dtechquiz" && uri.host == "auth") {
                val loginToken = uri.getQueryParameter("login_token")
                if (!loginToken.isNullOrBlank()) {
                    return "https://quiz.dtech-services.co.za/login.html?app_login_token=" + URLEncoder.encode(loginToken, "UTF-8")
                }
            }
            if (uri.scheme == "http" || uri.scheme == "https") {
                return uri.toString()
            }
        }
        return null
    }

    private fun hideSplash() {
        if (splashHidden) return
        splashHidden = true
        val overlay = splashOverlay ?: return
        overlay.animate()
            .alpha(0f)
            .setDuration(250L)
            .withEndAction {
                overlay.visibility = View.GONE
            }
            .start()
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        setContentView(R.layout.activity_main)

        val rootContainer = findViewById<FrameLayout>(R.id.rootContainer)
        ViewCompat.setOnApplyWindowInsetsListener(rootContainer) { view, windowInsets ->
            val insets = windowInsets.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.ime())
            view.setPadding(insets.left, insets.top, insets.right, insets.bottom)
            WindowInsetsCompat.CONSUMED
        }

        splashOverlay = findViewById(R.id.splashOverlay)
        android.os.Handler(android.os.Looper.getMainLooper()).postDelayed({ hideSplash() }, 6000L)

        swipeRefresh = findViewById(R.id.swipeRefresh)
        swipeRefresh.setColorSchemeColors(Color.parseColor("#3b82f6"), Color.parseColor("#eab308"))
        swipeRefresh.setProgressBackgroundColorSchemeColor(Color.parseColor("#1e293b"))
        swipeRefresh.isEnabled = false


        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
                requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 101)
            }
        }

        val webViewContainer = findViewById<FrameLayout>(R.id.webViewContainer)
        webView = WebView(this)
        webView.setBackgroundColor(Color.parseColor("#0b0f19"))
        webViewContainer.addView(webView)

        swipeRefresh.setOnRefreshListener {
            webView.reload()
        }
        swipeRefresh.setOnChildScrollUpCallback { _, _ ->
            webView.scrollY > 0
        }


        webView.addJavascriptInterface(AndroidTheme(this), "AndroidTheme")
        webView.addJavascriptInterface(AndroidReminders(this), "AndroidReminders")
        webView.addJavascriptInterface(AndroidPush(this), "AndroidPush")
        val notifPrefs = getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        if (notifPrefs.getBoolean("is_new_quiz_alerts_enabled", true)) {
            NotificationHelper.scheduleWeeklyExamNotification(this)
        }

        val webSettings: WebSettings = webView.settings
        webSettings.javaScriptEnabled = true
        webSettings.domStorageEnabled = true
        webSettings.allowFileAccess = true
        webSettings.allowContentAccess = true
        webSettings.databaseEnabled = true
        webSettings.cacheMode = WebSettings.LOAD_DEFAULT
        webSettings.setSupportMultipleWindows(true)
        webSettings.javaScriptCanOpenWindowsAutomatically = true


        // Add Javascript interface for base64 downloads
        webView.addJavascriptInterface(AndroidDownloader(this), "AndroidDownloader")
        // Add Javascript interface for opening URLs in external browser
        webView.addJavascriptInterface(AndroidExternalBrowser(this), "AndroidExternalBrowser")
        webView.addJavascriptInterface(AndroidExit(this), "AndroidExit")
        webView.addJavascriptInterface(AppUpdater(this), "AppUpdater")
        webView.addJavascriptInterface(AndroidOfflineBridge(this), "AndroidOfflineBridge")
        webView.addJavascriptInterface(AndroidScreen(this), "AndroidScreen")


        webView.webViewClient = object : WebViewClient() {
            private fun handleUrlLoading(url: String): Boolean {
                // Let all http/https URLs load inside the main WebView.
                if (url.startsWith("http://") || url.startsWith("https://")) {
                    return false
                } else {
                    // For other links (like shein://, intent://, mailto:, tel:, market://, etc.), try to launch an Intent
                    try {
                        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
                        startActivity(intent)
                        return true
                    } catch (e: Exception) {
                        e.printStackTrace()
                        // Fallback or ignore if no app can handle the intent
                        return true
                    }
                }
            }

            override fun shouldOverrideUrlLoading(
                view: WebView?,
                request: WebResourceRequest?
            ): Boolean {
                val url = request?.url.toString()
                return handleUrlLoading(url)
            }

            @Deprecated("Deprecated in Java")
            override fun shouldOverrideUrlLoading(view: WebView?, url: String?): Boolean {
                if (url != null) {
                    return handleUrlLoading(url)
                }
                return false
            }


            override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {
                super.onPageStarted(view, url, favicon)
                updatePageSecurityAndAwake(url)
            }

            override fun onReceivedError(
                view: WebView?,
                request: WebResourceRequest?,
                error: WebResourceError?
            ) {
                super.onReceivedError(view, request, error)
                if (request?.isForMainFrame == true) {
                    if (::swipeRefresh.isInitialized) swipeRefresh.isRefreshing = false
                    hideSplash()
                    val urlStr = request.url?.toString() ?: ""
                    if (urlStr.startsWith("file://")) return
                    val errorCode = error?.errorCode
                    if (errorCode == WebViewClient.ERROR_HOST_LOOKUP || errorCode == WebViewClient.ERROR_CONNECT || errorCode == WebViewClient.ERROR_TIMEOUT || errorCode == WebViewClient.ERROR_UNKNOWN) {
                        val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as? android.net.ConnectivityManager
                        val isOnline = cm?.activeNetworkInfo?.isConnected == true
                        if (!isOnline && !urlStr.contains("offline.html")) {
                            view?.loadUrl("file:///android_asset/offline.html?url=" + URLEncoder.encode(urlStr, "UTF-8"))
                        }
                    }
                }
            }

            @Deprecated("Deprecated in Java")
            override fun onReceivedError(
                view: WebView?,
                errorCode: Int,
                description: String?,
                failingUrl: String?
            ) {
                super.onReceivedError(view, errorCode, description, failingUrl)
                if (::swipeRefresh.isInitialized) swipeRefresh.isRefreshing = false
                hideSplash()
                if (errorCode == WebViewClient.ERROR_HOST_LOOKUP || errorCode == WebViewClient.ERROR_CONNECT || errorCode == WebViewClient.ERROR_TIMEOUT || errorCode == WebViewClient.ERROR_UNKNOWN) {
                    view?.loadUrl("file:///android_asset/offline.html?url=" + URLEncoder.encode(failingUrl ?: "", "UTF-8"))
                }
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                super.onPageFinished(view, url)
                if (::swipeRefresh.isInitialized) swipeRefresh.isRefreshing = false
                updatePageSecurityAndAwake(url)
                hideSplash()
                // Inject a flag into the window object to notify the web app it's running in Android
                view?.evaluateJavascript("window.IS_ANDROID_APP = true; window.IS_PLAY_BUILD = ${BuildConfig.IS_PLAY_BUILD}; if(window.onAndroidAppDetected) { window.onAndroidAppDetected(); }", null)
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(
                webView: WebView?,
                filePathCallback: ValueCallback<Array<Uri>>?,
                fileChooserParams: FileChooserParams?
            ): Boolean {
                fileChooserCallback?.onReceiveValue(null)
                fileChooserCallback = filePathCallback

                val intent = fileChooserParams?.createIntent()
                try {
                    fileChooserLauncher.launch(intent)
                } catch (e: Exception) {
                    fileChooserCallback = null
                    return false
                }
                return true
            }

            override fun onCreateWindow(
                view: WebView?,
                isDialog: Boolean,
                isUserGesture: Boolean,
                resultMsg: Message?
            ): Boolean {
                return false
            }
        }

        // Handle normal downloads (if any)
        webView.setDownloadListener { url, userAgent, contentDisposition, mimetype, contentLength ->
            try {
                val intent = Intent(Intent.ACTION_VIEW)
                intent.data = Uri.parse(url)
                startActivity(intent)
            } catch (e: Exception) {
                Toast.makeText(this@MainActivity, "Cannot download this file", Toast.LENGTH_SHORT).show()
            }
        }

        val sharedPrefs = getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        val isFirstLaunch = sharedPrefs.getBoolean("isFirstLaunch", true)
        if (isFirstLaunch) {
            sharedPrefs.edit().putBoolean("isFirstLaunch", false).apply()
        }

        val initialUrl = resolveLaunchUrl(intent)
        if (initialUrl != null) {
            webView.loadUrl(initialUrl)
        } else {
            webView.loadUrl("https://quiz.dtech-services.co.za/login.html")
        }

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                val now = System.currentTimeMillis()
                if (webView.canGoBack()) {
                    if (isQuizUrl(webView.url) && now - lastBackPressMs > 2000L) {
                        lastBackPressMs = now
                        Toast.makeText(this@MainActivity, "Press back again to leave quiz", Toast.LENGTH_SHORT).show()
                        return
                    }
                    webView.goBack()
                } else {
                    if (now - lastBackPressMs > 2000L) {
                        lastBackPressMs = now
                        Toast.makeText(this@MainActivity, "Press back again to exit", Toast.LENGTH_SHORT).show()
                        return
                    }
                    webView.evaluateJavascript("if(window.OfflineAPI) { window.OfflineAPI.attemptSync(); }", null)
                    finish()
                }
            }
        })
    }


    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        val deepLinkUrl = resolveLaunchUrl(intent)
        if (deepLinkUrl != null && ::webView.isInitialized) {
            webView.loadUrl(deepLinkUrl)
        }
    }

    override fun onPause() {
        super.onPause()
        webView.evaluateJavascript("if(window.OfflineAPI) { window.OfflineAPI.attemptSync(); }", null)
    }
}

class AndroidDownloader(private val context: Context) {
    @JavascriptInterface
    fun saveBase64Image(base64Data: String, filename: String) {
        val uiHandler = android.os.Handler(android.os.Looper.getMainLooper())
        try {
            val base64Image = base64Data.split(",")[1]
            val decodedBytes = Base64.decode(base64Image, Base64.DEFAULT)

            val outputStream: OutputStream?
            val resolver = context.contentResolver

            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                val contentValues = ContentValues().apply {
                    put(MediaStore.MediaColumns.DISPLAY_NAME, "$filename.png")
                    put(MediaStore.MediaColumns.MIME_TYPE, "image/png")
                    put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_PICTURES + "/DTechQuizzes")
                }
                val imageUri = resolver.insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, contentValues)
                outputStream = imageUri?.let { resolver.openOutputStream(it) }
            } else {
                // Check if we have permission first, if not we will just notify the user.
                if (androidx.core.content.ContextCompat.checkSelfPermission(
                        context,
                        android.Manifest.permission.WRITE_EXTERNAL_STORAGE
                    ) != android.content.pm.PackageManager.PERMISSION_GRANTED
                ) {
                    uiHandler.post {
                        Toast.makeText(context, "Storage permission is required to download certificates.", Toast.LENGTH_LONG).show()
                    }
                    if (context is MainActivity) {
                        context.requestPermissions(arrayOf(android.Manifest.permission.WRITE_EXTERNAL_STORAGE), 100)
                    }
                    return
                }

                val imagesDir = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_PICTURES)
                val appDir = File(imagesDir, "DTechQuizzes")
                if (!appDir.exists()) {
                    appDir.mkdirs()
                }
                val imageFile = File(appDir, "$filename.png")
                outputStream = FileOutputStream(imageFile)
            }

            outputStream?.use {
                it.write(decodedBytes)
                uiHandler.post {
                    Toast.makeText(context, "Certificate saved to Pictures/DTechQuizzes", Toast.LENGTH_LONG).show()
                }
            } ?: run {
                uiHandler.post {
                    Toast.makeText(context, "Failed to create file for certificate", Toast.LENGTH_SHORT).show()
                }
            }

        } catch (e: Exception) {
            e.printStackTrace()
            uiHandler.post {
                Toast.makeText(context, "Failed to save certificate", Toast.LENGTH_SHORT).show()
            }
        }
    }
}




class AndroidExternalBrowser(private val context: Context) {
    @JavascriptInterface
    fun openUrl(url: String) {
        try {
            val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            context.startActivity(intent)
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }
}


class AndroidExit(private val activity: AppCompatActivity) {
    @JavascriptInterface
    fun closeApp() {
        activity.runOnUiThread {
            activity.finish()
        }
    }
}

class AndroidTheme(private val activity: AppCompatActivity) {
    @JavascriptInterface
    fun setColors(statusBarHex: String, navBarHex: String) {
        activity.runOnUiThread {
            try {
                val window: Window = activity.window
                window.addFlags(WindowManager.LayoutParams.FLAG_DRAWS_SYSTEM_BAR_BACKGROUNDS)
                window.statusBarColor = Color.parseColor(statusBarHex)
                window.navigationBarColor = Color.parseColor(navBarHex)
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }
}

class AndroidReminders(private val context: Context) {
    @JavascriptInterface
    fun enableReminder(hour: Int, minute: Int): String {
        val sharedPrefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        sharedPrefs.edit()
            .putBoolean("is_daily_reminder_enabled", true)
            .putInt("reminder_hour", hour)
            .putInt("reminder_minute", minute)
            .apply()

        val exact = NotificationHelper.scheduleDailyReminder(context, hour, minute)
        return if (exact) "EXACT_OK" else "NEEDS_EXACT_PERMISSION"
    }

    @JavascriptInterface
    fun disableReminder() {
        val sharedPrefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        sharedPrefs.edit()
            .putBoolean("is_daily_reminder_enabled", false)
            .apply()

        NotificationHelper.cancelDailyReminder(context)
    }

    @JavascriptInterface
    fun enableNewQuizAlerts() {
        val sharedPrefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        sharedPrefs.edit()
            .putBoolean("is_new_quiz_alerts_enabled", true)
            .apply()

        NotificationHelper.scheduleWeeklyExamNotification(context)
    }

    @JavascriptInterface
    fun disableNewQuizAlerts() {
        val sharedPrefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        sharedPrefs.edit()
            .putBoolean("is_new_quiz_alerts_enabled", false)
            .apply()

        NotificationHelper.cancelWeeklyExamNotification(context)
    }

    @JavascriptInterface
    fun canScheduleExactAlarms(): Boolean {
        return NotificationHelper.canScheduleExactAlarms(context)
    }

    @JavascriptInterface
    fun openExactAlarmSettings() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            try {
                val intent = Intent(
                    Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,
                    Uri.parse("package:" + context.packageName)
                ).apply {
                    addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                }
                context.startActivity(intent)
                return
            } catch (_: Exception) {}
        }
        openNotificationSettings()
    }

    @JavascriptInterface
    fun areNotificationsEnabled(): Boolean {
        return NotificationManagerCompat.from(context).areNotificationsEnabled()
    }

    @JavascriptInterface
    fun openNotificationSettings() {
        try {
            val intent = Intent().apply {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    action = Settings.ACTION_APP_NOTIFICATION_SETTINGS
                    putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName)
                } else {
                    action = Settings.ACTION_APPLICATION_DETAILS_SETTINGS
                    data = Uri.parse("package:" + context.packageName)
                }
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            context.startActivity(intent)
        } catch (_: Exception) {}
    }

    @JavascriptInterface
    fun sendTestNotification() {
        NotificationHelper.showNotificationNow(
            context,
            "D-TECH Quizzes",
            "Notifications are working! You'll get reminders even when the app is closed."
        )
    }

    @JavascriptInterface
    fun scheduleTestNotificationIn(seconds: Int): String {
        val exact = NotificationHelper.scheduleDelayedTestNotification(context, seconds)
        return if (exact) "EXACT_OK" else "NEEDS_EXACT_PERMISSION"
    }
}

class AndroidOfflineBridge(private val context: Context) {
    @JavascriptInterface
    fun startBackgroundSync(grade: String) {
        OfflineSyncService.startSync(context, grade, "")
    }

    @JavascriptInterface
    fun startBackgroundSync(grade: String, subjectsCsv: String) {
        OfflineSyncService.startSync(context, grade, subjectsCsv)
    }

    @JavascriptInterface
    fun getCachedDataset(path: String): String? {
        return OfflineSyncService.getCachedDataset(context, path)
    }

    @JavascriptInterface
    fun getSyncStatus(): String {
        return OfflineSyncService.getStatusJson(context)
    }

    @JavascriptInterface
    fun getDownloadedSubjects(grade: String): String {
        return OfflineSyncService.getDownloadedSubjectsJson(context, grade)
    }

    @JavascriptInterface
    fun getCachedStats(grade: String): String {
        return OfflineSyncService.getCachedStatsJson(context, grade)
    }

    @JavascriptInterface
    fun clearCachedDatasets(): Boolean {
        return OfflineSyncService.clearCachedDatasets(context)
    }
}

class AndroidScreen(private val activity: AppCompatActivity) {
    @JavascriptInterface
    fun setKeepAwake(enabled: Boolean) {
        activity.runOnUiThread {
            if (enabled) {
                activity.window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
            } else {
                activity.window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
            }
        }
    }
}

class AndroidPush(private val context: Context) {
    private fun sanitizeToken(raw: String): String {
        return raw.trim().lowercase().replace(Regex("[^a-z0-9_]"), "_").replace(Regex("_+"), "_").trim('_')
    }

    @JavascriptInterface
    fun setBulletBusy(busy: Boolean) {
        val prefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        // Auto-expires after 4 minutes so a crashed match can never silence challenges forever
        prefs.edit().putLong("bullet_busy_until", if (busy) System.currentTimeMillis() + 4 * 60 * 1000L else 0L).apply()
    }

    @JavascriptInterface
    fun syncBulletTopics(userId: String, grade: String, enabled: Boolean, subjectsCsv: String) {
        val prefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        if (userId.isNotBlank()) {
            prefs.edit().putString("current_user_id", userId.trim()).apply()
        }

        val cleanGrade = sanitizeToken(grade)
        val desired = mutableSetOf<String>()
        if (enabled && cleanGrade.isNotBlank() && subjectsCsv.isNotBlank()) {
            subjectsCsv.split(",").forEach { rawSub ->
                val cleanSub = sanitizeToken(rawSub)
                if (cleanSub.isNotBlank()) {
                    desired.add("bullet_${cleanGrade}_${cleanSub}")
                }
            }
        }

        val previous = prefs.getStringSet("subscribed_bullet_topics", emptySet())?.toSet() ?: emptySet()
        val fcm = FirebaseMessaging.getInstance()
        previous.filter { it !in desired }.forEach { topic ->
            try { fcm.unsubscribeFromTopic(topic) } catch (_: Exception) {}
        }
        desired.forEach { topic ->
            try { fcm.subscribeToTopic(topic) } catch (_: Exception) {}
        }
        prefs.edit().putStringSet("subscribed_bullet_topics", desired).apply()
    }

    @JavascriptInterface
    fun syncNewQuizTopic(grade: String, enabled: Boolean) {
        val prefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        val cleanGrade = sanitizeToken(grade)
        val desired = if (enabled && cleanGrade.isNotBlank()) "new_quizzes_${cleanGrade}" else ""
        val prev = prefs.getString("subscribed_new_quiz_topic", "") ?: ""
        val fcm = FirebaseMessaging.getInstance()
        if (prev.isNotBlank() && prev != desired) {
            try { fcm.unsubscribeFromTopic(prev) } catch (_: Exception) {}
        }
        if (desired.isNotBlank()) {
            try { fcm.subscribeToTopic(desired) } catch (_: Exception) {}
            try { fcm.subscribeToTopic("weekly_exams_all") } catch (_: Exception) {}
        } else {
            try { fcm.unsubscribeFromTopic("weekly_exams_all") } catch (_: Exception) {}
        }
        prefs.edit().putString("subscribed_new_quiz_topic", desired).apply()
    }

    @JavascriptInterface
    fun syncDailyReminderTopic(enabled: Boolean, hour: Int) {
        val prefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        val desired = if (enabled && hour in 0..23) {
            "daily_reminder_" + hour.toString().padStart(2, '0')
        } else {
            ""
        }
        val prev = prefs.getString("subscribed_daily_topic", "") ?: ""
        val fcm = FirebaseMessaging.getInstance()
        if (prev.isNotBlank() && prev != desired) {
            try { fcm.unsubscribeFromTopic(prev) } catch (_: Exception) {}
        }
        if (desired.isNotBlank()) {
            try { fcm.subscribeToTopic(desired) } catch (_: Exception) {}
        }
        prefs.edit().putString("subscribed_daily_topic", desired).apply()
    }

    @JavascriptInterface
    fun syncSelfTestTopic(userId: String) {
        val cleanId = sanitizeToken(userId)
        if (cleanId.isBlank()) return
        val prefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        prefs.edit().putString("current_user_id", userId.trim()).apply()
        try {
            FirebaseMessaging.getInstance().subscribeToTopic("user_test_${cleanId}")
        } catch (_: Exception) {}
    }
}
