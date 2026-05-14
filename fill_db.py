import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "video_platform.settings")
django.setup()

import random
from faker import Faker
from django.contrib.auth import get_user_model
from django.db import transaction
from videos.models import Video, VideoFile

fake = Faker(["ru_RU", "en_US"])
User = get_user_model()

EXISTING_FILES = [
    "videos/mixkit-countryside-meadow-4075-full-hd.mp4",
    "videos/mixkit-countryside-meadow-4075-hd-ready.mp4",
    "videos/mixkit-going-down-a-curved-highway-through-a-mountain-range-41576-full-hd.mp4",
    "videos/mixkit-going-down-a-curved-highway-through-a-mountain-range-41576-hd-ready.mp4",
    "videos/mixkit-stunning-sunset-seen-from-the-sea-4119-full-hd.mp4",
    "videos/mixkit-stunning-sunset-seen-from-the-sea-4119-hd-ready.mp4",
]


def populate_database():
    print("Начало генерации данных...")

    user_objects = []
    existing_usernames = set()

    print("Создаем 10к пользователей в памяти...")
    for _ in range(10000):
        username = fake.unique.user_name()

        user_objects.append(User(username=username, email=fake.email()))

    print("Записываем пользователей в базу данных...")
    User.objects.bulk_create(user_objects, batch_size=2000)

    user_ids = list(User.objects.values_list("id", flat=True))
    print(f"Успешно создано пользователей: {len(user_ids)}")

    video_objects = []

    print("Создаем 100к видео в памяти...")
    for i in range(100000):
        owner_id = random.choice(user_ids)

        name = f"{fake.sentence(nb_words=3).rstrip('.')} {i}"

        video_objects.append(
            Video(
                owner_id=owner_id,
                name=name[:255],
                is_published=Video.Status.PUBLISHED,
                total_likes=0,
            )
        )

    print("Записываем видео в базу данных...")
    created_videos = Video.objects.bulk_create(video_objects, batch_size=5000)
    print("Все данные успешно записаны!")

    videofile_objects = []
    print("Генерируем файлы качеств для видео...")

    for video in created_videos:

        available_qualities = [
            VideoFile.Quality.HD,
            VideoFile.Quality.FHD,
            VideoFile.Quality.UHD,
        ]
        count_of_qualities = random.randint(1, 3)
        chosen_qualities = random.sample(available_qualities, count_of_qualities)

        for quality in chosen_qualities:
            videofile_objects.append(
                VideoFile(
                    video_id=video.id,
                    file=random.choice(
                        EXISTING_FILES
                    ),
                    quality=quality,
                )
            )

    print("Записываем файлы качеств в базу данных...")

    VideoFile.objects.bulk_create(videofile_objects, batch_size=5000)
    print("Все данные успешно и быстро сгенерированы!")


with transaction.atomic():
    populate_database()
