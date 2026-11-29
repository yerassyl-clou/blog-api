from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.status import (
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_400_BAD_REQUEST,
)
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.auths.models import User
from apps.auths.serializers import (
    LOGIN_ERROR_TEXT,
    LoginSerializer,
    ProfileUpdateSerializer,
    RegisterSerializer,
    UserSerializer,
)
from apps.mixins import SerializerValidationMixin

ACCESS_TOKEN_HEADER = "X-Access-Token"
REFRESH_TOKEN_HEADER = "X-Refresh-Token"


class UserViewSet(SerializerValidationMixin, ViewSet):
    """Custom user viewset."""

    @action(
    detail=False,
    methods=("post",),
    permission_classes=(AllowAny,),
    )
    def register(

        self,
        request: DRFRequest
    ) -> DRFResponse:
        """Handle user registration."""
        serializer: RegisterSerializer = self.validate_data(RegisterSerializer, request)
        user: User = serializer.save()

        return DRFResponse(UserSerializer(user).data, status=HTTP_201_CREATED)

    @action(
    detail=False,
    methods=("post",),
    permission_classes=(AllowAny,),
    )
    def login(
        self,
        request: DRFRequest
    ) -> DRFResponse:
        """Handle user login."""
        try:
            serializer = self.validate_data(LoginSerializer, request)
        except ValidationError:
            return DRFResponse(
                {"detail": LOGIN_ERROR_TEXT},
                status=HTTP_400_BAD_REQUEST,
    )
        user = serializer.validated_data.pop("user")
        refresh: RefreshToken = RefreshToken.for_user(user)
        access: str = str(refresh.access_token)

        return DRFResponse(
            UserSerializer(user).data,
            headers ={
                ACCESS_TOKEN_HEADER: str(access),
                REFRESH_TOKEN_HEADER: str(refresh),
            },
            status=HTTP_200_OK
        )

    @action(detail=False, methods=("get", "patch"))
    def me(
        self,
        request: DRFRequest
    ) -> DRFResponse:
        """Return or update the current user's profile."""
        user = request.user
        if request.method == "PATCH":
            serializer = self.validate_data(
            ProfileUpdateSerializer,
            request,
            instance=user,
            partial=True,
        )
            user = serializer.save()
        return DRFResponse(UserSerializer(user).data, status=HTTP_200_OK)


class HeaderTokenRefreshView(TokenRefreshView):
    """Return a refreshed access token in a header."""

    permission_classes = (AllowAny,)

    def post(
        self,
        request: DRFRequest,
    ) -> DRFResponse:
        """Move the access token from the body to the header."""
        response = super().post(request)
        response[ACCESS_TOKEN_HEADER] = response.data.pop("access")

        return response