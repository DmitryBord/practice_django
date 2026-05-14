from django.urls import path
from .views import (
    VideoViewSet,
    LikesViewSet,
    VideoMetricsGroupByViewSet,
    VideoMetricsSubqueryViewSet,
)

app_name = "videos"


urlpatterns = [
    path("ids/", VideoViewSet.as_view({"get": "ids"})),
    path("", VideoViewSet.as_view({"get": "list"})),
    path("<int:pk>/", VideoViewSet.as_view({"get": "retrieve"})),
    path(
        "<int:pk>/likes/", LikesViewSet.as_view({"post": "create", "delete": "destroy"})
    ),
    path("statistics-group-by/", VideoMetricsGroupByViewSet.as_view({"get": "list"})),
    path("statistics-subquery/", VideoMetricsSubqueryViewSet.as_view({"get": "list"})),
]
