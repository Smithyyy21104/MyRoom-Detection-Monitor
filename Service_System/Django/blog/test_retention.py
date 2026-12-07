"""Extra automated tests for the My Room F1 retention command."""
from datetime import timedelta
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.utils import timezone

from blog.models import Post


# Minimal byte payload: the storage command never decodes image files.
JPEG_CONTENT = b"\xff\xd8\xff\xd9"


class CleanupOldEventsTests(TestCase):
    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        media_override = override_settings(MEDIA_ROOT=self.temp_dir.name)
        media_override.enable()
        self.addCleanup(media_override.disable)
        self.user = get_user_model().objects.create_user('retention_user', password='test-password')
        self.other_user = get_user_model().objects.create_user('other_retention_user', password='test-password')

    def make_post(self, *, age_days, owner=None):
        post = Post.objects.create(
            author=owner or self.user,
            title="test_event",
            created_date=timezone.now() - timedelta(days=age_days),
        )
        post.image.save(f"retention_{post.pk}.jpg", ContentFile(JPEG_CONTENT), save=True)
        return post

    def run_command(self, *args, **kwargs):
        stdout = StringIO()
        call_command('cleanup_old_events', *args, stdout=stdout, **kwargs)
        return stdout.getvalue()

    def test_dry_run_preserves_old_post_and_photo(self):
        old = self.make_post(age_days=9)
        name = old.image.name
        output = self.run_command(days=7)
        self.assertIn('DRY RUN', output)
        self.assertIn('Expired events: 1', output)
        self.assertTrue(Post.objects.filter(pk=old.pk).exists())
        self.assertTrue(old.image.storage.exists(name))

    def test_apply_deletes_old_post_and_file_but_keeps_recent(self):
        old = self.make_post(age_days=10)
        recent = self.make_post(age_days=2)
        old_name, recent_name = old.image.name, recent.image.name
        output = self.run_command(days=7, apply=True, confirm_delete=True)
        self.assertIn('Removed event records: 1', output)
        self.assertFalse(Post.objects.filter(pk=old.pk).exists())
        self.assertFalse(old.image.storage.exists(old_name))
        self.assertTrue(Post.objects.filter(pk=recent.pk).exists())
        self.assertTrue(recent.image.storage.exists(recent_name))

    def test_default_retention_is_seven_days(self):
        old = self.make_post(age_days=8)
        recent = self.make_post(age_days=3)
        output = self.run_command()
        self.assertIn('Retention days: 7', output)
        self.assertIn('Expired events: 1', output)
        self.assertTrue(Post.objects.filter(pk=old.pk).exists())
        self.assertTrue(Post.objects.filter(pk=recent.pk).exists())

    def test_no_matches_no_deletions(self):
        self.make_post(age_days=1)
        output = self.run_command(days=7, apply=True, confirm_delete=True)
        self.assertIn('Expired events: 0', output)
        self.assertIn('Removed event records: 0', output)
        self.assertEqual(Post.objects.count(), 1)

    def test_single_delete_flag_is_rejected(self):
        old = self.make_post(age_days=10)
        with self.assertRaises(CommandError):
            self.run_command(days=7, apply=True)
        with self.assertRaises(CommandError):
            self.run_command(days=7, confirm_delete=True)
        self.assertTrue(Post.objects.filter(pk=old.pk).exists())

    def test_invalid_day_count_is_rejected(self):
        with self.assertRaises(CommandError):
            self.run_command(days=0)

    def test_username_scope(self):
        selected = self.make_post(age_days=10)
        other = self.make_post(age_days=10, owner=self.other_user)
        output = self.run_command(
            days=7, username=self.user.username, apply=True, confirm_delete=True
        )
        self.assertIn('Removed event records: 1', output)
        self.assertFalse(Post.objects.filter(pk=selected.pk).exists())
        self.assertTrue(Post.objects.filter(pk=other.pk).exists())

    def test_shared_image_file_is_preserved(self):
        old = self.make_post(age_days=12)
        recent = Post.objects.create(
            author=self.user,
            title='recent event with same file path',
            image=old.image.name,
            created_date=timezone.now() - timedelta(days=1),
        )
        name = old.image.name
        output = self.run_command(days=7, apply=True, confirm_delete=True)
        self.assertIn('Preserved shared image files: 1', output)
        self.assertTrue(Post.objects.filter(pk=recent.pk).exists())
        self.assertTrue(old.image.storage.exists(name))
