from abc import ABC, abstractmethod

class ActivityStrategy(ABC):
    @abstractmethod
    def calculate(self, sessions, start_date, end_date):
        """Обчислює активність користувачів"""
        pass

class AverageActivityStrategy(ActivityStrategy):
    def calculate(self, sessions, start_date, end_date):
        # Виконані сесії у періоді
        filtered = [s for s in sessions if s.completedAt and start_date <= s.completedAt <= end_date]

        user_counts = {}
        for s in filtered:
            # Беремо користувача з програми, якщо є, або ставимо "анонімний"
            if s.program and s.program.user:
                user_id = s.program.user.id
            else:
                user_id = 0  # або якийсь загальний "анонімний" користувач

            user_counts[user_id] = user_counts.get(user_id, 0) + 1

        if user_counts:
            return sum(user_counts.values()) / len(user_counts)
        return 0
