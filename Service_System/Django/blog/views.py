from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.shortcuts import get_object_or_404, render
from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from .models import Post
from .serializers import PostSerializer
from .push import notify_person_event, is_person_event
import logging

logger = logging.getLogger(__name__)


@login_required
def post_list(request):
    posts = Post.objects.filter(author=request.user)
    return render(request, 'blog/post_list.html', {'posts': posts})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def private_post_image(request, post_id):
    """Stream an image only to the authenticated owner of its detection record."""
    post = get_object_or_404(Post, pk=post_id, author=request.user)
    if not post.image:
        from django.http import Http404
        raise Http404('Image unavailable')
    suffix = post.image.name.rsplit('.', 1)[-1].lower()
    mime = 'image/png' if suffix == 'png' else 'image/jpeg'
    response = FileResponse(post.image.open('rb'), content_type=mime)
    response['Cache-Control'] = 'private, no-store'
    response['Vary'] = 'Authorization, Cookie'
    response['X-Content-Type-Options'] = 'nosniff'
    return response


class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    parser_classes = (MultiPartParser, FormParser, JSONParser)
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Post.objects.filter(author=self.request.user).select_related('author')

    def perform_create(self, serializer):
        post = serializer.save(author=self.request.user)
        if is_person_event(post):
            try:
                notify_person_event(post)
            except Exception as error:
                # FCM failure must never roll back an authenticated detection upload.
                logger.warning('F3 dispatch failed for event_id=%s (%s)',
                               post.pk, type(error).__name__)
