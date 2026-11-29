from rest_framework.permissions import BasePermission
from rest_framework.request import Request as DRFRequest
from rest_framework.viewsets import ViewSet

from apps.blog.models import Post


class CanModifyPost(BasePermission):
    """Allows authors to modify posts and staff to delete posts."""

    def has_object_permission(
        self, 
        request: DRFRequest,
        view: ViewSet,
        obj: Post,
    ) -> bool:
        """Check if user can modify the post."""
        return request.user.pk == obj.author_id or view.action == "destroy" and request.user.is_staff

