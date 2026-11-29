from django.urls import include, path
from rest_framework.routers import SimpleRouter

from apps.auths.views import HeaderTokenRefreshView, UserViewSet

router = SimpleRouter(trailing_slash=False)
router.register(
    prefix="users", 
    viewset=UserViewSet, 
    basename="customuser",
)

urlpatterns = [
    path("token/refresh", HeaderTokenRefreshView.as_view(), name="token-refresh",),
    path("", include(router.urls)),
]