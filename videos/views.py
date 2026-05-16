from django.db.models import Q, Value, Sum, OuterRef, Subquery, Prefetch
from django.db.models.functions import Coalesce
from django.contrib.auth import get_user_model
from rest_framework.viewsets import ReadOnlyModelViewSet, GenericViewSet
from rest_framework.mixins import DestroyModelMixin, CreateModelMixin
from rest_framework.decorators import action
from rest_framework.permissions import (
    IsAuthenticatedOrReadOnly,
    IsAuthenticated,
    IsAdminUser,
)
from rest_framework.response import Response
from rest_framework.generics import get_object_or_404
from rest_framework.exceptions import PermissionDenied
from rest_framework import status
from .models import Video, Like
from .serializers import (
    VideoSerializer,
    LikeSerializer,
    VideoIdSerializer,
    UserMetricSerializer,
)
from .tasks import count_likes
from .paginations import VideoPagination


class LikesViewSet(DestroyModelMixin, CreateModelMixin, GenericViewSet):
    serializer_class = LikeSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        user = request.user
        video_id = kwargs.get("pk", None)
        if not video_id:
            return Response(status.HTTP_404_NOT_FOUND)

        video = get_object_or_404(Video.published, id=video_id)

        new_like, created = Like.objects.get_or_create(user=user, video=video)
        count_likes.delay(video_id)

        serializer = self.get_serializer(new_like)
        return Response(serializer.data, status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        user = request.user
        video_id = kwargs.get("pk", None)

        if not video_id:
            return Response(status.HTTP_404_NOT_FOUND)

        like = get_object_or_404(Like.objects, video_id=video_id, user=user)
        like.delete()
        count_likes.delay(video_id)

        serializer = self.get_serializer(like)
        return Response(serializer.data, status.HTTP_200_OK)


class VideoViewSet(ReadOnlyModelViewSet):
    serializer_class = VideoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = VideoPagination

    def get_queryset(self):
        user = self.request.user

        if self.action == "ids":
            return Video.published.all().values("id")

        if user.is_staff:
            return Video.objects.all().select_related("owner").prefetch_related("files")

        if user.is_authenticated:
            return (
                Video.objects.filter(Q(owner=user) | Q(is_published=1))
                .select_related("owner")
                .prefetch_related("files")
            )

        return Video.published.all().select_related("owner").prefetch_related("files")

    @action(methods=["get"], detail=False)
    def ids(self, request):
        user = request.user
        self.pagination_class = None

        if not user.is_staff:
            raise PermissionDenied(
                "Доступ к информации разрешен только служебным пользователям."
            )

        queryset = self.get_queryset()

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status.HTTP_200_OK)

    def get_serializer_class(self):
        if self.action == "ids":
            return VideoIdSerializer
        return super().get_serializer_class()


class VideoMetricsGroupByViewSet(ReadOnlyModelViewSet):
    serializer_class = UserMetricSerializer
    permission_classes = [IsAdminUser]
    pagination_class = VideoPagination

    def get_queryset(self):
        queryset = (
            get_user_model()
            .objects.only("id", "username")
            .annotate(
                sum_likes=Coalesce(
                    Sum("videos__total_likes", filter=Q(videos__is_published=1)),
                    Value(0),
                )
            )
            .order_by("-sum_likes")
        )
        return queryset


class VideoMetricsSubqueryViewSet(ReadOnlyModelViewSet):
    serializer_class = UserMetricSerializer
    permission_classes = [IsAdminUser]
    pagination_class = VideoPagination

    def get_queryset(self):
        published_videos = (
            Video.published.filter(owner=OuterRef("pk"))
            .values("owner")
            .annotate(total_likes=Sum("total_likes"))
            .values("total_likes")
        )

        queryset = (
            get_user_model()
            .objects.only("id", "username")
            .annotate(sum_likes=Coalesce(Subquery(published_videos[:1]), Value(0)))
            .order_by("-sum_likes")
        )

        return queryset
