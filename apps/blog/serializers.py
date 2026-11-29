from typing import Any

from django.db import IntegrityError, transaction
from django.utils.text import slugify
from rest_framework.serializers import (
    IntegerField,
    ModelSerializer,
    PrimaryKeyRelatedField,
)

from apps.auths.models import User
from apps.blog.models import Category, Comment, Post, Tag

FIRST_SLUG_SUFFIX = 2
POST_SLUG_MAXLENGTH = Post._meta.get_field("slug").max_length


class CategorySerializer(ModelSerializer):
    """Serialize category data for API responses."""
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class TagSerializer(ModelSerializer):
    """Serialize tag data for API responses."""
    class Meta:
        model = Tag
        fields = ("id", "name", "slug")

class AuthorSerializer(ModelSerializer):
    """Serialize authors data for API responses."""
    class Meta:
        model = User
        fields = ("id", "first_name", "last_name")

class PostListSerializer(ModelSerializer):
    """Serialize posts data for API responses."""
    author = AuthorSerializer(read_only = True)
    category = CategorySerializer(read_only = True)
    tags = TagSerializer(many=True, read_only = True)
    comments_count = IntegerField(read_only = True)

    class Meta:
        model = Post
        fields = (
            "id", 
            "title", 
            "slug",
            "author",
            "category",
            "tags",
            "created_at",
            "comments_count"
        )

class PostDetailSerializer(PostListSerializer):
    """Serialize post detail data for API responses."""
    class Meta(PostListSerializer.Meta):
        fields = PostListSerializer.Meta.fields + ("body", "updated_at")


class PostWriteSerializer(ModelSerializer):
    """Validate and serialize data used to create or update posts."""
    category = PrimaryKeyRelatedField(
        queryset = Category.objects.all(),
        pk_field = IntegerField(min_value=1),
        allow_null=True,
        required=False,
    )

    tags = PrimaryKeyRelatedField(
        queryset = Tag.objects.all(),
        pk_field = IntegerField(min_value=1),
        many=True,
        required=False,
    )

    class Meta:
        model = Post
        fields = ("title", "body", "category", "tags", "status")

    def create(
        self,
        validated_data: dict[str, Any]    
    ) -> Post:
        """Create post with unique sug and assign its tags."""

        tags = validated_data.pop("tags", [])
        base = slugify(validated_data["title"]) or "post"
        candidate = base[:POST_SLUG_MAXLENGTH]
        suffix_number = FIRST_SLUG_SUFFIX

        while True:
            try:
                with transaction.atomic():
                    post=Post.objects.create(slug=candidate, **validated_data)
                    post.tags.set(tags)

                    return post
            except IntegrityError:
                if not Post.objects.filter(slug=candidate).exists():
                    raise

            suffix = f"-{suffix_number}"
            candidate = f"{base[:POST_SLUG_MAXLENGTH  - len(suffix)]}{suffix}"

            suffix_number += 1

    @transaction.atomic
    def update(
        self, 
        instance: Post, 
        validated_data: dict[str, Any],
    ) -> Post:
        """Update post and related fields"""
        return super().update(instance, validated_data)

class CommentSerializer(ModelSerializer):
    """Serialize comments data for API responses."""
    author = AuthorSerializer(read_only = True)

    class Meta:
        model = Comment
        fields = ("id", "author", "body", "created_at")