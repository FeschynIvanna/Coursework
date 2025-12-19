import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io, base64, os
from flask import Flask, request, render_template
from database import db
from models import User, Workout, Measurement, WorkoutSession, Program, Achievement, Notification
from datetime import datetime, date, timedelta
from flask import session, flash, redirect, url_for, render_template
from workout_filters import (WorkoutCatalog, CategoryFilterStrategy, DurationSortStrategy, CaloriesSortStrategy)
from workout_factory import WorkoutFactory
from models import Workout as WorkoutModel
from program_builder import ProgramBuilder
from popularity_strategy import ByUsageCountStrategy, PopularWorkoutService
from activity_strategies import AverageActivityStrategy
from services import UserActivityService
from measurement_service import MeasurementService
from achievement_service import AchievementService
from notification_service import NotificationService


app = Flask(__name__)
app.secret_key = "supersecretkey123"

# --- правильний шлях до бази ---
basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(basedir, 'fitness.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

# --- створення БД ---
with app.app_context():
    db.create_all()


# --- helper: generate weight chart ---
def generate_weight_chart(measurements):
    if not measurements:
        return None
    # measurements: list-like sorted by date
    dates = [m.date for m in measurements]
    weights = [m.weight for m in measurements]
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(dates, weights, marker='o')
    ax.set_title("Weight progress")
    ax.set_xlabel("Date")
    ax.set_ylabel("Weight (kg)")
    fig.autofmt_xdate()
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format='png')
    plt.close(fig)
    buf.seek(0)
    img_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    return img_b64


# --- routes ---
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        gender = request.form.get("gender")
        birthDate = request.form.get("birthDate") or None
        weight = request.form.get("weight") or None
        height = request.form.get("height") or None

        user = User(email=email, password=password, gender=gender,
                    birthDate=int(birthDate) if birthDate else None,
                    weight=float(weight) if weight else None,
                    height=float(height) if height else None)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("profile", id=user.id))
    return render_template("register.html")


@app.route("/users")
def users():
    user_id = session.get("user_id")
    users_list = User.query.order_by(User.id).all()
    return render_template("profile_list.html", users=users_list, user_id=user_id)  # optional page if exist


@app.route("/profile/<int:id>")
def profile(id):
    user = User.query.get_or_404(id)
    # ensure measurements sorted
    measurements = sorted(user.measurements, key=lambda m: m.date)
    return render_template("profile.html", user=user)


@app.route("/add_measurement/<int:user_id>", methods=["GET", "POST"])
def add_measurement(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == "POST":
        date_str = request.form.get("date")
        weight = request.form.get("weight")
        bodyFat = request.form.get("bodyFat") or None
        try:
            d = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else date.today()
        except:
            d = date.today()

        # Виклик сервісу з декоратором
        measurement_service.add_measurement(user.id, float(weight), float(bodyFat) if bodyFat else None, d)

        return redirect(url_for("profile", id=user.id))

    today = date.today().isoformat()
    return render_template("add_measurement.html", user=user, today=today)



@app.route("/report_progress/<int:user_id>")
def report_progress(user_id):
    user = User.query.get_or_404(user_id)
    measurements = sorted(user.measurements, key=lambda m: m.date)
    img = generate_weight_chart(measurements)
    return render_template("progress.html", user=user, img=img)


# Admin section: view users & workouts, add workout
@app.route("/admin")
def admin():
    users = User.query.order_by(User.id).all()
    workouts = Workout.query.order_by(Workout.id).all()
    return render_template("admin.html", users=users, workouts=workouts)


@app.route("/admin/workout/add", methods=["POST"])
def admin_add_workout():
    title = request.form.get("title")
    category = request.form.get("category")
    duration = int(request.form.get("duration") or 30)

    # Створюємо об'єкт Workout зі стратегією
    workout_obj = WorkoutFactory.create_workout(category)
    calories = workout_obj.calculate_calories(duration)

    # Створюємо SQLAlchemy об’єкт та зберігаємо у БД
    db_workout = WorkoutModel(
        title=title,
        category=category,
        duration=duration,
        calories=calories
    )

    db.session.add(db_workout)
    db.session.commit()
    return redirect(url_for("admin"))


@app.route("/admin/workout/delete/<int:workout_id>", methods=["POST"])
def admin_delete_workout(workout_id):
    workout = WorkoutModel.query.get_or_404(workout_id)
    db.session.delete(workout)
    db.session.commit()
    return redirect(url_for("admin"))


@app.route("/session/add", methods=["GET", "POST"])
def add_session():
    workouts = Workout.query.order_by(Workout.id).all()
    if request.method == "POST":
        program_id = request.form.get("programId") or None
        workout_id = request.form.get("workoutId")
        scheduled_str = request.form.get("scheduledAt")
        scheduled_at = datetime.strptime(scheduled_str, "%Y-%m-%d %H:%M") if scheduled_str else None

        session = WorkoutSession(
            programId=int(program_id) if program_id else None,
            workoutId=int(workout_id),
            scheduledAt=scheduled_at,
            completedAt=None
        )
        db.session.add(session)
        db.session.commit()
        return redirect(url_for("sessions_list"))

    return render_template("add_session.html", workouts=workouts)


@app.route("/sessions")
def sessions_list():
    user_id = session.get("user_id")
    sessions = WorkoutSession.query.order_by(WorkoutSession.scheduledAt).all()
    return render_template("sessions.html", sessions=sessions, user_id=user_id)


@app.route("/session/complete/<int:session_id>")
def complete_session(session_id):
    session = WorkoutSession.query.get_or_404(session_id)
    if not session.completedAt:
        session.completedAt = datetime.now()
        db.session.commit()
    return redirect("/sessions")


@app.route("/session/delete/<int:session_id>", methods=["POST"])
def delete_session(session_id):
    session_obj = WorkoutSession.query.get_or_404(session_id)
    db.session.delete(session_obj)
    db.session.commit()
    return redirect(url_for("sessions_list"))


@app.route("/program/add", methods=["GET", "POST"])
def add_program():
    users = User.query.all()

    if request.method == "POST":
        user_id = int(request.form.get("userId"))
        name = request.form.get("name")

        builder = ProgramBuilder(user_id)
        program = builder.set_name(name).build()

        return redirect("/programs")

    return render_template(
        "add_program.html",
        users=users,
        user_id=session.get("user_id")
    )


@app.route("/programs")
def programs_list():
    user_id = session.get("user_id")
    programs = Program.query.order_by(Program.startDate).all()
    return render_template("programs.html", programs=programs, user_id=user_id)


@app.route("/achievements")
def achievements_list():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    user = User.query.get_or_404(user_id)
    achievements = Achievement.query.filter_by(userId=user.id).order_by(Achievement.achievedAt.desc()).all()
    return render_template("achievements.html", user=user, achievements=achievements, user_id=user.id)


@app.route("/achievement/add/<int:user_id>", methods=["GET", "POST"])
def add_achievement(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")

        # Використовуємо сервіс з декоратором
        achievement_service.add_achievement(user.id, title, description)

        return redirect(url_for("achievements_list", user_id=user.id))

    return render_template("add_achievement.html", user=user)


@app.route("/notifications")
def notifications_list():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    user = User.query.get_or_404(user_id)
    notifications = Notification.query.filter_by(userId=user.id).order_by(Notification.sendTime.desc()).all()
    return render_template("notifications.html", user=user, notifications=notifications, user_id=user.id)


@app.route("/notification/add", methods=["GET", "POST"])
def add_notification():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    user = User.query.get_or_404(user_id)

    if request.method == "POST":
        message = request.form.get("message")
        send_time_str = request.form.get("sendTime")
        try:
            send_time = datetime.strptime(send_time_str, "%Y-%m-%d %H:%M") if send_time_str else datetime.utcnow()
        except ValueError:
            flash("Невірний формат дати. Використайте YYYY-MM-DD HH:MM.")
            return render_template("add_notification.html", user=user, user_id=user.id)

        # Використовуємо сервіс
        notification_service.add_notification(user.id, message, send_time)

        return redirect(url_for("notifications_list"))

    return render_template("add_notification.html", user=user, user_id=user.id)



@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Шукаємо користувача у БД
        user = User.query.filter_by(email=email).first()
        if user and user.password == password:
            session["user_id"] = user.id  # зберігаємо id користувача в сесії
            return redirect(url_for("profile", id=user.id))
        else:
            flash("Невірний email або пароль")  # можна показати на сторінці

    return render_template("login.html")


@app.route("/workout/add", methods=["POST"])
def add_workout():
    title = request.form["title"]
    category = request.form["category"]
    duration = int(request.form["duration"])

    # Створюємо Workout зі стратегією
    workout_obj = WorkoutFactory.create_workout(category)
    calories = workout_obj.calculate_calories(duration)

    # Зберігаємо у базу
    db_workout = WorkoutModel(
        title=title,
        category=category,
        duration=duration,
        calories=calories
    )
    db.session.add(db_workout)
    db.session.commit()
    return redirect(url_for("catalog"))


@app.route("/workouts")
def catalog():
    workouts = WorkoutModel.query.all()  # з бази
    mode = request.args.get("mode", "all")

    catalog = WorkoutCatalog(workouts)

    if mode == "кардіо":
        catalog.set_strategy(CategoryFilterStrategy("кардіо"))
    elif mode == "силові":
        catalog.set_strategy(CategoryFilterStrategy("силові"))
    elif mode == "duration":
        catalog.set_strategy(DurationSortStrategy())
    elif mode == "calories":
        catalog.set_strategy(CaloriesSortStrategy())
    # mode == "all" або None → ніяка стратегія не встановлюється

    workouts = catalog.get_result()
    return render_template("workouts.html", workouts=workouts, user_id=1)


@app.route("/workouts/popular")
def popular_workouts():
    service = PopularWorkoutService(ByUsageCountStrategy())
    workouts = service.get_popular_workouts(5)
    user_id = session.get("user_id")

    return render_template(
        "popular_workouts.html",
        workouts=workouts,
        user_id=user_id
    )


@app.route("/user_activity")
def user_activity():
    start_str = request.args.get("start_date")
    end_str = request.args.get("end_date")

    end_date = datetime.now() if not end_str else datetime.strptime(end_str, "%Y-%m-%d")
    start_date = end_date - timedelta(days=7) if not start_str else datetime.strptime(start_str, "%Y-%m-%d")

    # Беремо всі сесії
    sessions = WorkoutSession.query.all()

    service = UserActivityService(AverageActivityStrategy())
    average_activity = service.get_average_activity(sessions, start_date, end_date)

    # Фільтруємо виконані сесії для таблиці
    completed_sessions = [
        s for s in sessions if s.completedAt and start_date <= s.completedAt <= end_date
    ]

    return render_template(
        "user_activity.html",
        start_date=start_date,
        end_date=end_date,
        average_activity=average_activity,
        completed_sessions=completed_sessions
    )


measurement_service = MeasurementService()
achievement_service = AchievementService()
notification_service = NotificationService()




if __name__ == "__main__":
    with app.app_context():
        os.makedirs("instance", exist_ok=True)
        db.create_all()
    app.run(debug=True)
