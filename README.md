# FinalTerm — AI Intruder / Object Appearance Monitoring

Course: Mobile/WebService Project (2026 fall). This is a **starter implementation**, not a completed or graded final-project submission.

## Architecture

1. `Edge_System/YOLO`: an existing YOLOv5 pretrained detector identifies MS COCO objects, class-level change detection triggers an HTTP POST of an annotated camera frame.
2. `Service_System/Django`: Django + Django REST Framework + SQLite for local development, token-authenticated image records at `/api_root/Post/`, browser history and admin.
3. `Client_System/Android`: native Java app: user enters server URL and API token, taps Sync, sees detected images in RecyclerView.

**No separately managed NGINX**. PythonAnywhere serves the deployed Django application.

## Required folder names

```
Root/
├── Edge_System/YOLO/
├── Service_System/Django/
├── Client_System/Android/
├── FinalTerm 보고서.pptx              # Add verified final report only
├── url.txt                         # Add actual URLs once deployed
└── README.md
```

Do not submit unfinished report placeholders as if they are real evidence. Never commit passwords or tokens.

## 0. Requirements / setup

- Computer with Python 3.10+ (Python 3.11/3.12 recommended), webcam and VS Code
- Android Studio / Android SDK, emulator or device
- Git/GitHub repository you own
- PythonAnywhere account for cloud deployment
- YOLOv5 local checkout and a **pretrained** `yolov5s.pt` weight file from the official Ultralytics project

### 1. Django local server — Mac/Linux

```bash
cd Root/Service_System/Django
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
# Generate a random SECRET_KEY and put it in .env, not in Git
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

Windows PowerShell: `py -m venv .venv`, `.\\.venv\\Scripts\\Activate.ps1`, `Copy-Item .env.example .env`, `py manage.py ...`. On PowerShell with activation restrictions, use `.venv\\Scripts\\python.exe` directly.

Set `DJANGO_SECRET_KEY` in `.env` before running commands. Set `DJANGO_DEBUG=True` *only for development*.

After creating a user, in a second terminal with this venv active:

```bash
python manage.py drf_create_token YOUR_USERNAME
```

Copy its token privately to **Edge's** `.env` and paste it into **Android** at runtime. Do not capture the token in final screenshots, store it in Git, or use a superuser token for real production clients.

Check locally: visit `http://127.0.0.1:8000/accounts/login/` and log in. The HTML history is `/`, the API is `/api_root/Post/`, admin is `/admin/`.

### 2. Edge YOLOv5 — from a separate terminal

```bash
cd Root/Edge_System/YOLO
python3 -m venv .venv
source .venv/bin/activate
# Bring the professor-approved Ultralytics YOLOv5 repository into ./yolov5
# Example: git clone https://github.com/ultralytics/yolov5.git yolov5
python -m pip install -r yolov5/requirements.txt
python -m pip install -r requirements.txt
# Place pretrained YOLOv5 'yolov5s.pt' inside this YOLO folder
cp .env.example .env
# Set DJANGO_BASE_URL and DJANGO_API_TOKEN in private .env
python monitor.py --source 0
```

For personally recorded video, use `python monitor.py --source /path/to/your-video.mp4`.

Edge's `ChangeDetector` follows Ch08's **class-level 0→1** rule. This does not track unique people and can make duplicates after brief detection dropouts; that is a limitation, not an implemented free feature.

`--no-display` avoids opening a camera window, e.g. for a headless testing session.

### 3. Android

The `Client_System/Android` folder contains Gradle build files and Java/XML source, but **does not bundle a Gradle wrapper binary or an Android SDK**. In Android Studio, create/open an Android Views project, generate the wrapper if prompted, and use these project sources. Use SDK 35, Java 17 and the declared app dependencies. Run on an emulator or connected Android device.

For emulator → local Django, enter `http://10.0.2.2:8000` (only local test cleartext allowance). For the submitted cloud demonstration, enter `https://YOUR_USERNAME.pythonanywhere.com`. Enter the Token value **without** the `Token ` prefix.

The app requests `/api_root/Post/` and shows results. It does not stream live video, and it intentionally does not persist API tokens to disk.

### 4. PythonAnywhere cloud (later, after local test)

Follow PythonAnywhere's official guide for an existing Django project: deploy the folder, create a compatible Python virtualenv, install requirements, set environment variables, configure the WSGI application and static/media mappings, run `migrate`, create accounts, and reload. Before public deployment:

- `DJANGO_DEBUG=False`
- Set a strong `DJANGO_SECRET_KEY` environment variable.
- `DJANGO_ALLOWED_HOSTS=YOUR_USERNAME.pythonanywhere.com`
- Set a `DJANGO_CSRF_TRUSTED_ORIGINS=https://YOUR_USERNAME.pythonanywhere.com` if needed for browser forms.
- Configure `/static/` and `/media/` mappings via the hosting platform.
- Uploaded `/media/` files served as static web assets may be publicly accessible; use only consented demo images. Access-protected image distribution would need an additional design.
- Keep secret values outside Git and make sure you have consent for monitoring footage.

Use the deployed HTTPS base URL for both Edge and Android.

### 5. Actual tests

Before installing Django, the pure-python Edge state logic can be tested:

```bash
cd Root
python -m unittest discover -s Edge_System/YOLO/tests -v
```

After installing Django and setting its `.env`:

```bash
cd Root/Service_System/Django
python manage.py test blog
```

The final report requires *real live-run screenshots* and a 1–3-minute demonstration with the same student-suffix event on Edge, cloud Django and Android. No fake screenshots are supplied here.

## API contract

- `POST /api_root/Post/` (authenticated multipart) with `title`, optional `text`, and `image`.
- `GET /api_root/Post/` (authenticated) returns a JSON array of records, including absolute image URLs.
- `GET /api_root/Post/{id}/` gets one post.
- `POST /api-token-auth/` accepts username/password and returns a DRF token **for initial login/testing only**; don't log credentials or store tokens in source.

### Development history

Make genuine step-by-step commits yourself as you implement and test. The professor requires 5+ real commits, an error fix record, AI usage record, screenshots with identifying markers and a real embedded demo video. This starter ZIP does not represent completed commits or evidence.

## Pending for final submission

- Verify webcam and YOLOv5 on user's machine
- Verify Django tests and API on user's machine (Django unavailable in artifact-generation runtime)
- Build and launch Android in Android Studio
- Deploy and validate on PythonAnywhere
- Implement, measure and document at most three truly new F1–F3 features
- Capture original real screenshots/video, finish official PPT template and `url.txt`

## 6. Real Git commits (performed on your computer)

After reviewing this starter and identifying what is useful, use your own repository and make truthful incremental commits. For a fresh repository, from `Root/`:

```bash
git init
git add .
git commit -m "Initialize final-project Edge Service Client source"
```

Do **not** fabricate later commit dates or split an already finished implementation into fake stages. Make new commits after real test-driven modifications, cloud setup, bug fixes and final features.

Read `PROJECT_STATUS.md` and `AI_ASSISTANCE_LOG.md` before writing the final report.
