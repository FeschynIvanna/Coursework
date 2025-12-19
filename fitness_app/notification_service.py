from models import Notification, db
from decorators import log_action
from datetime import datetime

class NotificationService:
    @log_action
    def add_notification(self, user_id, message, sendTime=None):
        sendTime = sendTime or datetime.utcnow()
        notification = Notification(
            userId=user_id,
            message=message,
            sendTime=sendTime
        )
        db.session.add(notification)
        db.session.commit()
        return notification
