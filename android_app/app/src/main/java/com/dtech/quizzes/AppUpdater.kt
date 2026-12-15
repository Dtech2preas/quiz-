package com.dtech.quizzes

import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.Settings
import android.webkit.JavascriptInterface
import android.widget.Toast
import androidx.core.content.FileProvider
import okhttp3.Call
import okhttp3.Callback
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.io.IOException

class AppUpdater(private val activity: Activity) {

    private val client = OkHttpClient()

    @JavascriptInterface
    fun getAppVersion(): String {
        return BuildConfig.GIT_TAG
    }

    @JavascriptInterface
    fun isPlayBuild(): Boolean {
        return BuildConfig.IS_PLAY_BUILD
    }

    @JavascriptInterface
    fun checkForUpdates(callbackName: String) {
        if (BuildConfig.IS_PLAY_BUILD) {
            notifyFrontend(callbackName, "update_available", "Opening Google Play Store...")
            activity.runOnUiThread {
                val pkg = activity.packageName
                try {
                    activity.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=$pkg")))
                } catch (_: Exception) {
                    try {
                        activity.startActivity(
                            Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=$pkg"))
                        )
                    } catch (_: Exception) {
                        notifyFrontend(callbackName, "error", "Could not open Google Play Store.")
                    }
                }
            }
            return
        }

        val url = "https://quiz.dtech-services.co.za/version.json?t=${System.currentTimeMillis()}"
        val request = Request.Builder()
            .url(url)
            .header("Cache-Control", "no-cache")
            .build()

        client.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                notifyFrontend(callbackName, "error", "Network error checking for updates")
            }

            override fun onResponse(call: Call, response: Response) {
                response.use { res ->
                    if (!res.isSuccessful) {
                        notifyFrontend(callbackName, "error", "Failed to check update: HTTP ${res.code}")
                        return
                    }

                    try {
                        val responseBody = res.body?.string()
                        if (responseBody == null) {
                            notifyFrontend(callbackName, "error", "Empty response from server")
                            return
                        }

                        val json = JSONObject(responseBody)
                        val newVersion = json.optString("version", "").trim()
                        val currentVersion = BuildConfig.GIT_TAG

                        if (currentVersion == "dev-build") {
                            notifyFrontend(callbackName, "no_update", "Dev build, skipping update check.")
                            return
                        }

                        if (newVersion.isEmpty() || newVersion == currentVersion) {
                            notifyFrontend(callbackName, "no_update", "App is up to date ($currentVersion).")
                            return
                        }

                        val downloadUrl = json.optString("apk", "").trim()
                        if (downloadUrl.isNotEmpty()) {
                            val releaseNotesArray = json.optJSONArray("releaseNotes")
                            var releaseNotes = "New version $newVersion available."
                            if (releaseNotesArray != null && releaseNotesArray.length() > 0) {
                                val notesList = mutableListOf<String>()
                                for (i in 0 until releaseNotesArray.length()) {
                                    notesList.add(releaseNotesArray.getString(i))
                                }
                                releaseNotes = notesList.joinToString("\n")
                            }

                            notifyFrontend(callbackName, "update_available", releaseNotes)
                            notifyFrontend(callbackName, "downloading", "Downloading update $newVersion... 0%")
                            downloadAndInstallApk(downloadUrl, callbackName)
                        } else {
                            notifyFrontend(callbackName, "error", "No APK URL found in release.")
                        }
                    } catch (e: Exception) {
                        e.printStackTrace()
                        notifyFrontend(callbackName, "error", "Failed to parse update info.")
                    }
                }
            }
        })
    }

    private fun downloadAndInstallApk(url: String, callbackName: String) {
        val request = Request.Builder().url(url).build()

        client.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                notifyFrontend(callbackName, "error", "Failed to download update.")
            }

            override fun onResponse(call: Call, response: Response) {
                response.use { res ->
                    if (!res.isSuccessful) {
                        notifyFrontend(callbackName, "error", "Download failed: HTTP ${res.code}")
                        return
                    }

                    try {
                        val apkFile = File(activity.cacheDir, "update.apk")
                        if (apkFile.exists()) {
                            apkFile.delete()
                        }

                        val body = res.body ?: throw IOException("Empty APK body")
                        val totalBytes = body.contentLength()
                        var downloadedBytes = 0L
                        var lastPct = -1

                        body.byteStream().use { inputStream ->
                            FileOutputStream(apkFile).use { outputStream ->
                                val buffer = ByteArray(8192)
                                var bytesRead: Int
                                while (inputStream.read(buffer).also { bytesRead = it } != -1) {
                                    outputStream.write(buffer, 0, bytesRead)
                                    downloadedBytes += bytesRead
                                    if (totalBytes > 0) {
                                        val pct = ((downloadedBytes * 100) / totalBytes).toInt()
                                        if (pct != lastPct && (pct % 5 == 0 || pct == 100)) {
                                            lastPct = pct
                                            notifyFrontend(callbackName, "downloading", "Downloading update... $pct%")
                                        }
                                    }
                                }
                                outputStream.flush()
                            }
                        }

                        notifyFrontend(callbackName, "ready", "Update downloaded. Installing...")
                        installApk(apkFile)
                    } catch (e: Exception) {
                        e.printStackTrace()
                        notifyFrontend(callbackName, "error", "Error saving APK file.")
                    }
                }
            }
        })
    }

    private fun installApk(apkFile: File) {
        activity.runOnUiThread {
            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O && !activity.packageManager.canRequestPackageInstalls()) {
                    Toast.makeText(
                        activity,
                        "Please allow 'Install unknown apps' for D-TECH Quizzes, then tap Check for Updates again.",
                        Toast.LENGTH_LONG
                    ).show()
                    val permIntent = Intent(
                        Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:${activity.packageName}")
                    )
                    activity.startActivity(permIntent)
                    return@runOnUiThread
                }

                val intent = Intent(Intent.ACTION_VIEW)
                intent.flags = Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_GRANT_READ_URI_PERMISSION

                val uri = FileProvider.getUriForFile(
                    activity,
                    "${activity.packageName}.fileprovider",
                    apkFile
                )

                intent.setDataAndType(uri, "application/vnd.android.package-archive")
                activity.startActivity(intent)
            } catch (e: Exception) {
                e.printStackTrace()
                Toast.makeText(activity, "Failed to start installation.", Toast.LENGTH_SHORT).show()
            }
        }
    }

    private fun notifyFrontend(callbackName: String, status: String, message: String) {
        if (activity is MainActivity) {
            val safeStatus = JSONObject.quote(status)
            val safeMessage = JSONObject.quote(message)
            val script = "if(window['$callbackName']) { window['$callbackName']($safeStatus, $safeMessage); }"
            activity.runOnUiThread {
                activity.webView.evaluateJavascript(script, null)
            }
        }
    }
}
