from models import User, Workout, WorkoutSession
from database import db
from matplotlib.figure import Figure
from io import BytesIO
import base64
class AnalyticsService:


    def generateReport(self, user_id):
        sessions = WorkoutSession.query.filter_by(programId=user_id).all()
        completed = sum(1 for s in sessions if s.completedAt)
        return {
            "totalSessions": len(sessions),
            "completed": completed
        }

    def calculatePopularWorkouts(self):
        rows = db.session.execute("""
            SELECT workoutId, COUNT(*) c
            FROM workout_session
            GROUP BY workoutId ORDER BY c DESC
        """)
        return [{"workout": r[0], "count": r[1]} for r in rows]

    def calculateUserActivity(self):
        rows = db.session.execute("""
            SELECT userId, COUNT(*) 
            FROM measurement GROUP BY userId
        """)
        return [{"userId": r[0], "activity": r[1]} for r in rows]



def generate_weight_chart(measurements):
        fig = Figure()
        ax = fig.subplots()
        x = [m.date for m in measurements]
        y = [m.weight for m in measurements]
        ax.plot(x, y)
        buf = BytesIO()
        fig.savefig(buf, format="png")
        return base64.b64encode(buf.getvalue()).decode("utf-8")