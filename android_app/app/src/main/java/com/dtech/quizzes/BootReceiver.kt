package com.dtech.quizzes

import android.app.AlarmManager
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Build

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val action = intent.action
        val isExactAlarmChanged = Build.VERSION.SDK_INT >= Build.VERSION_CODES.S &&
            action == AlarmManager.ACTION_SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED

        if (action == Intent.ACTION_BOOT_COMPLETED || isExactAlarmChanged) {
            val sharedPrefs = context.getSharedPreferences("AppPrefs", Context.MODE_PRIVATE)
            val isDailyReminderEnabled = sharedPrefs.getBoolean("is_daily_reminder_enabled", false)

            if (isDailyReminderEnabled) {
                val hour = sharedPrefs.getInt("reminder_hour", 18)
                val minute = sharedPrefs.getInt("reminder_minute", 0)
                NotificationHelper.scheduleDailyReminder(context, hour, minute)
            }

            if (sharedPrefs.getBoolean("is_new_quiz_alerts_enabled", true)) {
                NotificationHelper.scheduleWeeklyExamNotification(context)
            }
        }
    }
}
