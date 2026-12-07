# My Room — F3 Person Alert Android Upgrade

## Required Firebase setup BEFORE Android Studio Gradle Sync

1. Go to Firebase Console → Add project (e.g. `MyRoom`). No payment is necessary for FCM.
2. Add Android app. Exact package name: `com.example.intrudermonitor` (must match `app/build.gradle`).
3. Download **`google-services.json`** from that registered Android app.
4. Place it at `Root/Client_System/Android/app/google-services.json` on your Mac.
5. From the repository **Root** folder on your Mac, add Firebase files to `.gitignore` (preserve other rules):

```bash
printf '\n**/google-services.json\n**/*service-account*.json\n' >> .gitignore
```

6. Do NOT commit `google-services.json` or your server-side Firebase Admin service-account JSON into a public repository.

## Apply upgrade to the EXISTING Android Studio project

1. Stop the app in Android Studio.
2. Back up `Root/Client_System/Android` (including current source).
3. Extract `MyRoom_F3_Android_Patch_v1.zip` directly inside `Root/Client_System/Android` so it updates `app/...` and root `build.gradle`.
4. Keep your previously downloaded `google-services.json` in `app/`.
5. Android Studio → Sync Project with Gradle Files, then **Build → Rebuild Project**.
6. Run on your Pixel 8 emulator with Google Play services.

Changes:
- Firebase Cloud Messaging Java SDK via Gradle Firebase BoM.
- Android 13+ runtime `POST_NOTIFICATIONS` request.
- `MyRoomMessagingService` handles foreground push notifications; Android system handles notification payloads in background.
- Notification tap opens History (and refreshes it when in-app token is active).
- **Exactly one new switch** in Settings: "Person alerts". No redesign of the Home/History/Detail screens.
- Registration only when user has connected to an **HTTPS** Django server. No Django token persisted on disk; FCM installation token stored server-side under the authenticated account.
- No camera photo or private location appears in notification.

## Test it

1. Django cloud F3 patch must already be installed, migrated, and reloaded.
2. Connect Android in My Room Settings to `https://samz21.pythonanywhere.com` using its **cloud Django API token**. F2 tests had switched Android to the local server, so explicitly switch back.
3. Turn on **Person alerts**; allow notifications if Android prompts.
4. Wait for the label: `Device registered · test a real alert next`.
5. Background the Android app, run Mac YOLO, trigger one person detection, and verify a push appears.
6. Tap the push and inspect Event History, then compare the event ID with the YOLO upload log.
7. Disable "Person alerts", upload a new person event, and verify no new push for that device; verify registered device count if needed.
8. Test animal-only upload (if real animal detection available); it should not trigger a person push.

Notes:
- If the app is force-stopped by the Android user/OS, FCM notifications may not arrive until it is opened again.
- Android app does not persist your Django token; after a process restart the notification can open History but you may need to reconnect in Settings to fetch its private photograph.
- A Firebase server acceptance response is not proof that the user saw the notification. Capture an actual emulator screenshot.
