Создайте файл `.env` в корневом каталоге проекта и заполните его по следующему шаблону:

```env
# База данных PostgreSQL
DB_NAME=video_platform_db
DB_USER=db_admin
DB_PASS=my_secure_password
DB_HOST=db
DB_PORT=5432

# Настройки Django
SECRET_KEY=django-insecure-your-random-secret-key

# Настройки Celery и Redis
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

Запустите сборку всей инфраструктуры в фоновом режиме:
```bash
docker compose up --build -d
```

В проекте подготовлено около 110 000 демонстрационных записей. Для их импорта в базу данных выполните ручную команду (процесс может занять несколько минут):
```bash
docker compose exec web python manage.py loaddata user_file.json video_file.json like_file.json VideoFile_file.json -v 2
```