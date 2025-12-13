class WorkoutCatalog:
    def __init__(self, workouts):
        self.workouts = workouts
        self.strategy = None

    def set_strategy(self, strategy):
        self.strategy = strategy

    def get_result(self):
        if not self.strategy:
            return self.workouts
        # Виконуємо фільтр/сортування
        return self.strategy.filter(self.workouts)


class CategoryFilterStrategy:
    def __init__(self, category):
        self.category = category.lower().strip()

    def filter(self, workouts):
        return [w for w in workouts if getattr(w, "category", "").lower().strip() == self.category]


class DurationSortStrategy:
    def filter(self, workouts):
        return sorted(workouts, key=lambda w: w.duration or 0)


class CaloriesSortStrategy:
    def filter(self, workouts):
        return sorted(workouts, key=lambda w: w.calories or 0)
