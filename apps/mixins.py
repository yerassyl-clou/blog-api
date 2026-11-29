from typing import Any

from rest_framework.request import Request as DRFRequest
from rest_framework.serializers import BaseSerializer


class SerializerValidationMixin:
    """Validation logic mixin."""
    def validate_data(
        self, 
        serializer_class: type[BaseSerializer],
        request: DRFRequest,
        **kwargs: Any,
    ) -> BaseSerializer:
        """Validate request data and return the serializer."""
        serializer = serializer_class(data=request.data, **kwargs)
        serializer.is_valid(raise_exception=True)
        return serializer