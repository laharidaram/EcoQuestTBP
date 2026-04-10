from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    password = db.Column(db.String(100))
    role = db.Column(db.String(20)) 
    grade_class = db.Column(db.String(200)) 

class Module(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    description = db.Column(db.String(200))
    requires_upload = db.Column(db.Boolean, default=False)

class Assignment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    grade_class = db.Column(db.String(100))
    module_id = db.Column(db.Integer)      
    teacher_id = db.Column(db.Integer)

class StudentProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    module_id = db.Column(db.Integer)
    status = db.Column(db.String(20), default="not_started") 
    quiz_score = db.Column(db.Integer, default=0)
    activity_score = db.Column(db.Integer, default=0)
    upload_path = db.Column(db.String(255), nullable=True)
    activity_status = db.Column(db.String(20), default="none") 