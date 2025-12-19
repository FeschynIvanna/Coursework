# decorators.py
from datetime import datetime
from models import Notification, db

# -------------------------------
# 1. Логування дій
# -------------------------------
def log_action(func):
    """Декоратор для логування дій"""
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[{datetime.now()}] Виконано {func.__name__} з args={args}, kwargs={kwargs}")
        return result
    return wrapper

# -------------------------------
# 2. Сповіщення користувача після досягнення
# -------------------------------
def notify_user(func):
    """Декоратор для автоматичного створення Notification після Achievement"""
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if hasattr(result, "userId") and hasattr(result, "title"):
            notification = Notification(
                userId=result.userId,
                message=f"Вітаємо! Ви отримали досягнення: {result.title}",
                sendTime=datetime.utcnow()
            )
            db.session.add(notification)
            db.session.commit()
            print(f"[{datetime.now()}] Сповіщення надіслано користувачу {result.userId}")
        return result
    return wrapper
