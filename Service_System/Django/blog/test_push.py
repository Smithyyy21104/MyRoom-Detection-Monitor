"""F3 integration tests that never contact Firebase or send real messages."""
from io import BytesIO
from unittest.mock import patch
from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient
from .models import Post, PushDevice
from .push import is_person_event, notify_person_event


class PushTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user('pushowner', password='test-only-pass')
        self.other = get_user_model().objects.create_user('otherowner', password='test-only-pass')
        self.token = Token.objects.create(user=self.owner)
        self.other_token = Token.objects.create(user=self.other)
        self.client = APIClient()

    def auth(self, token=None):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + (token or self.token.key))

    def image(self):
        buffer = BytesIO()
        Image.new('RGB', (5, 5), 'white').save(buffer, 'JPEG')
        return SimpleUploadedFile('f3.jpg', buffer.getvalue(), content_type='image/jpeg')

    def test_device_register_denies_anonymous(self):
        resp = self.client.post('/api_root/push-device/', {'fcm_token': 't' * 120})
        self.assertEqual(resp.status_code, 401)

    def test_device_registration_owner_scoped(self):
        self.auth()
        resp = self.client.post('/api_root/push-device/', {'fcm_token': 'a' * 120})
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(PushDevice.objects.get(token='a' * 120).user, self.owner)
        self.assertNotIn('a' * 120, str(resp.data))

    def test_bad_device_token_is_rejected(self):
        self.auth()
        self.assertEqual(self.client.post('/api_root/push-device/',
                        {'fcm_token': 'oops'}).status_code, 400)

    def test_re_registration_transfers_device(self):
        self.auth()
        self.client.post('/api_root/push-device/', {'fcm_token': 'a' * 120})
        self.auth(self.other_token.key)
        response = self.client.post('/api_root/push-device/', {'fcm_token': 'a' * 120})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(PushDevice.objects.get(token='a' * 120).user, self.other)

    def test_other_user_cannot_unregister_my_device(self):
        PushDevice.objects.create(user=self.owner, token='a' * 120)
        self.auth(self.other_token.key)
        self.assertEqual(self.client.delete('/api_root/push-device/',
                         {'fcm_token': 'a' * 120}, format='json').status_code, 204)
        self.assertTrue(PushDevice.objects.filter(user=self.owner).exists())

    def test_owner_can_unregister_device(self):
        PushDevice.objects.create(user=self.owner, token='a' * 120)
        self.auth()
        self.assertEqual(self.client.delete('/api_root/push-device/',
                         {'fcm_token': 'a' * 120}, format='json').status_code, 204)
        self.assertFalse(PushDevice.objects.filter(user=self.owner).exists())

    @patch('blog.views.notify_person_event')
    def test_person_upload_triggers_f3(self, mocked_send):
        self.auth()
        response = self.client.post('/api_root/Post/', {
            'title': 'person_0332_20261206_030001', 'text': 'person', 'image': self.image(),
        }, format='multipart')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(mocked_send.call_count, 1)
        self.assertEqual(mocked_send.call_args.args[0].author, self.owner)

    @patch('blog.views.notify_person_event')
    def test_animal_upload_does_not_send_push(self, mocked_send):
        self.auth()
        response = self.client.post('/api_root/Post/', {
            'title': 'bird_0332_20261206_030001', 'text': 'bird', 'image': self.image(),
        }, format='multipart')
        self.assertEqual(response.status_code, 201)
        mocked_send.assert_not_called()

    def test_person_label_uses_class_boundary(self):
        post = Post(title='personal_notes', text='bird', author=self.owner)
        self.assertFalse(is_person_event(post))
        post.title = 'person_0332_20261206'
        self.assertTrue(is_person_event(post))

    def test_unconfigured_firebase_does_not_send(self):
        post = Post.objects.create(author=self.owner, title='person_0332', text='person')
        self.assertEqual(notify_person_event(post), 0)

    @patch('blog.push._firebase_app')
    def test_animal_does_not_initialize_firebase(self, firebase_mock):
        post = Post.objects.create(author=self.owner, title='bird_0332', text='bird')
        self.assertEqual(notify_person_event(post), 0)
        firebase_mock.assert_not_called()
