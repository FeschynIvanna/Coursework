# strategies.py
class CaloriesStrategy:
    def calculate(self, duration: int) -> int:
        raise NotImplementedError()

class CardioStrategy(CaloriesStrategy):
    def calculate(self, duration: int) -> int:
        return int(duration * 10)

class StrengthStrategy(CaloriesStrategy):
    def calculate(self, duration: int) -> int:
        return int(duration * 7)

class CategoryFilterStrategy:
    def __init__(self, category):
        self.category = category

    def filter(self, workouts):
        # Тут workouts — SQLAlchemy об'єкти
        return [w for w in workouts if getattr(w, "category", None) == self.category]


class DurationSortStrategy:
    def filter(self, workouts):
        return sorted(workouts, key=lambda w: getattr(w, "duration", 0))


class CaloriesSortStrategy:
    def filter(self, workouts):
        return sorted(workouts, key=lambda w: getattr(w, "calories", 0))


class Workout:
    def __init__(self, strategy: CaloriesStrategy):
        self.strategy = strategy  # яку стратегію використовуємо

    def set_strategy(self, strategy: CaloriesStrategy):
        self.strategy = strategy  # можна змінити стратегію

    def calculate_calories(self, duration: int) -> int:
        return self.strategy.calculate(duration)
