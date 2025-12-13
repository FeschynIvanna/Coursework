from strategies import Workout, CardioStrategy, StrengthStrategy

class Workout:
    def __init__(self, strategy):
        self.strategy = strategy

    def calculate_calories(self, duration):
        return self.strategy.calculate(duration)


class WorkoutFactory:
    @staticmethod
    def create_workout(category):
        if category == "кардіо":
            return Workout(CardioStrategy())
        elif category == "силові":
            return Workout(StrengthStrategy())
        else:
            raise ValueError(f"Unknown category: {category}")

