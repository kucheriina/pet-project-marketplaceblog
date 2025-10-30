from ..tasks.celery_config import celery_app
from ..tasks import email

celery_app.tasks.register(email.send_confirmation_email)


@celery_app.task
def debug_task():
    print("✅ debug_task выполнена")
