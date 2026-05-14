from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Video, Like, VideoFile
from users.models import User

if admin.site.is_registered(User):
    admin.site.unregister(User)

# 2. Регистрируем вашу модель через правильный UserAdmin
admin.site.register(User, UserAdmin)
admin.site.register(Video)
admin.site.register(Like)
admin.site.register(VideoFile)
