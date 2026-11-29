from django.db.models import Q, QuerySet
from django.shortcuts import get_object_or_404
from rest_framework.request import Request as DRFRequest

from apps.blog.models import Post


class PostLookupMixin:
    """Provide shared post lookup functionality."""

    def get_post(
        self,
        request: DRFRequest,
        pk: str,
        posts: QuerySet[Post],
        *,
        published_only: bool = False,
    ) -> Post:
        """Return a visible post or raise a 404 error."""
        visible = Q(status=Post.StatusType.PUBLISHED)

        if not published_only and request.user.is_authenticated:
            visible |= Q(author_id=request.user.pk)

        return get_object_or_404(posts.filter(visible), pk=pk)

    def get_post_for_change(
        self,
        request: DRFRequest,
        pk: str,
    ) -> Post:
        """Retrieve a visible post and check modification permissions."""
        post = self.get_post(request, pk, Post.objects.all())
        self.check_object_permissions(request, post)

        return post