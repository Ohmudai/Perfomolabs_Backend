import os

from dotenv import load_dotenv
load_dotenv()
from celery import Celery
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mes_backend.settings')

app = Celery('mes_backend')

app.config_from_object('django.conf:settings', namespace='CELERY')
app.conf.task_routes = {
    "core.tasks.send_email_task": {"queue": "celery"},
}

app.conf.imports = (
    'core.tasks',
    'core.services.subscription_notification_task',
)

app.autodiscover_tasks()

