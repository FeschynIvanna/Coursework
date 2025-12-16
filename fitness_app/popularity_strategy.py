from abc import ABC, abstractmethod
from database import db
from models import Workout, WorkoutSession


# Абстрактна стратегія
class PopularityStrategy(ABC):
    @abstractmethod
    def get_popular(self, limit=5):
        pass


# Стратегія: популярність за кількістю використань у сесіях
class ByUsageCountStrategy(PopularityStrategy):
    def get_popular(self, limit=5):
        return (
            db.session.query(
                Workout,
                db.func.count(WorkoutSession.id).label("usage_count")
            )
            .join(WorkoutSession, Workout.id == WorkoutSession.workoutId)
            .group_by(Workout.id)
            .order_by(db.desc("usage_count"))
            .limit(limit)
            .all()
        )


# Контекст (Strategy pattern)
class PopularWorkoutService:
    def __init__(self, strategy: PopularityStrategy):
        self.strategy = strategy

    def get_popular_workouts(self, limit=5):
        return self.strategy.get_popular(limit)
