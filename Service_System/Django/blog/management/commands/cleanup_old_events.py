"""Preview or purge old My Room events and their stored photographs.

Preview is the default. Deletes require BOTH --apply and --confirm-delete.
The command operates on the database chosen by the Django settings module.
"""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from blog.models import Post


class Command(BaseCommand):
    help = "Preview/delete event records older than N days, including unshared image files."

    def add_arguments(self, parser):
        parser.add_argument(
            "--days", type=int, default=7,
            help="Only events strictly older than this many days (default: 7).",
        )
        parser.add_argument(
            "--username", type=str, default=None,
            help="Optional: restrict cleanup to one owner's username; otherwise all users.",
        )
        parser.add_argument(
            "--apply", action="store_true",
            help="Actually delete matching records and their unshared images.",
        )
        parser.add_argument(
            "--confirm-delete", action="store_true",
            help="Required in addition to --apply before deletion is permitted.",
        )

    def handle(self, *args, **options):
        days = options["days"]
        if days < 1:
            raise CommandError("--days must be 1 or greater.")

        apply = options["apply"]
        confirm = options["confirm_delete"]
        if apply != confirm:
            raise CommandError(
                "Deletion requires both --apply and --confirm-delete. "
                "Omit both to preview safely."
            )

        cutoff = timezone.now() - timedelta(days=days)
        candidates = Post.objects.filter(created_date__lt=cutoff)
        username = options["username"]
        if username:
            if not get_user_model().objects.filter(username=username).exists():
                raise CommandError(f"Unknown username: {username}")
            candidates = candidates.filter(author__username=username)

        # Model Meta.ordering is newest first. Fixed order makes report reproducible.
        candidates = candidates.order_by("created_date", "pk")
        total = candidates.count()
        self.stdout.write("My Room retention audit")
        self.stdout.write(f"Mode: {'DELETE' if apply else 'DRY RUN (NO CHANGES)'}")
        self.stdout.write(f"Retention days: {days}")
        self.stdout.write(f"Cutoff UTC: {cutoff.isoformat()}")
        self.stdout.write(f"Owner scope: {username or 'ALL USERS'}")
        self.stdout.write(f"Expired events: {total}")

        bytes_total = 0
        missing = 0
        for post in candidates.iterator():
            if post.image:
                try:
                    bytes_total += post.image.size
                except (OSError, FileNotFoundError):
                    missing += 1
        self.stdout.write(f"Referenced image MB: {bytes_total / (1024 * 1024):.3f}")
        if missing:
            self.stdout.write(f"Missing/inaccessible images: {missing}")

        if not apply:
            self.stdout.write("Nothing was deleted. To delete, add BOTH --apply --confirm-delete.")
            return

        removed = 0
        deleted_files = 0
        kept_shared = 0
        file_errors = 0
        # Exclude queryset reuse after DB mutations by iterating stable PK list.
        target_ids = list(candidates.values_list("pk", flat=True))
        for pk in target_ids:
            try:
                with transaction.atomic():
                    post = Post.objects.select_for_update().get(pk=pk)
                    # Recheck eligibility after starting transaction.
                    if post.created_date >= cutoff:
                        continue
                    if username and post.author.username != username:
                        continue
                    name = post.image.name if post.image else ""
                    storage = post.image.storage if name else None
                    post.delete()
                    # If other posts refer to the same media path, preserve it.
                    shared = bool(name) and Post.objects.filter(image=name).exists()
                removed += 1
                if not name:
                    continue
                if shared:
                    kept_shared += 1
                    continue
                try:
                    # Storage API checks MEDIA_ROOT for FileSystemStorage.
                    if storage.exists(name):
                        storage.delete(name)
                        deleted_files += 1
                except (OSError, IOError, ValueError) as exc:
                    file_errors += 1
                    self.stderr.write(
                        f"File cleanup failed for event {pk}: {type(exc).__name__}. "
                        "Check storage for orphan files."
                    )
            except Post.DoesNotExist:
                continue

        self.stdout.write(f"Removed event records: {removed}")
        self.stdout.write(f"Deleted unshared image files: {deleted_files}")
        self.stdout.write(f"Preserved shared image files: {kept_shared}")
        self.stdout.write(f"File deletion failures: {file_errors}")
        if file_errors:
            raise CommandError("Some image files remain. Review the reported errors.")
