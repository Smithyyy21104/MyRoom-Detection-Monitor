from io import BytesIO
from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient
import tempfile

class PostAPITests(TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.media_settings = override_settings(MEDIA_ROOT=self.temp_dir.name)
        self.media_settings.enable()
        self.addCleanup(self.media_settings.disable)
        self.addCleanup(self.temp_dir.cleanup)
        self.user = get_user_model().objects.create_user('edgeuser', password='test-pass-not-secret')
        self.token = Token.objects.create(user=self.user)
        self.client = APIClient()

    def image_upload(self):
        out = BytesIO()
        Image.new('RGB', (4, 4), color='white').save(out, 'JPEG')
        return SimpleUploadedFile('test.jpg', out.getvalue(), content_type='image/jpeg')

    def test_unauthenticated_get_is_rejected(self):
        response = self.client.get('/api_root/Post/')
        self.assertEqual(response.status_code, 401)

    def test_authenticated_upload_and_get(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        response = self.client.post('/api_root/Post/', {
            'title': 'person_1234', 'text': 'Class appearance', 'image': self.image_upload()
        }, format='multipart')
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.data['author'], self.user.id)
        listing = self.client.get('/api_root/Post/')
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(len(listing.data), 1)
        self.assertEqual(listing.data[0]['title'], 'person_1234')
        self.assertIn('/media/blog_image/', listing.data[0]['image'])

    def test_image_is_required(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        response = self.client.post('/api_root/Post/', {'title': 'noimage'}, format='multipart')
        self.assertEqual(response.status_code, 400)
