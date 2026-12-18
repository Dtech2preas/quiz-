package com.dtech.quizzes

import android.content.Context
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage

class DTechMessagingService : FirebaseMessagingService() {

    override fun onMessageReceived(remoteMessage: RemoteMessage) {
        super.onMessageReceived(remoteMessage)
        val data = remoteMessage.data
        val title = data["title"] ?: remoteMessage.notification?.title ?: "D-TECH Quizzes"
        val body = data["body"] ?: remoteMessage.notification?.body ?: "You have a new update!"
        val targetUrl = data["target_url"] ?: "https://quiz.dtech-services.co.za/bullet.html"
        val senderId = data["sender_id"] ?: ""
        val type = data["type"] ?: "BULLET_CHALLENGE"

        val sharedPrefs = getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
        val currentUserId = sharedPrefs.getString("current_user_id", "") ?: ""
        if (senderId.isNotBlank() && senderId == currentUserId) {
            return
        }
        // Only default suppression: don't interrupt a player who is mid-challenge
        if (type == "BULLET_CHALLENGE" && sharedPrefs.getLong("bullet_busy_until", 0L) > System.currentTimeMillis()) {
            return
        }

        val channelId = when (type) {
            "DAILY_REMINDER", "TEST_PUSH" -> "DAILY_REMINDERS_V2"
            "NEW_QUIZ", "WEEKLY_EXAM" -> "WEEKLY_EXAMS_V2"
            else -> "BULLET_CHALLENGES_V1"
        }
        NotificationHelper.showPushNotification(
            context = this,
            title = title,
            message = body,
            targetUrl = targetUrl,
            channelId = channelId
        )
    }
}
