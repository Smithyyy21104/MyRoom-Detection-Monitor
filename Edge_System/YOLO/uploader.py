from datetime import datetime
import cv2
import requests

class EventUploader:
    def __init__(self, base_url, token, student_suffix=''):
        self.base_url = base_url.rstrip('/')
        self.token = token.strip()
        self.student_suffix = student_suffix.strip()
        if not self.base_url.startswith(('https://', 'http://')):
            raise ValueError('Set DJANGO_BASE_URL including http:// or https://')
        if not self.token:
            raise ValueError('Set DJANGO_API_TOKEN in private .env (never commit it)')

    def send(self, detected_classes, image):
        now = datetime.now()
        stamp = now.strftime('%Y%m%d_%H%M%S_%f')
        suffix = f'_{self.student_suffix}' if self.student_suffix else ''
        label = '-'.join(detected_classes)
        title = f'{label}{suffix}_{stamp}'[:200]
        ok, buf = cv2.imencode('.jpg', cv2.resize(image, (320, 240)))
        if not ok:
            raise ValueError('Failed to encode JPG')
        response = requests.post(
            self.base_url + '/api_root/Post/',
            headers={'Authorization': 'Token ' + self.token, 'Accept': 'application/json'},
            data={'title': title, 'text': ', '.join(detected_classes)},
            files={'image': (stamp + '.jpg', buf.tobytes(), 'image/jpeg')},
            timeout=20,
        )
        response.raise_for_status()
        return response.json()
