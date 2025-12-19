from models import Achievement, db
from decorators import log_action, notify_user
from datetime import datetime

class AchievementService:
    @log_action
    @notify_user
    def add_achievement(self, user_id, title, description):
        ach = Achievement(
            userId=user_id,
            title=title,
            description=description,
            achievedAt=datetime.utcnow()
        )
        db.session.add(ach)
        db.session.commit()
        return ach
