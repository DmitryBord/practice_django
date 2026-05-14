import pytest
from rest_framework import status

from videos.models import Like


@pytest.mark.django_db
class TestLikesAPIView:

    def test_authenticated_user_can_like_video(self, api_client, user, published_video):
        api_client.force_authenticate(user=user)

        response = api_client.post(f"/v1/videos/{published_video.id}/likes/")

        assert response.status_code == status.HTTP_201_CREATED

        assert Like.objects.filter(user=user, video=published_video).exists()

    def test_anonymous_user_cannot_like_video(self, api_client, published_video):
        response = api_client.post(f"/v1/videos/{published_video.id}/likes/")

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_user_cannot_like_video_twice(self, api_client, user, published_video):
        api_client.force_authenticate(user=user)

        api_client.post(f"/v1/videos/{published_video.id}/likes/")
        api_client.post(f"/v1/videos/{published_video.id}/likes/")

        assert Like.objects.filter(user=user, video=published_video).count() == 1

    def test_user_can_remove_like(self, api_client, user, published_video):
        Like.objects.create(user=user, video=published_video)

        api_client.force_authenticate(user=user)

        response = api_client.delete(f"/v1/videos/{published_video.id}/likes/")

        assert response.status_code == status.HTTP_200_OK

        assert not Like.objects.filter(user=user, video=published_video).exists()

    def test_user_cannot_like_unpublished_video(
        self, api_client, user, unpublished_video
    ):
        api_client.force_authenticate(user=user)

        response = api_client.post(f"/v1/videos/{unpublished_video.id}/likes/")

        assert response.status_code == status.HTTP_404_NOT_FOUND
