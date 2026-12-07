from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import PostViewSet, post_list

router = DefaultRouter()
router.register(r'Post', PostViewSet, basename='post')
urlpatterns = [
    path('', post_list, name='post_list'),
    path('api_root/', include(router.urls)),
]
