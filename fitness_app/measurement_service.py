from models import Measurement, db
from decorators import log_action
from datetime import datetime

class MeasurementService:
    @log_action
    def add_measurement(self, user_id, weight, bodyFat=None, date=None):
        date = date or datetime.utcnow()
        m = Measurement(userId=user_id, weight=weight, bodyFat=bodyFat, date=date)
        db.session.add(m)
        db.session.commit()
        return m
