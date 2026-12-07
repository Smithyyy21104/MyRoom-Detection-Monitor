from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import PostViewSet, post_list, private_post_image
from .push_api import push_device

router = DefaultRouter()
router.register(r'Post', PostViewSet, basename='post')

urlpatterns = [
    path('', post_list, name='post_list'),
    path('api_root/Post/<int:post_id>/image/', private_post_image, name='private_post_image'),
    path('api_root/push-device/', push_device, name='myroom_push_device'),
    path('api_root/', include(router.urls)),
]
