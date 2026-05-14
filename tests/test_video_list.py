import pytest
from rest_framework import status

from videos.models import Video


@pytest.mark.django_db
class TestVideoListAPIView:

    def test_anonymous_user_sees_only_published_videos(
        self, api_client, published_video, unpublished_video
    ):
        response = api_client.get("/v1/videos/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1
        assert response.data["results"][0]["name"] == published_video.name

    def test_authenticated_user_sees_published_and_own_unpublished(
        self, api_client, user, published_video, unpublished_video
    ):
        api_client.force_authenticate(user=user)

        response = api_client.get("/v1/videos/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 2

    def test_authenticated_user_does_not_see_drafts(
        self, api_client, second_user, published_video, unpublished_video
    ):
        api_client.force_authenticate(user=second_user)

        response = api_client.get("/v1/videos/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1

    def test_staff_user_sees_all_videos(
        self, api_client, staff_user, published_video, unpublished_video
    ):
        api_client.force_authenticate(user=staff_user)

        response = api_client.get("/v1/videos/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 2
