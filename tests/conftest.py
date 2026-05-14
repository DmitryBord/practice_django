from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from videos.models import Video, VideoFile, Like
import pytest

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(username="user", password="testpass123")


@pytest.fixture
def second_user(db):
    return User.objects.create_user(username="second_user", password="testpass123")


@pytest.fixture
def staff_user(db):
    return User.objects.create_user(
        username="admin", password="adminpass123", is_staff=True
    )


@pytest.fixture
def published_video(user):
    return Video.objects.create(
        owner=user, name="Published video", is_published=True, total_likes=0
    )


@pytest.fixture
def unpublished_video(user):
    return Video.objects.create(
        owner=user, name="Draft video", is_published=False, total_likes=0
    )


@pytest.fixture
def video_file(published_video):
    return VideoFile.objects.create(
        video=published_video, quality=VideoFile.Quality.FHD
    )
