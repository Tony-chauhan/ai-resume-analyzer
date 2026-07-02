import os
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sqrock-resume-analyzer-secret-2024')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f'sqlite:///{os.path.join(BASE_DIR, "resume_analyzer.db")}')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

    GEMINI_API_KEY      = os.environ.get('GEMINI_API_KEY', '')
    OPENROUTER_API_KEY     = os.environ.get('OPENROUTER_API_KEY', '')
    OPENROUTER_MODEL       = os.environ.get('OPENROUTER_MODEL', 'meta-llama/llama-3.1-8b-instruct:free')
    OPENROUTER_VISION_MODEL = os.environ.get('OPENROUTER_VISION_MODEL', 'meta-llama/llama-3.2-11b-vision-instruct:free')

    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
