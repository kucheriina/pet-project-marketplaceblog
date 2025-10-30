import os
import requests
from ..tasks.celery_config import celery_app


@celery_app.task
def send_confirmation_email(email: str, token: str):
    print(f"📨 Отправка на {email}")

    link = f"http://localhost:8000/verify?token={token}"
    message = f"Пожалуйста, подтвердите почту: {link}"

    api_key = os.getenv("RESEND_API_KEY")
    from_email = os.getenv("RESEND_FROM", "noreply@my-pet-project.com")

    payload = {
        "from": from_email,
        "to": [email],
        "subject": "Подтверждение регистрации",
        "text": message
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        print("📡 Отправка через Resend API...")
        response = requests.post("https://api.resend.com/emails", json=payload, headers=headers, timeout=10)
        print("📬 Resend response:")
        print(response.status_code)
        print(response.text)
    except Exception as e:
        print("❌ Ошибка при отправке через Resend:")
        print(e)
