from typing import Any

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework.serializers import (
    CharField,
    EmailField,
    ModelSerializer,
    Serializer,
    ValidationError,
)

from apps.auths.models import User

EMAIL_MAX_LENGTH = User._meta.get_field("email").max_length

DUPLICATE_EMAIL_TEXT = "A user with this email already exists."
LOGIN_ERROR_TEXT = "Invalid email or password."


class UserSerializer(ModelSerializer):
    """Serialize user data for API responses."""

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name")


class RegisterSerializer(ModelSerializer):
    """Validate data used to register a user."""

    email = EmailField(required=True, max_length=EMAIL_MAX_LENGTH)
    password = CharField(
        required=True,
        write_only=True,
        trim_whitespace=False,
    )

    class Meta:
        model = User
        fields = ("email", "password", "first_name", "last_name")

    def validate_email(self, value: str) -> str:
        """Check email field."""
        email = value.strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(DUPLICATE_EMAIL_TEXT)

        return email

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Check all fields."""
        user = User(
            email=attrs["email"],
            first_name=attrs["first_name"],
            last_name=attrs["last_name"],
        )

        try:
            validate_password(attrs["password"], user=user)
        except DjangoValidationError as error:
            raise ValidationError({"password": error.messages}) from error

        return attrs

    def create(self, validated_data: dict[str, Any]) -> User:
        """Create a user with a hashed password."""
        try:
            with transaction.atomic():
                return User.objects.create_user(**validated_data)
        except IntegrityError:
            if User.objects.filter(
                email__iexact=validated_data["email"]
            ).exists():
                raise ValidationError(
                    {"email": [DUPLICATE_EMAIL_TEXT]}
                ) from None
            raise


class LoginSerializer(Serializer):
    """Validate data used to log in."""

    email = EmailField(required=True, max_length=EMAIL_MAX_LENGTH)
    password = CharField(
        required=True,
        write_only=True,
        trim_whitespace=False,
    )

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Check user credentials."""
        email = attrs["email"].strip().lower()
        password = attrs["password"]

        try:
            user = User.objects.get(email__iexact=email)
        except (User.DoesNotExist, User.MultipleObjectsReturned):
            raise ValidationError(LOGIN_ERROR_TEXT) from None

        if not user.is_active or not user.check_password(password):
            raise ValidationError(LOGIN_ERROR_TEXT)

        return {"user": user}


class ProfileUpdateSerializer(ModelSerializer):
    """Validate changes to the user's name."""

    class Meta:
        model = User
        fields = ("first_name", "last_name")