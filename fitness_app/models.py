from datetime import datetime
from database import db
from strategies import CaloriesStrategy


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(120))
    gender = db.Column(db.String(20))
    birthDate = db.Column(db.String(20))
    weight = db.Column(db.Float)
    height = db.Column(db.Float)
    goal = db.Column(db.String(120))

    measurements = db.relationship("Measurement", backref="user")
    achievements = db.relationship("Achievement", backref="user")

class Measurement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey("user.id"))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    weight = db.Column(db.Float)
    bodyFat = db.Column(db.Float)

class Workout(db.Model):
    __tablename__ = "workouts"
    __allow_unmapped__ = True

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    category = db.Column(db.String(100))      # cardio / strength
    description = db.Column(db.String(200))
    duration = db.Column(db.Integer)
    calories = db.Column(db.Integer)

    _strategy: CaloriesStrategy = None

    def set_strategy(self, strategy: CaloriesStrategy):
        self._strategy = strategy

    def calculate_calories(self):
        if not self._strategy:
            raise ValueError("Strategy is not set")

        self.calories = self._strategy.calculate(self.duration)
        return self.calories


class Program(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey("user.id"))
    name = db.Column(db.String(120))
    startDate = db.Column(db.Date)
    endDate = db.Column(db.Date)

    sessions = db.relationship("WorkoutSession", backref="program")
    user = db.relationship("User", backref="programs")


class WorkoutSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    programId = db.Column(db.Integer, db.ForeignKey("program.id"), nullable=True)
    workoutId = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)

    scheduledAt = db.Column(db.DateTime)
    completedAt = db.Column(db.DateTime)

    workout = db.relationship("Workout", backref="sessions")


class Achievement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer, db.ForeignKey("user.id"))
    title = db.Column(db.String(120))
    description = db.Column(db.Text)
    achievedAt = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    userId = db.Column(db.Integer)
    message = db.Column(db.String(255))
    sendTime = db.Column(db.DateTime)
