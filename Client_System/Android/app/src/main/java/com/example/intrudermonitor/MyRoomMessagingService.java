package com.example.intrudermonitor;

import androidx.annotation.NonNull;
import com.google.firebase.messaging.FirebaseMessagingService;
import com.google.firebase.messaging.RemoteMessage;

/** Display foreground FCM notifications; background notification payloads use system tray. */
public final class MyRoomMessagingService extends FirebaseMessagingService {
    @Override public void onMessageReceived(@NonNull RemoteMessage message) {
        if ("person".equals(message.getData().get("category"))) {
            NotificationHelper.notifyPerson(this, message.getData().get("event_id"));
        }
    }

    @Override public void onNewToken(@NonNull String token) {
        super.onNewToken(token);
        // Deliberately do not persist the user's Django API token in the background.
        // If the FCM installation token rotates, reconnect once in My Room Settings.
    }
}
