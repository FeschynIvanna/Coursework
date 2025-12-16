class UserActivityService:
    def __init__(self, strategy):
        self.strategy = strategy

    def get_average_activity(self, sessions, start_date, end_date):
        return self.strategy.calculate(sessions, start_date, end_date)
