from django.urls import reverse
from rest_framework import serializers
from .models import Post


class PostSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(read_only=True)
    created_date = serializers.DateTimeField(read_only=True)
    published_date = serializers.DateTimeField(read_only=True)
    image_url = serializers.SerializerMethodField()

    def get_image_url(self, post):
        path = reverse('private_post_image', kwargs={'post_id': post.pk})
        request = self.context.get('request')
        return request.build_absolute_uri(path) if request is not None else path

    class Meta:
        model = Post
        fields = [
            'id', 'author', 'title', 'text', 'created_date',
            'published_date', 'image', 'image_url',
        ]
        read_only_fields = ['id', 'author', 'created_date', 'published_date', 'image_url']
