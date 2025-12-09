class CaloriesStrategy:
    def calculate(self, duration: int) -> int:
        raise NotImplementedError()

class CardioStrategy(CaloriesStrategy):
    def calculate(self, duration: int) -> int:
        return int(duration * 10)

class StrengthStrategy(CaloriesStrategy):
    def calculate(self, duration: int) -> int:
        return int(duration * 7)
