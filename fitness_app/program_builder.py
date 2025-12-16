# program_builder.py
from models import Program, db
from datetime import date, timedelta


class ProgramBuilder:
    def __init__(self, user_id):
        self.reset(user_id)

    def reset(self, user_id):
        self.user_id = user_id
        self.name = "Custom Program"
        self.duration = 7
        self.start_date = date.today()

    def set_name(self, name):
        self.name = name
        return self

    def set_duration(self, days):
        self.duration = days
        return self

    def build(self):
        end_date = self.start_date + timedelta(days=self.duration)

        program = Program(
            userId=self.user_id,
            name=self.name,
            startDate=self.start_date,
            endDate=end_date
        )

        db.session.add(program)
        db.session.commit()
        return program
