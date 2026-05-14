import os
from celery import Celery

# Устанавливаем дефолтный модуль настроек Django для утилиты celery
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "video_platform.settings")

# Создаем экземпляр приложения Celery (в кавычках указываем имя папки проекта)
app = Celery("video_platform")

# Настройки Celery будут храниться в settings.py.
# Префикс 'CELERY_' означает, что Celery будет читать только ключи, начинающиеся с него
app.config_from_object("django.conf:settings", namespace="CELERY")

# Автоматически ищет задачи (tasks.py) во всех зарегистрированных приложениях Django (INSTALLED_APPS)
app.autodiscover_tasks()
