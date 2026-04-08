from flask import Flask, render_template, request, redirect, session
from model import db, User, Module, Assignment

app = Flask(__name__)
app.secret_key = "secret"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///env.db'
db.init_app(app)


# 🔥 ADD ADMIN
@app.route("/add")
def add_user():
    user = User(name="admin", email="admin@gmail.com", password="123", role="admin")
    db.session.add(user)
    db.session.commit()
    return "Admin added!"

@app.route("/video")
def video():
    return render_template("video.html")

@app.route("/quiz")
def quiz():
    return render_template("quiz.html")

@app.route("/game")
def game():
    return render_template("game.html")

# 🔥 ADD TEACHER + STUDENT
@app.route("/add_users")
def add_users():
    t = User(name="teacher1", email="teacher@gmail.com", password="123", role="teacher")
    s = User(name="student1", email="student@gmail.com", password="123", role="student")

    db.session.add(t)
    db.session.add(s)
    db.session.commit()

    return "Teacher and Student added!"


# 🔍 CHECK USERS (IMPORTANT FOR DEBUG)
@app.route("/check")
def check():
    users = User.query.all()
    return str([(u.email, u.role) for u in users])


# 🔥 LOGIN ROUTE
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session.clear()

        name = request.form.get("name")   # ✅ safe version
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email, password=password).first()

        if user:
            session["user_id"] = user.id
            session["role"] = user.role
            session["name"] = name
            return redirect("/dashboard")

        else:
            return "Invalid Login ❌"

    return render_template("login.html")

    


# 🔥 DASHBOARD
@app.route("/dashboard")
def dashboard():
    role = session.get("role")

    print("CURRENT ROLE:", role)

    if role == "admin":
        return render_template("admin.html")

    elif role == "teacher":
        modules = Module.query.all()
        return render_template("teacher.html", modules=modules)

    elif role == "student":
        user_id = session.get("user_id")
        assignments = Assignment.query.filter_by(student_id=user_id).all()
        return render_template("student.html", assignments=assignments)

    else:
        return "No role found ❌"


# 🔥 ASSIGN MODULE
@app.route("/assign", methods=["POST"])
def assign_module():
    student_id = request.form["student_id"]
    module_id = request.form["module_id"]

    assignment = Assignment(student_id=student_id, module_id=module_id)
    db.session.add(assignment)
    db.session.commit()

    return redirect("/dashboard")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)