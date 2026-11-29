from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from apps.blog.models import Comment


@shared_task(name="send_new_comment_email")
def send_new_comment_email(comment_id: int) -> None:
    """Send email about now comments."""
    comment = (
        Comment.objects.select_related("author", "post__author")
        .filter(pk=comment_id)
        .first()
    )

    if comment is None:
        return

    author = comment.author
    post = comment.post
    message = f"From: {author.first_name} {author.last_name}\nComment: {comment.body}\n"

    send_mail(
        subject=f'New comment on "{post.title}"',
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[post.author.email],
    )
