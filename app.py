"""
AI Resume Analyzer — Flask Application
Developed by: Dharmender Chauhan
Internship: Sqrock IT Solution — Python Phase 2, Task 2
"""

import os
import json
import uuid
import traceback
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from flask import (Flask, render_template, request, redirect,
                   url_for, flash, jsonify, send_file, abort)
from flask_login import (LoginManager, login_user, login_required,
                         logout_user, current_user)
from werkzeug.utils import secure_filename

from config import Config
from models import db, User, Resume, Analysis
from modules.parser import extract_text
from modules.analyzer import analyze_resume
from modules.ai_enhancer import generate_ai_summary

# ─────────────────────────────────────────────────────────────────────────────
# App Factory
# ─────────────────────────────────────────────────────────────────────────────

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def allowed_file(filename: str) -> bool:
    return ('.' in filename and
            filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS'])


# ─────────────────────────────────────────────────────────────────────────────
# Template Filters & Context Processors
# ─────────────────────────────────────────────────────────────────────────────

@app.template_filter('score_color')
def score_color(score):
    if score >= 80: return 'success'
    if score >= 60: return 'warning'
    if score >= 40: return 'orange'
    return 'danger'


@app.template_filter('score_label')
def score_label(score):
    if score >= 80: return 'Excellent'
    if score >= 65: return 'Good'
    if score >= 50: return 'Fair'
    return 'Needs Work'


@app.template_filter('priority_color')
def priority_color(priority):
    return {'critical': 'danger', 'high': 'warning',
            'medium': 'info', 'low': 'secondary'}.get(priority, 'secondary')


@app.template_filter('from_json')
def from_json(value):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except Exception:
            return []
    return value or []


@app.context_processor
def inject_globals():
    return {'year': datetime.now().year, 'app_name': 'AI Resume Analyzer'}


# ─────────────────────────────────────────────────────────────────────────────
# Auth Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        # Validation
        if not all([username, email, password, confirm]):
            flash('All fields are required.', 'error')
            return render_template('signup.html')
        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('signup.html')
        if len(password) < 8:
            flash('Password must be at least 8 characters.', 'error')
            return render_template('signup.html')
        if len(username) < 3:
            flash('Username must be at least 3 characters.', 'error')
            return render_template('signup.html')
        if User.query.filter_by(email=email).first():
            flash('An account with that email already exists.', 'error')
            return render_template('signup.html')
        if User.query.filter_by(username=username).first():
            flash('Username is already taken.', 'error')
            return render_template('signup.html')

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user, remember=True)
        flash(f'Welcome to AI Resume Analyzer, {username}!', 'success')
        return redirect(url_for('index'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))

        flash('Invalid email or password. Please try again.', 'error')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))


# ─────────────────────────────────────────────────────────────────────────────
# Main Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    stats = {}
    if current_user.is_authenticated:
        stats['total_resumes'] = Resume.query.filter_by(user_id=current_user.id).count()
    return render_template('index.html', stats=stats)


@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        flash('Please select a resume file to upload.', 'error')
        return redirect(url_for('index'))

    file            = request.files['resume']
    job_description = request.form.get('job_description', '').strip()

    if not file or file.filename == '':
        flash('No file selected.', 'error')
        return redirect(url_for('index'))

    if not allowed_file(file.filename):
        flash('Invalid file type. Please upload a PDF, DOCX, or TXT file.', 'error')
        return redirect(url_for('index'))

    try:
        # ── Save file ────────────────────────────────────────────────────────
        original_name = secure_filename(file.filename)
        unique_name   = f"{uuid.uuid4().hex}_{original_name}"
        file_path     = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
        file.save(file_path)

        # ── Extract text ─────────────────────────────────────────────────────
        resume_text = extract_text(file_path)
        text_len = len(resume_text.strip()) if resume_text else 0
        print(f'[app] extracted {text_len} chars from {original_name}')
        if text_len < 10:
            flash(
                'Could not extract readable text from this file. '
                'Make sure it is a text-based PDF (not scanned/image), DOCX, or TXT.',
                'error'
            )
            os.remove(file_path)
            return redirect(url_for('index'))

        # ── Analyze ──────────────────────────────────────────────────────────
        result   = analyze_resume(resume_text, job_description or None)
        ai_summary = generate_ai_summary(resume_text, result)

        # ── Persist if logged in ──────────────────────────────────────────────
        analysis_id = None
        if current_user.is_authenticated:
            resume_rec = Resume(
                user_id       = current_user.id,
                filename      = unique_name,
                original_name = original_name,
                file_path     = file_path,
            )
            db.session.add(resume_rec)
            db.session.flush()

            job_match = result.get('job_match') or {}
            analysis_rec = Analysis(
                resume_id        = resume_rec.id,
                overall_score    = result['scores']['overall'],
                ats_score        = result['scores']['ats'],
                skills_score     = result['scores']['skills'],
                experience_score = result['scores']['experience'],
                education_score  = result['scores']['education'],
                format_score     = result['scores']['format'],
                contact_score    = result['scores']['contact'],
                skills_found     = json.dumps(result['skills']),
                missing_skills   = json.dumps(job_match.get('missing_skills', [])),
                improvements     = json.dumps(result['improvements']),
                strengths        = json.dumps(result['strengths']),
                weaknesses       = json.dumps(result['weaknesses']),
                keywords         = json.dumps(result['keywords']),
                sections_found   = json.dumps(result['sections_found']),
                ai_summary       = ai_summary,
                word_count       = result['word_count'],
                job_description  = job_description,
                job_match_score  = job_match.get('score'),
                matching_skills  = json.dumps(job_match.get('matching_skills', [])),
                job_suggestions  = json.dumps(job_match.get('suggestions', [])),
            )
            db.session.add(analysis_rec)
            db.session.commit()
            analysis_id = analysis_rec.id

        return render_template('dashboard.html',
                               analysis    = result,
                               ai_summary  = ai_summary,
                               filename    = original_name,
                               job_desc    = job_description,
                               analysis_id = analysis_id,
                               from_db     = False)

    except Exception:
        traceback.print_exc()
        flash('An unexpected error occurred during analysis. Please try again.', 'error')
        return redirect(url_for('index'))


# ─────────────────────────────────────────────────────────────────────────────
# History & Saved Analyses
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/history')
@login_required
def history():
    resumes = (Resume.query
               .filter_by(user_id=current_user.id)
               .order_by(Resume.uploaded_at.desc())
               .all())

    history_items = []
    for r in resumes:
        latest = (Analysis.query
                  .filter_by(resume_id=r.id)
                  .order_by(Analysis.analyzed_at.desc())
                  .first())
        history_items.append({'resume': r, 'analysis': latest})

    return render_template('history.html', history=history_items)


@app.route('/analysis/<int:analysis_id>')
@login_required
def view_analysis(analysis_id):
    rec    = Analysis.query.get_or_404(analysis_id)
    resume = Resume.query.get_or_404(rec.resume_id)
    if resume.user_id != current_user.id:
        abort(403)

    # Re-assemble analysis dict for the template
    job_match = None
    if rec.job_match_score is not None:
        job_match = {
            'score':          rec.job_match_score,
            'matching_skills': json.loads(rec.matching_skills or '[]'),
            'missing_skills':  json.loads(rec.missing_skills  or '[]'),
            'suggestions':     json.loads(rec.job_suggestions  or '[]'),
        }

    analysis = {
        'scores': {
            'overall':    rec.overall_score,
            'ats':        rec.ats_score,
            'skills':     rec.skills_score,
            'experience': rec.experience_score,
            'education':  rec.education_score,
            'format':     rec.format_score,
            'contact':    rec.contact_score,
        },
        'skills':        json.loads(rec.skills_found  or '{}'),
        'improvements':  json.loads(rec.improvements  or '[]'),
        'strengths':     json.loads(rec.strengths     or '[]'),
        'weaknesses':    json.loads(rec.weaknesses    or '[]'),
        'keywords':      json.loads(rec.keywords      or '[]'),
        'sections_found': json.loads(rec.sections_found or '[]'),
        'word_count':    rec.word_count,
        'job_match':     job_match,
        'contact':       {},
        'experience':    {},
        'education':     {},
    }

    return render_template('dashboard.html',
                           analysis    = analysis,
                           ai_summary  = rec.ai_summary,
                           filename    = resume.original_name,
                           job_desc    = rec.job_description,
                           analysis_id = analysis_id,
                           from_db     = True)


@app.route('/download-report/<int:analysis_id>')
@login_required
def download_report(analysis_id):
    rec    = Analysis.query.get_or_404(analysis_id)
    resume = Resume.query.get_or_404(rec.resume_id)
    if resume.user_id != current_user.id:
        abort(403)

    try:
        from utils.pdf_report import generate_pdf_report
        pdf_buf = generate_pdf_report(rec, resume.original_name, current_user.username)
        return send_file(pdf_buf,
                         mimetype      = 'application/pdf',
                         as_attachment = True,
                         download_name = f'resume_analysis_{analysis_id}.pdf')
    except Exception:
        traceback.print_exc()
        flash('Could not generate PDF report. Please try again.', 'error')
        return redirect(url_for('view_analysis', analysis_id=analysis_id))


@app.route('/delete-resume/<int:resume_id>', methods=['POST'])
@login_required
def delete_resume(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    if resume.user_id != current_user.id:
        abort(403)

    try:
        if os.path.exists(resume.file_path):
            os.remove(resume.file_path)
    except OSError:
        pass

    db.session.delete(resume)
    db.session.commit()
    flash('Resume and all associated analyses deleted.', 'success')
    return redirect(url_for('history'))


# ─────────────────────────────────────────────────────────────────────────────
# Resume Comparison (Bonus Feature)
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/compare', methods=['GET', 'POST'])
@login_required
def compare():
    resumes = (Resume.query
               .filter_by(user_id=current_user.id)
               .order_by(Resume.uploaded_at.desc())
               .all())

    compare_data = None
    if request.method == 'POST':
        r1_id = request.form.get('resume1', type=int)
        r2_id = request.form.get('resume2', type=int)

        if r1_id and r2_id and r1_id != r2_id:
            r1 = Resume.query.get(r1_id)
            r2 = Resume.query.get(r2_id)
            a1 = (Analysis.query.filter_by(resume_id=r1_id)
                  .order_by(Analysis.analyzed_at.desc()).first())
            a2 = (Analysis.query.filter_by(resume_id=r2_id)
                  .order_by(Analysis.analyzed_at.desc()).first())

            if r1 and r2 and a1 and a2:
                if r1.user_id == current_user.id and r2.user_id == current_user.id:
                    compare_data = {'r1': r1, 'r2': r2, 'a1': a1, 'a2': a2}
                else:
                    flash('Access denied.', 'error')
            else:
                flash('One or both resumes have not been analyzed yet.', 'warning')

    return render_template('compare.html', resumes=resumes, compare_data=compare_data)


# ─────────────────────────────────────────────────────────────────────────────
# Error Handlers
# ─────────────────────────────────────────────────────────────────────────────

@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', code=403,
                           message='You do not have permission to access this page.'), 403


@app.errorhandler(404)
def not_found(e):
    return render_template('error.html', code=404,
                           message='The page you are looking for does not exist.'), 404


@app.errorhandler(413)
def too_large(e):
    flash('File too large. Maximum size is 16 MB.', 'error')
    return redirect(url_for('index'))


# ─────────────────────────────────────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("[OK] Database initialized")
    print("[*]  AI Resume Analyzer running on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
