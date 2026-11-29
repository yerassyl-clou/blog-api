from datetime import timedelta

from decouple import config

SECRET_KEY = config('BLOG-SECRET_KEY', cast=str)

REDIS_URL = config('BLOG_REDIS_URL')

ENV_ID = config("BLOG_ENV_ID", cast=str)

ACCESS_TOKENS_MINUTES = 15
REFRESH_TOKEN_DAYS = 1

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),

    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=ACCESS_TOKENS_MINUTES),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=REFRESH_TOKEN_DAYS),
    "AUTH_HEADER_TYPES": ("Bearer",),
}