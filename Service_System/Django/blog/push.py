"""F3: Send generic FCM person alerts to the authenticated owner's devices.

No photograph, room name, location, or API token is sent in the notification.
Django upload success never depends on FCM availability.
"""
import logging
import os
import re
from pathlib import Path

from .models import PushDevice

logger = logging.getLogger(__name__)


def is_person_event(post):
    # COCO class label 'person', including 'person_0332_...' upload titles.
    return bool(re.search(r'(?<![a-z])person(?![a-z])', f'{post.title} {post.text}'.lower()))


def _firebase_app():
    import firebase_admin
    from firebase_admin import credentials

    path = os.getenv('FIREBASE_SERVICE_ACCOUNT', '').strip()
    if not path:
        logger.warning('F3 push not configured: FIREBASE_SERVICE_ACCOUNT is unset')
        return None
    credential_path = Path(path)
    if not credential_path.is_file():
        logger.warning('F3 push not configured: Firebase credentials file is missing')
        return None
    try:
        return firebase_admin.get_app(name='myroom-f3')
    except ValueError:
        return firebase_admin.initialize_app(
            credentials.Certificate(str(credential_path)), name='myroom-f3'
        )


def notify_person_event(post):
    """One FCM send per registered device for a newly uploaded person event.

    Returns number of messages accepted by FCM; delivery to the device is separately tested.
    """
    if not is_person_event(post):
        return 0
    devices = list(PushDevice.objects.filter(user_id=post.author_id))
    if not devices:
        logger.info('F3 event_id=%s: no registered Android devices', post.pk)
        return 0
    try:
        from firebase_admin import messaging
        app = _firebase_app()
    except ImportError:
        logger.warning('F3 push disabled: firebase-admin is not installed')
        return 0
    if app is None:
        return 0
    count = 0
    for device in devices:
        try:
            message = messaging.Message(
                notification=messaging.Notification(
                    title='My Room',
                    body='Person detected. Open My Room to review.'
                ),
                data={'event_id': str(post.pk), 'category': 'person'},
                android=messaging.AndroidConfig(
                    priority='high',
                    notification=messaging.AndroidNotification(
                        channel_id='person_alerts',
                        click_action='com.example.intrudermonitor.OPEN_HISTORY',
                        tag=f'person-{post.pk}',
                    ),
                ),
                token=device.token,
            )
            messaging.send(message, app=app)
            count += 1
        except messaging.UnregisteredError:
            # Firebase has confirmed that this installation is no longer registered.
            PushDevice.objects.filter(pk=device.pk).delete()
            logger.info('F3 removed unregistered device id=%s', device.pk)
        except Exception as error:
            # Never log the device token or credentials.
            logger.warning('F3 FCM send failed: device_id=%s error_type=%s',
                           device.pk, type(error).__name__)
    logger.info('F3 event_id=%s accepted_by_fcm=%s attempted=%s',
                post.pk, count, len(devices))
    return count
