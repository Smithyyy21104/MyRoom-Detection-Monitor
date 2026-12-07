# My Room Android – Build & genuine integration

This is native Android Java source upgraded from the professor-compatible starter. It reads **real** Django events; it does NOT contain synthetic sample data. Home / History / Settings are bottom tabs; Detail opens from an event. Person/animal and local-date filters work on the fetched records.

## Important limits

- The zip does not ship a Gradle wrapper JAR or compiled APK; it has not been run in a Mac Android Emulator in the assistant's environment. **Build & run on your own Android Studio and verify it.**
- Home/Away control, camera heartbeat, remote Firebase push, and automatic storage retention are **not implemented**. The interface explicitly identifies them as missing rather than displaying fake status.
- Django starter's `/media/` file serving is still publicly reachable: do not upload intimate photos to a public server; secure image serving is a separate F1 task.
- The Android token is held **only in application memory**; it is not saved to preferences and must be re-entered after app process restart. No image disk/memory Glide caching is requested. OS screenshots and Django storage remain separate privacy concerns.

## Open in Android Studio

1. Make a backup of your actual `Root/Client_System/Android` folder.
2. Copy the ZIP's `Client_System/Android/` directory **over the matching folder in your existing `Root/`**. Do not replace `Edge_System` or `Service_System`, which contain your latest working code and local database.
3. Open Android Studio. If the Android project cannot sync because the starter zip lacks `gradle-wrapper.jar`, use **New Project → Empty Views Activity**, Language **Java**, namespace `com.example.intrudermonitor`, minimum API **26**, SDK **35**. Let Android Studio generate a standard Gradle wrapper. Then copy our `app/src/main/` folder and use our `app/build.gradle` dependencies. Alternatively ask Android Studio to regenerate its Gradle wrapper, if offered.
4. Use Gradle JDK **17**. This project's Android Gradle Plugin **8.10.1** requires Gradle **8.11.1** and JDK 17. Wait for Gradle sync to finish.
5. Run an Android emulator. Start Django on the Mac: `python manage.py runserver`.
6. In the Django private `.env` add `10.0.2.2` to the existing `DJANGO_ALLOWED_HOSTS` comma-separated value and **restart Django**. Example `DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,10.0.2.2`; this file stays private and is not committed.
7. Open My Room → Settings. Base URL: `http://10.0.2.2:8000`; token: the actual DRF token belonging to a Django account with permission to list detection posts. Tap **Connect / Refresh**. Do not put the token in source code or screenshots.
8. Return to History. You should see genuine detection posts, including `0332` in the event title (see Event Detail), and images. Filter Person / Animals and a date. A real animal classification remains subject to false positives.
9. For cloud: use your real **HTTPS PythonAnywhere** domain and a valid cloud token; local and cloud Django databases are different until you actually deploy and upload there.

## Test evidence to capture

- An Android emulator with **Home** and actual server connected status (not camera Online).
- **History** showing a real person post and class/date filter.
- **Detail** showing the same real event ID and image as the Django web page.
- Empty filter, invalid token, server unavailable, and back-navigation cases.
- Include terminal path or OS clock and app screen in real screenshots for professor evidence; do not fabricate or use these descriptions as results.

## Correct endpoints

- `GET /api_root/Post/` with `Authorization: Token <TOKEN>`.
- The existing API returns `id`, `title`, `text`, `created_date`, `image`. The client can parse that schema and a future `image_url`/`occurred_at` schema.
- Android Emulator `10.0.2.2` reaches the Mac's loopback host. A physical Android device cannot use `10.0.2.2`; use approved LAN networking or the deployed HTTPS service.
