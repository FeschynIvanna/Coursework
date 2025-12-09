from models import Program, db

class ProgramBuilder:
    def __init__(self, user_id):
        self.reset(user_id)

    def reset(self, user_id):
        self.user_id = user_id
        self.name = "Custom Program"
        self.workouts = []
        self.duration = 7

    def addWorkout(self, workout):
        self.workouts.append(workout)
        return self

    def setDuration(self, days):
        self.duration = days
        return self

    def getResult(self):
        program = Program(
            userId=self.user_id,
            name=self.name
        )
        db.session.add(program)
        db.session.commit()
        return program
