# FinalTerm Project — Verified Progress

Date: 2026-11-24 (starter generation)

## Current status (not a completed project)

| Component | Starter files written | Verified in artifact environment | User/device work needed |
|---|---|---|---|
| Edge baseline class state logic | Yes | 7 Edge Python tests passed | Run with real YOLOv5 and consented webcam/video |
| Edge REST upload code | Yes | Mock upload request tested | Verify real upload to Django and cloud |
| Django model/API/auth/admin | Yes | Python syntax compiled | Install Django, run migrations/API tests, deploy |
| Android native Java/UI | Yes | XML parsed | Generate Gradle wrapper and build/run with Android Studio |
| PythonAnywhere | Deployment instructions | Not deployed | Deploy and configure static/media |
| New F1–F3 functions | Candidates only | Not implemented | Baseline measurement then select new functions |
| Git history | Initial source available | No real student commits made | Initialize/reuse student's Git repository and make real commits |
| Final report screenshots and MP4 | None (correctly) | None | Capture from actual running system |
| Final report PPT | Professor template reviewed | Not filled | Complete with actual evidence |

## Course evidence notes

The professor requires 5+ real commits, at least one genuine error/fix record, same student suffix in Edge-Service-Android evidence, original webcam/video input, realistic before/after comparison for any free feature, and a 1–3-minute embedded MP4. Do not invent these.

## Next exact checkpoint

Start Django locally and confirm `python manage.py test blog` passes. Then log in to the browser at `http://127.0.0.1:8000/accounts/login/` and inspect `/api_root/Post/`.
