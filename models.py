from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resumes = db.relationship('Resume', backref='owner', lazy=True,
                              cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Resume(db.Model):
    __tablename__ = 'resumes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)          # stored filename
    original_name = db.Column(db.String(255), nullable=False)     # user's filename
    file_path = db.Column(db.String(512), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    analyses = db.relationship('Analysis', backref='resume', lazy=True,
                               cascade='all, delete-orphan')


class Analysis(db.Model):
    __tablename__ = 'analyses'

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)

    # Scores (0-100)
    overall_score = db.Column(db.Integer, default=0)
    ats_score = db.Column(db.Integer, default=0)
    skills_score = db.Column(db.Integer, default=0)
    experience_score = db.Column(db.Integer, default=0)
    education_score = db.Column(db.Integer, default=0)
    format_score = db.Column(db.Integer, default=0)
    contact_score = db.Column(db.Integer, default=0)

    # JSON blobs
    skills_found = db.Column(db.Text, default='{}')
    missing_skills = db.Column(db.Text, default='[]')
    improvements = db.Column(db.Text, default='[]')
    strengths = db.Column(db.Text, default='[]')
    weaknesses = db.Column(db.Text, default='[]')
    keywords = db.Column(db.Text, default='[]')
    sections_found = db.Column(db.Text, default='[]')

    # AI content
    ai_summary = db.Column(db.Text, default='')
    word_count = db.Column(db.Integer, default=0)

    # Job matching
    job_description = db.Column(db.Text, default='')
    job_match_score = db.Column(db.Integer, nullable=True)
    matching_skills = db.Column(db.Text, default='[]')
    job_suggestions = db.Column(db.Text, default='[]')

    analyzed_at = db.Column(db.DateTime, default=datetime.utcnow)
