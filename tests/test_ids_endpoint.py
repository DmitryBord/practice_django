import pytest
from rest_framework import status


@pytest.mark.django_db
class TestVideoIdsAPIView:

    def test_staff_user_can_get_ids(self, api_client, staff_user, published_video):
        api_client.force_authenticate(user=staff_user)

        response = api_client.get("/v1/videos/ids/")

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["id"] == published_video.id

    def test_non_staff_user_cannot_get_ids(self, api_client, user):
        api_client.force_authenticate(user=user)

        response = api_client.get("/v1/videos/ids/")

        assert response.status_code == status.HTTP_403_FORBIDDEN
