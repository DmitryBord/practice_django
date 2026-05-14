from rest_framework import serializers
from .models import Video, VideoFile, Like
from django.contrib.auth import get_user_model


class VideoFileSerializer(serializers.ModelSerializer):
    quality = serializers.CharField(source="get_quality_display", read_only=True)

    class Meta:
        model = VideoFile
        fields = ["id", "file", "quality"]


class VideoIdSerializer(serializers.Serializer):
    id = serializers.IntegerField()


class VideoSerializer(serializers.ModelSerializer):
    files = VideoFileSerializer(many=True, read_only=True)
    owner = serializers.SlugRelatedField(slug_field="username", read_only=True)

    class Meta:
        model = Video
        fields = ["owner", "name", "total_likes", "files", "created_at"]
        read_only_fields = ["created_at"]


class LikeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Like
        fields = ["video", "user"]


class UserMetricSerializer(serializers.ModelSerializer):
    sum_likes = serializers.IntegerField(read_only=True)

    class Meta:
        model = get_user_model()
        fields = ["username", "sum_likes"]
        order_by = ["sum_likes"]
