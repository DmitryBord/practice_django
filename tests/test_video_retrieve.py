import pytest
from rest_framework import status


@pytest.mark.django_db
class TestVideoRetrieveAPIView:

    def test_anonymous_user_can_open_published_video(self, api_client, published_video):
        response = api_client.get(f"/v1/videos/{published_video.id}/")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == published_video.name

    def test_anonymous_user_cannot_open_unpublished_video(
        self, api_client, unpublished_video
    ):
        response = api_client.get(f"/v1/videos/{unpublished_video.id}/")

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_owner_can_open_unpublished_video(
        self, api_client, user, unpublished_video
    ):
        api_client.force_authenticate(user=user)

        response = api_client.get(f"/v1/videos/{unpublished_video.id}/")

        assert response.status_code == status.HTTP_200_OK

    def test_non_owner_cannot_open_unpublished_video(
        self, api_client, second_user, unpublished_video
    ):
        api_client.force_authenticate(user=second_user)

        response = api_client.get(f"/v1/videos/{unpublished_video.id}/")

        assert response.status_code == status.HTTP_404_NOT_FOUND
