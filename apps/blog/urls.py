from django.urls import include, path
from rest_framework.routers import SimpleRouter

from apps.blog.views import CategoryViewSet, PostViewSet, TagViewSet

router = SimpleRouter(trailing_slash=False)
router.register(
    prefix="categories", 
    viewset=CategoryViewSet, 
    basename="category"
)

router.register(
    prefix="tags", 
    viewset=TagViewSet, 
    basename="tag"
)

router.register(
    prefix="posts", 
    viewset=PostViewSet, 
    basename="post"
)

urlpatterns = [
    path("", include(router.urls)),
]