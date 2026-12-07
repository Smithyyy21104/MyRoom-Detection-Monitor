# My Room Android feature status (source-code delivery, not a device test)

Implemented in this source package:
- [x] Android Java Clean Light Home, History, Event Detail, Settings
- [x] Three bottom tabs; Detail navigates back to History
- [x] Authenticated `GET /api_root/Post/` with token supplied at runtime
- [x] Actual Django record parsing including id, title, dates, image; no fabricated events
- [x] Person/animal filter + day filter on loaded events
- [x] Explicit loading, auth error, offline/failed-fetch, empty, no-match UI
- [x] Images loaded without Glide disk/memory caching
- [x] No token hardcoded or persisted in preferences

Not implemented yet:
- [ ] Build and verify on Mac Android Studio / emulator (requires user's SDK)
- [ ] Remote PythonAnywhere deployment and cloud integration
- [ ] Secure private media bytes (existing Django media route is public)
- [ ] F1 server-enforced retention and protected media
- [ ] F3 Home/Away remote configuration, Edge status heartbeat, FCM push
- [ ] Measured before/after UX improvement, true animal detections, embedded MP4 and Git commits

Do not mark professor F1/F3 as complete based on this Android code alone.
