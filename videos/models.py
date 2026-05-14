from django.db import models
from django.conf import settings


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_published=Video.Status.PUBLISHED)


class Video(models.Model):
    objects = models.Manager()
    published = PublishedManager()

    class Status(models.IntegerChoices):
        DRAFT = 0, "Черновик"
        PUBLISHED = 1, "Опубликовано"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="videos"
    )
    is_published = models.IntegerField(choices=Status.choices, default=Status.PUBLISHED)
    name = models.CharField(max_length=255)
    total_likes = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    user_liked = models.ManyToManyField(
        settings.AUTH_USER_MODEL, through="Like", related_name="liked_videos"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "name"], name="unique_owner_name_video"
            )
        ]
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Like(models.Model):
    video = models.ForeignKey("Video", on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "video"], name="unique_user_video_like"
            )
        ]

    def __str__(self):
        return f"title: {self.video.name} liked_by: {self.user.username}"


class VideoFile(models.Model):
    class Quality(models.IntegerChoices):
        HD = 0, "HD"
        FHD = 1, "FULL_HD"
        UHD = 2, "ULTRA_HD"

    video = models.ForeignKey("Video", on_delete=models.CASCADE, related_name="files")
    file = models.FileField(upload_to="videos/", blank=True, null=True)
    quality = models.IntegerField(choices=Quality.choices, default=Quality.FHD)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["video", "quality"], name="unique_video_quality_file"
            )
        ]

    def __str__(self):
        return f"title: {self.video.name} quality: {self.get_quality_display()}"
