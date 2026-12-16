package com.dtech.quizzes

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.IOException
import java.security.MessageDigest
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean

class OfflineSyncService : Service() {

    private val executor = Executors.newSingleThreadExecutor()
    private val client = OkHttpClient.Builder()
        .connectTimeout(20, TimeUnit.SECONDS)
        .readTimeout(60, TimeUnit.SECONDS)
        .build()

    companion object {
        const val EXTRA_GRADE = "grade"
        const val EXTRA_SUBJECTS = "subjects"
        private const val CHANNEL_ID = "OFFLINE_SYNC"
        private const val NOTIF_ID = 2001
        private const val PREFS_NAME = "OfflineSyncPrefs"
        private val isRunning = AtomicBoolean(false)

        fun startSync(context: Context, grade: String, subjectsCsv: String = "") {
            val intent = Intent(context, OfflineSyncService::class.java).apply {
                putExtra(EXTRA_GRADE, grade)
                putExtra(EXTRA_SUBJECTS, subjectsCsv)
            }
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                context.startForegroundService(intent)
            } else {
                context.startService(intent)
            }
        }

        private fun safeFileForPath(context: Context, webPath: String): File {
            val dir = File(context.filesDir, "offline_datasets")
            val rel = webPath.trimStart('/').replace("..", "_")
            return File(dir, rel)
        }

        fun getCachedDataset(context: Context, webPath: String): String? {
            return try {
                val f = safeFileForPath(context, webPath)
                if (f.exists() && f.isFile) f.readText(Charsets.UTF_8) else null
            } catch (_: Exception) {
                null
            }
        }

        private fun getDownloadedSubjectsSet(context: Context, grade: String): Set<String> {
            val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            val saved = prefs.getStringSet("downloaded_subjects_$grade", emptySet())?.toMutableSet() ?: mutableSetOf()
            // Also scan disk folders under offline_datasets/dataset/<grade>/
            val gradeDir = File(File(context.filesDir, "offline_datasets"), "dataset/$grade")
            if (gradeDir.exists() && gradeDir.isDirectory) {
                gradeDir.listFiles()?.forEach { sub ->
                    if (sub.isDirectory) {
                        val hasJson = sub.listFiles()?.any { it.name.endsWith(".json") } == true
                        if (hasJson) saved.add(sub.name)
                    }
                }
            }
            // Check weekly_quiz/<grade>
            val weeklyDir = File(File(context.filesDir, "offline_datasets"), "dataset/weekly_quiz/$grade")
            if (weeklyDir.exists() && weeklyDir.isDirectory && (weeklyDir.listFiles()?.any { it.name.endsWith(".json") } == true)) {
                saved.add("weekly_quiz")
            }
            return saved
        }

        fun getDownloadedSubjectsJson(context: Context, grade: String): String {
            val arr = JSONArray()
            getDownloadedSubjectsSet(context, grade).sorted().forEach { arr.put(it) }
            return arr.toString()
        }

        fun getCachedStatsJson(context: Context, grade: String): String {
            val dir = File(context.filesDir, "offline_datasets")
            var count = 0
            var bytes = 0L
            if (dir.exists()) {
                dir.walkTopDown().forEach { f ->
                    if (f.isFile && f.name.endsWith(".json")) {
                        count++
                        bytes += f.length()
                    }
                }
            }
            val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            val subjects = getDownloadedSubjectsSet(context, grade)
            val obj = JSONObject()
            obj.put("count", count)
            obj.put("approxMB", String.format("%.1f", bytes / (1024.0 * 1024.0)))
            obj.put("grade", grade)
            obj.put("version", prefs.getString("version", ""))
            val arr = JSONArray()
            subjects.sorted().forEach { arr.put(it) }
            obj.put("subjects", arr)
            return obj.toString()
        }

        fun getStatusJson(context: Context): String {
            val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            val obj = JSONObject()
            obj.put("state", prefs.getString("state", "idle"))
            obj.put("grade", prefs.getString("grade", ""))
            obj.put("subjects", prefs.getString("subjects", ""))
            obj.put("current", prefs.getInt("current", 0))
            obj.put("total", prefs.getInt("total", 0))
            obj.put("message", prefs.getString("message", ""))
            obj.put("version", prefs.getString("version", ""))
            obj.put("updatedAt", prefs.getLong("updatedAt", 0L))
            return obj.toString()
        }

        fun clearCachedDatasets(context: Context): Boolean {
            return try {
                val dir = File(context.filesDir, "offline_datasets")
                if (dir.exists()) {
                    dir.deleteRecursively()
                }
                context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE).edit().clear().apply()
                true
            } catch (_: Exception) {
                false
            }
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val grade = intent?.getStringExtra(EXTRA_GRADE)?.trim().orEmpty().ifEmpty { "grade12" }
        val subjectsCsv = intent?.getStringExtra(EXTRA_SUBJECTS)?.trim().orEmpty()
        ensureChannel()

        val initialNotif = buildNotification("Preparing offline sync ($grade)...", 0, 0, true)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            startForeground(NOTIF_ID, initialNotif, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
        } else {
            startForeground(NOTIF_ID, initialNotif)
        }

        if (isRunning.compareAndSet(false, true)) {
            executor.execute {
                try {
                    runSync(grade, subjectsCsv)
                } finally {
                    isRunning.set(false)
                    stopForeground(STOP_FOREGROUND_REMOVE)
                    stopSelf(startId)
                }
            }
        }
        return START_NOT_STICKY
    }

    private fun ensureChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if (nm.getNotificationChannel(CHANNEL_ID) == null) {
                val ch = NotificationChannel(CHANNEL_ID, "Offline Dataset Sync", NotificationManager.IMPORTANCE_LOW)
                nm.createNotificationChannel(ch)
            }
        }
    }

    private fun buildNotification(text: String, progress: Int, max: Int, indeterminate: Boolean) =
        NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle("D-TECH Offline Sync")
            .setContentText(text)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setProgress(max, progress, indeterminate)
            .build()

    private fun updateState(
        state: String,
        grade: String,
        subjectsCsv: String,
        current: Int,
        total: Int,
        message: String,
        version: String = ""
    ) {
        getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE).edit()
            .putString("state", state)
            .putString("grade", grade)
            .putString("subjects", subjectsCsv)
            .putInt("current", current)
            .putInt("total", total)
            .putString("message", message)
            .putLong("updatedAt", System.currentTimeMillis())
            .apply {
                if (version.isNotEmpty()) putString("version", version)
            }
            .apply()

        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        nm.notify(NOTIF_ID, buildNotification(message, current, total, total <= 0))
    }

    private fun recordDownloadedSubject(grade: String, subject: String) {
        if (grade.isEmpty() || subject.isEmpty()) return
        val prefs = getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val existing = prefs.getStringSet("downloaded_subjects_$grade", emptySet())?.toMutableSet() ?: mutableSetOf()
        if (existing.add(subject)) {
            prefs.edit().putStringSet("downloaded_subjects_$grade", existing).apply()
        }
    }

    private fun sha256Hex(bytes: ByteArray): String {
        val digest = MessageDigest.getInstance("SHA-256").digest(bytes)
        return digest.joinToString("") { "%02x".format(it) }
    }

    private fun fetchBytesWithRetry(url: String, maxAttempts: Int = 3): ByteArray {
        var lastErr: Exception? = null
        for (attempt in 1..maxAttempts) {
            try {
                val req = Request.Builder()
                    .url(url)
                    .header("Cache-Control", "no-cache")
                    .build()
                client.newCall(req).execute().use { res ->
                    if (!res.isSuccessful) throw IOException("HTTP ${res.code} for $url")
                    return res.body?.bytes() ?: throw IOException("Empty body for $url")
                }
            } catch (e: Exception) {
                lastErr = e
                if (attempt < maxAttempts) {
                    Thread.sleep(500L * attempt)
                }
            }
        }
        throw lastErr ?: IOException("Failed to fetch $url")
    }

    private fun runSync(grade: String, subjectsCsv: String) {
        try {
            val subjectFilter = subjectsCsv.split(",").map { it.trim() }.filter { it.isNotEmpty() }.toSet()
            updateState("downloading", grade, subjectsCsv, 0, 0, "Checking offline manifest...")
            val manifestUrl = "https://quiz.dtech-services.co.za/manifest.json?t=${System.currentTimeMillis()}"
            val manifestBytes = fetchBytesWithRetry(manifestUrl)
            val manifest = JSONObject(String(manifestBytes, Charsets.UTF_8))
            val version = manifest.optString("version", "")
            val allDatasets = manifest.getJSONArray("datasets")

            val targets = mutableListOf<JSONObject>()
            for (i in 0 until allDatasets.length()) {
                val ds = allDatasets.getJSONObject(i)
                val dsGrade = ds.optString("grade", "")
                val dsSubject = ds.optString("subject", "")
                val include = dsGrade.isEmpty() || (dsGrade == grade && (subjectFilter.isEmpty() || subjectFilter.contains(dsSubject)))
                if (include) {
                    targets.add(ds)
                }
            }

            val total = targets.size
            var done = 0
            updateState("downloading", grade, subjectsCsv, 0, total, "Syncing offline quizzes (0/$total)...", version)

            for (ds in targets) {
                val path = ds.getString("path")
                val expectedHash = ds.getString("hash")
                val dsGrade = ds.optString("grade", "")
                val dsSubject = ds.optString("subject", "")
                val outFile = safeFileForPath(this, path)
                val hashFile = File(outFile.parentFile, outFile.name + ".sha256")

                if (outFile.exists() && hashFile.exists() && hashFile.readText(Charsets.UTF_8).trim() == expectedHash) {
                    recordDownloadedSubject(dsGrade, dsSubject)
                    done++
                    updateState("downloading", grade, subjectsCsv, done, total, "Syncing offline quizzes ($done/$total)...", version)
                    continue
                }

                val shortHash = expectedHash.take(10)
                val fileUrl = "https://quiz.dtech-services.co.za$path?h=$shortHash"
                val bytes = fetchBytesWithRetry(fileUrl)
                val actualHash = sha256Hex(bytes)
                if (actualHash != expectedHash) {
                    throw IOException("Hash mismatch for $path")
                }

                outFile.parentFile?.mkdirs()
                val tmpFile = File(outFile.parentFile, outFile.name + ".tmp")
                tmpFile.writeBytes(bytes)
                if (outFile.exists()) outFile.delete()
                if (!tmpFile.renameTo(outFile)) {
                    outFile.writeBytes(bytes)
                    tmpFile.delete()
                }
                hashFile.writeText(expectedHash, Charsets.UTF_8)
                recordDownloadedSubject(dsGrade, dsSubject)

                done++
                updateState("downloading", grade, subjectsCsv, done, total, "Syncing offline quizzes ($done/$total)...", version)
            }

            updateState("complete", grade, subjectsCsv, total, total, "Offline sync complete ($total/$total).", version)
        } catch (e: Exception) {
            e.printStackTrace()
            updateState("error", grade, subjectsCsv, 0, 0, "Sync paused: ${e.message ?: "network error"}")
        }
    }

    override fun onDestroy() {
        executor.shutdownNow()
        super.onDestroy()
    }
}
