from celery import shared_task
from .models import Video
from django.db import transaction


@shared_task()
def count_likes(video_id: int) -> None:
    # TODO: обработать исключение
    try:
        with transaction.atomic():
            video = Video.objects.select_for_update().get(pk=video_id)
            total_likes = video.user_liked.count()
            # video_with_total = Video.objects.filter(pk=video_id).aggregate(total=Count("user_liked"))
            video.total_likes = total_likes
            video.save(update_fields=["total_likes"])
    except Video.DoesNotExist:
        pass
