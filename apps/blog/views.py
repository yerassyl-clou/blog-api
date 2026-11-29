from typing import Any

from django.core.cache import cache
from django.db.models import Count, QuerySet
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import (
    AllowAny,
    BasePermission,
    IsAuthenticated,
)
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.serializers import BaseSerializer
from rest_framework.status import HTTP_200_OK, HTTP_201_CREATED, HTTP_204_NO_CONTENT
from rest_framework.viewsets import ViewSet

from apps.blog.mixins import PostLookupMixin
from apps.blog.models import Category, Comment, Post, Tag
from apps.blog.permissions import CanModifyPost
from apps.blog.serializers import (
    CategorySerializer,
    CommentSerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
    TagSerializer,
)
from apps.blog.tasks import send_new_comment_email
from apps.mixins import SerializerValidationMixin

POSTS_PER_PAGE = 10

CATEGORY_CACHE_KEY = "categories"
TAG_CACHE_KEY = "tags"

TAXONOMY_CACHE_TIMEOUT = 60 * 10



class TaxonomyListMixin:
    """Provide shared list functionality."""
    queryset: QuerySet
    serializer_class: type[BaseSerializer]
    cache_key:str

    def list(
        self,
        request: DRFRequest,
    ) -> DRFResponse:
        """Return sorted objects, sorted by name."""
        data = cache.get(self.cache_key)
        if data is None:
            queryset = self.queryset.order_by("name")
            data = list(self.serializer_class(queryset, many=True).data)
            cache.set(self.cache_key, data, timeout=TAXONOMY_CACHE_TIMEOUT)

        return DRFResponse(data=data, status=HTTP_200_OK)


class CategoryViewSet(TaxonomyListMixin, ViewSet):
    """Provide a public list of categories."""
    permission_classes = (AllowAny,)
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    cache_key = CATEGORY_CACHE_KEY

class TagViewSet(TaxonomyListMixin, ViewSet):
    """Provide a public list of tags."""
    permission_classes = (AllowAny,)
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    cache_key = TAG_CACHE_KEY

class PostPagonation(PageNumberPagination):
    """Pages by number."""

    page_size = POSTS_PER_PAGE


class PostViewSet(PostLookupMixin, SerializerValidationMixin, ViewSet):
    """Handle post api enpoints."""

    lookup_value_regex = r"[0-9]{1,19}"

    def get_permissions(self) -> list[BasePermission]:
        """Return permission based on action."""
        if self.action in {"list", "retrieve"}:
            return [AllowAny()]

        if self.action in {"partial_update", "destroy"}:
            return [IsAuthenticated(), CanModifyPost()]

        if self.action == "comments" and self.request.method in {
            "GET",
            "HEAD",
            "OPTIONS",
        }:
            return [AllowAny()]

        return super().get_permissions()

    def read_queryset(self) -> QuerySet[Post]:
        """Return posts eith relatred objects and comments count."""
        return (
        Post.objects.select_related("author", "category")
        .prefetch_related("tags")
        .annotate(comments_count=Count("comment"))
    )

    def list(
        self,
        request: DRFRequest,
    ) -> DRFResponse:
        """Return paginated list of published posts."""
        posts = self.read_queryset().filter(status=Post.StatusType.PUBLISHED)
        category = request.query_params.get("category")

        if category is not None:
            posts = posts.filter(category__slug=category)
        posts =posts.order_by("-created_at", "-pk")
        paginator = PostPagonation()
        page = paginator.paginate_queryset(posts, request, view=self)

        return paginator.get_paginated_response(
            PostListSerializer(page, many=True).data
        )

    def retrieve(
        self,
        request: DRFRequest,
        pk: str,
    ) -> DRFResponse:
        """Return a single visible post."""

        post = self.get_post(request, pk, self.read_queryset())

        return DRFResponse(PostDetailSerializer(post).data)

    def _post_data(
        self,
        pk: int,
    ) -> dict[str, Any]:
        """Retrieve a post by pk and serialize details."""
        post = self.read_queryset().get(pk=pk)

        return PostDetailSerializer(post).data

    def create(
        self,
        request: DRFRequest,
    ) -> DRFResponse:
        """New post creation."""
        serializer = self.validate_data(PostWriteSerializer, request)
        post = serializer.save(author=request.user)

        return DRFResponse(self._post_data(post.pk), status=HTTP_201_CREATED)

    def partial_update(
        self,
        request: DRFRequest,
        pk:str,
    ) -> DRFResponse:
        """Partially update existing post."""
        post = self.get_post_for_change(request, pk)
        serializer = self.validate_data(
            PostWriteSerializer,
            request,
            instance=post,
            partial=True
        )

        post = serializer.save()

        return DRFResponse(self._post_data(post.pk))

    def destroy (
        self,
        request: DRFRequest,
        pk:str,
    ) -> DRFResponse:
        """Delete post and return empty response."""

        post = self.get_post_for_change(request, pk)
        post.delete()

        return DRFResponse(status=HTTP_204_NO_CONTENT)

    @action(detail=True, methods=("get", "post"), url_path="comments")
    def comments(
        self,
        request: DRFRequest,
        pk:str,
    ) -> DRFResponse:
        """List or ceate comments on a published post."""

        post = self.get_post(
            request,
            pk,
            Post.objects.all(),
            published_only=True
        )

        if request.method in {"GET", "HEAD"}:

            comments = (
                Comment.objects.filter(post=post)
                .select_related("author")
                .order_by("created_at", "pk")
            )

            return DRFResponse(CommentSerializer(comments, many=True).data)

        serializer = self.validate_data(CommentSerializer, request)
        comment = serializer.save(post=post, author=request.user)

        if comment.author_id != post.author_id:
            send_new_comment_email.delay(comment.pk)

        return DRFResponse(serializer.data, status=HTTP_201_CREATED)