import pytest
from rest_framework import status

from videos.models import Video


@pytest.mark.django_db
class TestStatisticsAPIView:

    def test_group_by_statistics_endpoint(self, api_client, staff_user, user):
        Video.objects.create(
            owner=user, name="video 1", total_likes=10, is_published=True
        )

        Video.objects.create(
            owner=user, name="video 2", total_likes=5, is_published=True
        )

        api_client.force_authenticate(user=staff_user)

        response = api_client.get("/v1/videos/statistics-group-by/")

        assert response.status_code == status.HTTP_200_OK

        user_row = next(
            item
            for item in response.data["results"]
            if item["username"] == user.username
        )

        assert user_row["sum_likes"] == 15

    def test_subquery_statistics_endpoint(self, api_client, staff_user, user):
        Video.objects.create(
            owner=user, name="video 1", total_likes=7, is_published=True
        )

        Video.objects.create(
            owner=user, name="video 2", total_likes=8, is_published=True
        )

        api_client.force_authenticate(user=staff_user)

        response = api_client.get("/v1/videos/statistics-subquery/")

        assert response.status_code == status.HTTP_200_OK

        user_row = next(
            item
            for item in response.data["results"]
            if item["username"] == user.username
        )

        assert user_row["sum_likes"] == 15

    def test_non_staff_user_cannot_access_statistics(self, api_client, user):
        api_client.force_authenticate(user=user)

        response = api_client.get("/v1/videos/statistics-group-by/")

        assert response.status_code == status.HTTP_403_FORBIDDEN
