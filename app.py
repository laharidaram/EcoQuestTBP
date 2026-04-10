import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, session
from model import db, User, Module, Assignment, StudentProgress

app = Flask(__name__)
app.secret_key = "secret"
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///env.db'
db.init_app(app)


def get_unique_modules():
    unique = []
    seen_titles = set()
    for module in Module.query.order_by(Module.title).all():
        title_key = module.title.strip().lower()
        if title_key not in seen_titles:
            seen_titles.add(title_key)
            unique.append(module)
    return unique


# Module-specific local video files (placed in static/videos/)
VIDEO_FILES = {
    1: "module_1.mp4",
    2: "module_2.mp4",
    3: "module_3.mp4",
    4: "module_4.mp4",
    5: "module_5.mp4",
    6: "module_6.mp4",
    7: "module_7.mp4",
    8: "module_8.mp4",
    9: "module_9.mp4",
    10: "module_10.mp4"
}

QUESTIONS = {
    1: [  # Water Detectives (video: water importance)
        {"time": 30, "text": "Why is water so important for our Earth?", "options": ["It looks pretty", "Plants and animals need it to live", "It makes the ground wet"], "correct": 1},
        {"time": 90, "text": "What should we do if we see a leaky tap?", "options": ["Tell an adult to fix it", "Leave it alone", "Play with the water"], "correct": 0}
    ],
    2: [  # Eco-Ninja (video: recycling)
        {"time": 30, "text": "What does recycling help us do?", "options": ["Make new things from old materials", "Throw away trash faster", "Buy more plastic"], "correct": 0},
        {"time": 90, "text": "Which item can be recycled?", "options": ["Food scraps", "Plastic bottles", "Wet paper"], "correct": 1}
    ],
    3: [  # Sun Power Catchers (video: greenhouse effect)
        {"time": 30, "text": "What is the greenhouse effect?", "options": ["A type of house for plants", "Gases trapping heat in the atmosphere", "Wind blowing through windows"], "correct": 1},
        {"time": 90, "text": "Why is the greenhouse effect important?", "options": ["It makes the Earth too cold", "It keeps the Earth warm enough for life", "It causes storms"], "correct": 1}
    ],
    4: [  # Animal Habitats (video: animal behavior)
        {"time": 30, "text": "What is animal behavior?", "options": ["How animals look", "What animals do and why", "Where animals live"], "correct": 1},
        {"time": 90, "text": "Why do animals have different behaviors?", "options": ["To confuse people", "To survive and find food", "To play games"], "correct": 1}
    ],
    5: [  # Earth's Warm Blanket (video: greenhouse effect)
        {"time": 30, "text": "What is the greenhouse effect?", "options": ["A type of house for plants", "Gases trapping heat in the atmosphere", "Wind blowing through windows"], "correct": 1},
        {"time": 90, "text": "Why is the greenhouse effect important?", "options": ["It makes the Earth too cold", "It keeps the Earth warm enough for life", "It causes storms"], "correct": 1}
    ],
    6: [  # Grow Your Potted Plant (video: recycling)
        {"time": 30, "text": "What does recycling help us do?", "options": ["Make new things from old materials", "Throw away trash faster", "Buy more plastic"], "correct": 0},
        {"time": 90, "text": "Which item can be recycled?", "options": ["Food scraps", "Plastic bottles", "Wet paper"], "correct": 1}
    ],
    7: [  # Ocean Friends & Plastic (video: water importance)
        {"time": 30, "text": "Why is water so important for our Earth?", "options": ["It looks pretty", "Plants and animals need it to live", "It makes the ground wet"], "correct": 1},
        {"time": 90, "text": "What should we do if we see a leaky tap?", "options": ["Tell an adult to fix it", "Leave it alone", "Play with the water"], "correct": 0}
    ],
    8: [  # Mecha-Earth Defenders (video: animal behavior)
        {"time": 30, "text": "What is animal behavior?", "options": ["How animals look", "What animals do and why", "Where animals live"], "correct": 1},
        {"time": 90, "text": "Why do animals have different behaviors?", "options": ["To confuse people", "To survive and find food", "To play games"], "correct": 1}
    ],
    9: [  # The Food From Our Farms (video: recycling)
        {"time": 30, "text": "What does recycling help us do?", "options": ["Make new things from old materials", "Throw away trash faster", "Buy more plastic"], "correct": 0},
        {"time": 90, "text": "Which item can be recycled?", "options": ["Food scraps", "Plastic bottles", "Wet paper"], "correct": 1}
    ],
    10: [  # My Tiny Footprint (video: water importance)
        {"time": 30, "text": "Why is water so important for our Earth?", "options": ["It looks pretty", "Plants and animals need it to live", "It makes the ground wet"], "correct": 1},
        {"time": 90, "text": "What should we do if we see a leaky tap?", "options": ["Tell an adult to fix it", "Leave it alone", "Play with the water"], "correct": 0}
    ]
}

# 🔥 ADD ADMIN
@app.route("/add")
def add_user():
    if not User.query.filter_by(email="admin@gmail.com").first():
        user = User(name="admin", email="admin@gmail.com", password="123", role="admin")
        db.session.add(user)
        db.session.commit()
        return "Admin added!"
    return "Admin already exists!"

# 🔥 ADD TEACHER + STUDENT + MODULES
@app.route("/add_users")
def add_users():
    # Example teacher assigned to 3 classes
    if not User.query.filter_by(email="teacher@gmail.com").first():
        t = User(name="teacher1", email="teacher@gmail.com", password="123", role="teacher", grade_class="Class 3A, Class 4B, Class 5C")
        db.session.add(t)
    if not User.query.filter_by(email="student@gmail.com").first():
        s = User(name="student1", email="student@gmail.com", password="123", role="student", grade_class="Class 3A")
        db.session.add(s)
    
    modules = [
        Module(title="Water Detectives", description="Short 3-min video + interactive 'Close the Tap' water-saving game.", requires_upload=False),
        Module(title="Eco-Ninja: The Recycling Shinobi", description="Anime-style 2-min action video + ninja waste sorting game.", requires_upload=False),
        Module(title="Sun Power Catchers", description="Watch a 3-min video on solar energy + build a tiny sun-catcher.", requires_upload=True),
        Module(title="Animal Habitats Explorer", description="2-min video on forest biodiversity + fun animal matching quiz.", requires_upload=False),
        Module(title="Earth's Warm Blanket", description="Short 3-min animation on climate change with interactive pop-ups.", requires_upload=False),
        Module(title="Grow Your Potted Plant", description="Practical activity on combating deforestation + 2-min video guide.", requires_upload=True),
        Module(title="Ocean Friends & Plastic", description="3-min video on marine life + 'Cleanup the Ocean' mini-game.", requires_upload=False),
        Module(title="Mecha-Earth Defenders", description="Mecha-anime 2-min video battling 'Smog Monsters' + air purity quiz.", requires_upload=False),
        Module(title="The Food From Our Farms", description="3-min video on eco-friendly farming + vegetable seed activity.", requires_upload=True),
        Module(title="My Tiny Footprint Game", description="Interactive 3-min game to measure your carbon footprint.", requires_upload=False)
    ]

    for m in modules:
        if not Module.query.filter_by(title=m.title).first():
            db.session.add(m)
    db.session.commit()

    return "Teacher, Student, and Modules seeded!"

@app.route("/video/<int:module_id>")
def video(module_id):
    module = Module.query.get_or_404(module_id)
    video_file = VIDEO_FILES.get(module_id, "default.mp4")
    module_questions = QUESTIONS.get(module_id, QUESTIONS[1])  # Default to water questions
    return render_template("video.html", module=module, video_file=video_file, questions=module_questions)

@app.route("/quiz/<int:module_id>")
def quiz(module_id):
    module = Module.query.get_or_404(module_id)
    return render_template("quiz.html", module=module)

@app.route("/game/<int:module_id>")
def game(module_id):
    module = Module.query.get_or_404(module_id)
    if module.id == 7:
        return render_template("3d_runner.html", module=module)
    elif module.id == 1:
        return render_template("3d_drone.html", module=module)
    elif module.id == 10:
        return render_template("3d_city.html", module=module)
    return render_template("game.html", module=module)

# 🔥 LOGIN ROUTE
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session.clear()

        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email, password=password).first()

        if user:
            session["user_id"] = user.id
            session["role"] = user.role
            session["name"] = user.name
            return redirect("/dashboard")

        else:
            return "Invalid Login ❌"

    return render_template("login.html")


# 🔥 DASHBOARD
@app.route("/dashboard")
def dashboard():
    role = session.get("role")
    user_id = session.get("user_id")

    if not role:
        return redirect("/")

    print("CURRENT ROLE:", role)

    if role == "admin":
        teachers = User.query.filter_by(role='teacher').all()
        students = User.query.filter_by(role='student').all()
        return render_template("admin.html", teachers=teachers, students=students)

    elif role == "teacher":
        teacher = db.session.get(User, user_id)
        if not teacher:
            session.clear()
            return redirect("/")
            
        # Parse assigned classes like "Class 3, Class 4"
        classes = [c.strip() for c in teacher.grade_class.split(',')] if teacher.grade_class else []
        
        modules = get_unique_modules()
        
        # Load all students in the teacher's classes
        students = User.query.filter(User.role == 'student', User.grade_class.in_(classes)).all()
        student_ids = [s.id for s in students]
        
        # Load progress and assignments
        assignments = Assignment.query.filter(Assignment.grade_class.in_(classes)).all()
        progress_data = StudentProgress.query.all()
        
        pending_uploads = StudentProgress.query.filter(StudentProgress.student_id.in_(student_ids), StudentProgress.activity_status == 'pending').all()
        
        # Enrich pending uploads with student name and module title
        for p in pending_uploads:
            student = db.session.get(User, p.student_id)
            module = db.session.get(Module, p.module_id)
            p.student_name = student.name if student else "Unknown"
            p.module_title = module.title if module else "Unknown"
        
        return render_template(
            "teacher.html", 
            classes=classes, 
            modules=modules, 
            students=students, 
            assignments=assignments,
            progress_data=progress_data,
            pending_uploads=pending_uploads
        )

    elif role == "student":
        student = db.session.get(User, user_id)
        if not student:
            session.clear()
            return redirect("/")
            
        # Fetch assignments targeted at student's class
        assignments = Assignment.query.filter_by(grade_class=student.grade_class).all()
        module_ids = [a.module_id for a in assignments]
        
        assigned_modules = Module.query.filter(Module.id.in_(module_ids)).all() if module_ids else []
        
        progress = StudentProgress.query.filter_by(student_id=user_id).all()
        progress_map = {p.module_id: p for p in progress}

        return render_template(
            "student.html", 
            student=student, 
            modules=assigned_modules, 
            progress_map=progress_map
        )

    return "No role found ❌"


# 🔥 LEADERBOARD
@app.route("/leaderboard")
def leaderboard():
    role = session.get("role")
    if not role:
        return redirect("/")
        
    grade_class = request.args.get("grade_class")
    from sqlalchemy import func
    
    # Calculate sum of quiz_score + activity_score for each student
    scores = db.session.query(
        StudentProgress.student_id,
        func.sum(StudentProgress.quiz_score + StudentProgress.activity_score).label('total_score')
    ).group_by(StudentProgress.student_id).order_by(db.text('total_score DESC')).all()
    
    leaderboard_data = []
    rank = 1
    for student_id, total_score in scores:
        student = User.query.get(student_id)
        if student:
            if grade_class and student.grade_class != grade_class:
                continue
            leaderboard_data.append({
                'rank': rank,
                'name': student.name,
                'class': student.grade_class if student.grade_class else "Unassigned",
                'score': int(total_score) if total_score else 0
            })
            rank += 1
            
    return render_template("leaderboard.html", leaderboard=leaderboard_data, role=role, grade_class=grade_class)


# 🔥 ASSIGN MODULE TO CLASS
@app.route("/assign", methods=["POST"])
def assign_module():
    if session.get("role") != "teacher":
        return "Unauthorized", 403
        
    grade_class = request.form.get("grade_class")
    module_ids = request.form.getlist("module_ids")
    teacher_id = session.get("user_id")

    for module_id in module_ids:
        existing = Assignment.query.filter_by(grade_class=grade_class, module_id=module_id).first()
        if not existing:
            assignment = Assignment(grade_class=grade_class, module_id=module_id, teacher_id=teacher_id)
            db.session.add(assignment)
            
    db.session.commit()

    return redirect("/dashboard")

# 🔥 MODULE PROGRESSION & SCORING
@app.route("/finish_video/<int:module_id>", methods=["POST"])
def finish_video(module_id):
    if session.get("role") != "student": return "Unauthorized", 403
    user_id = session.get("user_id")
    progress = StudentProgress.query.filter_by(student_id=user_id, module_id=module_id).first()
    if not progress:
        progress = StudentProgress(student_id=user_id, module_id=module_id, status="video_done")
        db.session.add(progress)
    elif progress.status == "not_started":
        progress.status = "video_done"
    db.session.commit()
    return redirect(f"/quiz/{module_id}")

@app.route("/submit_quiz/<int:module_id>", methods=["POST"])
def submit_quiz(module_id):
    if session.get("role") != "student": return "Unauthorized", 403
    user_id = session.get("user_id")
    
    # Get score from JSON body (sent by frontend)
    data = request.get_json(silent=True)
    quiz_score = data.get("score", 0) if data else 0
    # Clamp score between 0 and 50
    quiz_score = max(0, min(50, quiz_score))
    
    progress = StudentProgress.query.filter_by(student_id=user_id, module_id=module_id).first()
    if not progress:
        progress = StudentProgress(student_id=user_id, module_id=module_id, status="quiz_done", quiz_score=quiz_score)
        db.session.add(progress)
    else:
        progress.quiz_score = quiz_score
        progress.status = "quiz_done"
    db.session.commit()
    
    return redirect(f"/game/{module_id}")

@app.route("/submit_game/<int:module_id>", methods=["POST"])
def submit_game(module_id):
    if session.get("role") != "student": return "Unauthorized", 403
    user_id = session.get("user_id")
    progress = StudentProgress.query.filter_by(student_id=user_id, module_id=module_id).first()
    if progress:
        progress.activity_score = 50
        progress.status = "completed"
        progress.activity_status = "auto_graded"
        db.session.commit()
    return redirect("/dashboard")

@app.route("/upload_activity/<int:module_id>", methods=["POST"])
def upload_activity(module_id):
    if session.get("role") != "student": return "Unauthorized", 403
    user_id = session.get("user_id")
    progress = StudentProgress.query.filter_by(student_id=user_id, module_id=module_id).first()
    
    if 'file' not in request.files: return redirect("/dashboard")
    file = request.files['file']
    if file.filename == '': return redirect("/dashboard")
        
    if file and progress:
        filename = secure_filename(f"user_{user_id}_mod_{module_id}_{file.filename}")
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        progress.upload_path = filename
        progress.activity_status = "pending"
        db.session.commit()
    return redirect("/dashboard")

@app.route("/teacher_grade/<int:progress_id>", methods=["POST"])
def teacher_grade(progress_id):
    if session.get("role") != "teacher": return "Unauthorized", 403
    action = request.form.get("action")
    progress = StudentProgress.query.get(progress_id)
    if progress:
        if action == "approve":
            progress.activity_score = 50
            progress.status = "completed"
            progress.activity_status = "approved"
        elif action == "reject":
            progress.activity_status = "rejected"
        db.session.commit()
    return redirect("/dashboard")

# 🔥 ADMIN USER MANAGEMENT
@app.route("/admin/add_user", methods=["POST"])
def admin_add_user():
    if session.get("role") != "admin":
        return "Unauthorized", 403
        
    name = request.form.get("name")
    email = request.form.get("email")
    password = request.form.get("password")
    role = request.form.get("role")
    grade_class = request.form.get("grade_class", "")
    
    if name and email and password and role in ["teacher", "student"]:
        new_user = User(name=name, email=email, password=password, role=role, grade_class=grade_class)
        db.session.add(new_user)
        db.session.commit()
        
    return redirect("/dashboard")

@app.route("/admin/delete_user/<int:user_id>", methods=["POST"])
def admin_delete_user(user_id):
    if session.get("role") != "admin":
        return "Unauthorized", 403
    
    user = User.query.get(user_id)
    if user and user.role in ["teacher", "student"]:
        db.session.delete(user)
        db.session.commit()
        
    return redirect("/dashboard")

@app.route("/admin/edit_user/<int:user_id>", methods=["GET"])
def admin_edit_user(user_id):
    if session.get("role") != "admin":
        return "Unauthorized", 403
    
    user = User.query.get_or_404(user_id)
    return render_template("admin_edit_user.html", user=user)

@app.route("/admin/update_user/<int:user_id>", methods=["POST"])
def admin_update_user(user_id):
    if session.get("role") != "admin":
        return "Unauthorized", 403
        
    user = User.query.get_or_404(user_id)
    user.name = request.form.get("name")
    user.email = request.form.get("email")
    if request.form.get("password"):
        user.password = request.form.get("password")
    user.role = request.form.get("role")
    user.grade_class = request.form.get("grade_class", "")
    
    db.session.commit()
    return redirect("/dashboard")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)