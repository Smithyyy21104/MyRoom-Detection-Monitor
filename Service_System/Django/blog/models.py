from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core.validators import FileExtensionValidator

class Post(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    text = models.TextField(blank=True)
    created_date = models.DateTimeField(default=timezone.now)
    published_date = models.DateTimeField(default=timezone.now)
    image = models.ImageField(
        upload_to='blog_image/%Y/%m/%d/',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png'])],
    )

    class Meta:
        ordering = ['-created_date', '-pk']

    def __str__(self):
        return self.title


class PushDevice(models.Model):
    """One user's registered Android FCM installation (never exposed by read APIs)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='myroom_push_devices')
    token = models.CharField(max_length=2048, unique=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'PushDevice user_id={self.user_id}, id={self.pk}'
