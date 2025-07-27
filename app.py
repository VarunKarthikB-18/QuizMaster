from flask import Flask, request, jsonify, session, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import redis
import json
import os
from models import db, User, Subject, Chapter, Quiz, Question, Score
from celery import Celery, Task

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production-12345'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz_master.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['CELERY'] = {
    'broker_url': 'redis://localhost:6379/0',
    'result_backend': 'redis://localhost:6379/0',
    'timezone': 'UTC',
    'task_serializer': 'json',
    'result_serializer': 'json',
    'accept_content': ['json'],
    'result_expires': 3600,
    'task_track_started': True,
    'enable_utc': True,
    'task_routes': {
        'worker.send_daily_reminder': {'queue': 'periodic'},
        'worker.generate_monthly_report': {'queue': 'periodic'},
        'worker.cleanup_old_exports': {'queue': 'periodic'},
        'worker.export_user_quiz_data': {'queue': 'default'},
    },
    'result_backend_transport_options': {
        'socket_keepalive': True,
        'socket_keepalive_options': {
            1: 1,
            2: 3,
            3: 5,
        },
    }
}

def celery_init_app(app: Flask) -> Celery:
    class FlaskTask(Task):
        def __call__(self, *args: object, **kwargs: object) -> object:
            with app.app_context():
                return self.run(*args, **kwargs)
    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object(app.config['CELERY'])
    celery_app.set_default()
    app.extensions['celery'] = celery_app
    return celery_app

db.init_app(app)

celery = celery_init_app(app)

celery.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'worker.send_daily_reminder',
        'schedule': 20.0,
        'options': {'queue': 'periodic'}
    },
    'generate-monthly-reports': {
        'task': 'worker.generate_monthly_report',
        'schedule': 20.0,
        'options': {'queue': 'periodic'}
    },
    'cleanup-old-exports': {
        'task': 'worker.cleanup_old_exports',
        'schedule': 20.0,
        'options': {'queue': 'periodic'}
    }
}
celery.conf.imports = ['worker']

app.config['REDIS_URL'] = 'redis://localhost:6379/0'
try:
    redis_client = redis.Redis.from_url(app.config['REDIS_URL'])
    redis_client.ping()
    print("✅ Redis connected successfully")
except Exception as e:
    redis_client = None
    print(f"❌ Redis not available - caching disabled. Error: {str(e)}")

app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

CORS(
    app,
    supports_credentials=True,
    origins=['http://localhost:5173', 'http://127.0.0.1:5173'],
    resources={r"/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}}
)

@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({'error': 'Unauthorized'}), 401

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def get_cached_data(key):
    if redis_client:
        try:
            data = redis_client.get(key)
            return json.loads(data) if data else None
        except:
            return None
    return None

def set_cached_data(key, data, expiry=300):
    if redis_client:
        try:
            redis_client.setex(key, expiry, json.dumps(data))
        except:
            pass

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password') or not data.get('email') or not data.get('full_name'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        dob = None
        if data.get('dob'):
            try:
                dob = datetime.strptime(data['dob'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format'}), 400
        
        user = User(
            username=data['username'],
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            full_name=data['full_name'],
            qualification=data.get('qualification', ''),
            dob=dob
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': 'User registered successfully'}), 201
        
    except Exception as e:
        db.session.rollback()
        print(f"Registration error: {str(e)}")
        return jsonify({'error': 'Registration failed. Please try again.'}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data or not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Username and password are required'}), 400
        
        user = User.query.filter_by(username=data['username']).first()
        
        if user and check_password_hash(user.password_hash, data['password']):
            login_user(user, remember=True)
            return jsonify({
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'full_name': user.full_name,
                    'is_admin': user.is_admin
                }
            }), 200
        
        return jsonify({'error': 'Invalid username or password'}), 401
        
    except Exception as e:
        print(f"Login error: {str(e)}")
        return jsonify({'error': 'Login failed. Please try again.'}), 500

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logged out successfully'}), 200

@app.route('/api/current-user', methods=['GET'])
@login_required
def current_user_info():
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'full_name': current_user.full_name,
        'is_admin': current_user.is_admin
    }), 200

# Subject routes
@app.route('/api/subjects', methods=['GET', 'POST'])
@login_required
def subjects():
    if request.method == 'GET':
        subjects = Subject.query.all()
        subjects_data = [{
            'id': subject.id,
            'name': subject.name,
            'description': subject.description,
            'created_at': subject.created_at.isoformat(),
            'chapters_count': len(subject.chapters)
        } for subject in subjects]
        return jsonify(subjects_data), 200
    
    elif request.method == 'POST':
        if not current_user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        subject = Subject(
            name=data['name'],
            description=data.get('description', '')
        )
        
        db.session.add(subject)
        db.session.commit()
        
        return jsonify({'message': 'Subject created successfully'}), 201

@app.route('/api/subjects/<int:subject_id>', methods=['PUT', 'DELETE'])
@login_required
def subject_detail(subject_id):
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    subject = Subject.query.get_or_404(subject_id)
    
    if request.method == 'PUT':
        data = request.get_json()
        subject.name = data['name']
        subject.description = data.get('description', '')
        db.session.commit()
        
        return jsonify({'message': 'Subject updated successfully'}), 200
    
    elif request.method == 'DELETE':
        db.session.delete(subject)
        db.session.commit()
        
        return jsonify({'message': 'Subject deleted successfully'}), 200

@app.route('/api/subjects/<int:subject_id>', methods=['PUT'])
@login_required
def update_subject(subject_id):
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    subject = Subject.query.get_or_404(subject_id)
    data = request.get_json()
    subject.name = data['name']
    subject.description = data.get('description', '')
    db.session.commit()
    return jsonify({'message': 'Subject updated successfully'}), 200

# Chapter routes
@app.route('/api/subjects/<int:subject_id>/chapters', methods=['GET', 'POST', 'PUT'])
@login_required
def chapters(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    
    if request.method == 'GET':
        chapters_data = [{
            'id': chapter.id,
            'name': chapter.name,
            'description': chapter.description,
            'created_at': chapter.created_at.isoformat(),
            'quizzes_count': len(chapter.quizzes)
        } for chapter in subject.chapters]
        
        return jsonify(chapters_data), 200
    
    elif request.method == 'POST':
        if not current_user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        chapter = Chapter(
            subject_id=subject_id,
            name=data['name'],
            description=data.get('description', '')
        )
        
        db.session.add(chapter)
        db.session.commit()
        
        return jsonify({'message': 'Chapter created successfully'}), 201
    
    elif request.method == 'PUT':
        if not current_user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        data = request.get_json()
        chapter = Chapter.query.get(data['id'])
        if not chapter or chapter.subject_id != subject_id:
            return jsonify({'error': 'Chapter not found'}), 404
        chapter.name = data['name']
        chapter.description = data.get('description', '')
        db.session.commit()
        return jsonify({'message': 'Chapter updated successfully'}), 200

@app.route('/api/chapters/<int:chapter_id>', methods=['DELETE'])
@login_required
def delete_chapter(chapter_id):
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    chapter = Chapter.query.get_or_404(chapter_id)
    subject_id = chapter.subject_id
    db.session.delete(chapter)
    db.session.commit()
    return jsonify({'message': 'Chapter deleted successfully'}), 200

# Quiz routes
@app.route('/api/chapters/<int:chapter_id>/quizzes', methods=['GET', 'POST', 'PUT'])
@login_required
def quizzes(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    
    if request.method == 'GET':
        quizzes_data = []
        for quiz in chapter.quizzes:
            attempted = Score.query.filter_by(quiz_id=quiz.id, user_id=current_user.id).first() is not None
            quizzes_data.append({
                'id': quiz.id,
                'title': quiz.title,
                'date_of_quiz': quiz.date_of_quiz.isoformat(),
                'time_duration': quiz.time_duration,
                'remarks': quiz.remarks,
                'questions_count': len(quiz.questions),
                'chapter_name': quiz.chapter.name,
                'subject_name': quiz.chapter.subject.name,
                'attempted': attempted
            })
        return jsonify(quizzes_data), 200
    
    elif request.method == 'POST':
        if not current_user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        quiz = Quiz(
            chapter_id=chapter_id,
            title=data['title'],
            date_of_quiz=datetime.fromisoformat(data['date_of_quiz']),
            time_duration=data['time_duration'],
            remarks=data.get('remarks', '')
        )
        
        db.session.add(quiz)
        db.session.commit()
        
        return jsonify({'message': 'Quiz created successfully', 'quiz_id': quiz.id}), 201
    
    elif request.method == 'PUT':
        if not current_user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        data = request.get_json()
        quiz = Quiz.query.get(data['id'])
        if not quiz or quiz.chapter_id != chapter_id:
            return jsonify({'error': 'Quiz not found'}), 404
        quiz.title = data['title']
        quiz.date_of_quiz = datetime.fromisoformat(data['date_of_quiz'])
        quiz.time_duration = data['time_duration']
        quiz.remarks = data.get('remarks', '')
        db.session.commit()
        return jsonify({'message': 'Quiz updated successfully'}), 200

# Quiz detail route
@app.route('/api/quizzes/<int:quiz_id>', methods=['GET'])
@login_required
def quiz_detail(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    quiz_data = {
        'id': quiz.id,
        'title': quiz.title,
        'time_duration': quiz.time_duration,
        'date_of_quiz': quiz.date_of_quiz.isoformat(),
        'remarks': quiz.remarks,
        'chapter_name': quiz.chapter.name,
        'subject_name': quiz.chapter.subject.name,
        'questions_count': len(quiz.questions)
    }
    return jsonify(quiz_data), 200

# Question routes
@app.route('/api/quizzes/<int:quiz_id>/questions', methods=['GET', 'POST'])
@login_required
def questions(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    
    if request.method == 'GET':
        questions_data = [{
            'id': question.id,
            'question_statement': question.question_statement,
            'option1': question.option1,
            'option2': question.option2,
            'option3': question.option3,
            'option4': question.option4,
            'correct_option': question.correct_option if current_user.is_admin else None
        } for question in quiz.questions]
        
        return jsonify(questions_data), 200
    
    elif request.method == 'POST':
        if not current_user.is_admin:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        question = Question(
            quiz_id=quiz_id,
            question_statement=data['question_statement'],
            option1=data['option1'],
            option2=data['option2'],
            option3=data.get('option3', ''),
            option4=data.get('option4', ''),
            correct_option=data['correct_option']
        )
        
        db.session.add(question)
        db.session.commit()
        
        return jsonify({'message': 'Question added successfully'}), 201

# Individual question operations
@app.route('/api/questions/<int:question_id>', methods=['PUT', 'DELETE'])
@login_required
def question_detail(question_id):
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    question = Question.query.get_or_404(question_id)
    
    if request.method == 'PUT':
        data = request.get_json()
        question.question_statement = data['question_statement']
        question.option1 = data['option1']
        question.option2 = data['option2']
        question.option3 = data.get('option3', '')
        question.option4 = data.get('option4', '')
        question.correct_option = data['correct_option']
        
        db.session.commit()
        return jsonify({'message': 'Question updated successfully'}), 200
    
    elif request.method == 'DELETE':
        db.session.delete(question)
        db.session.commit()
        return jsonify({'message': 'Question deleted successfully'}), 200

# Quiz attempt route
@app.route('/api/quizzes/<int:quiz_id>/attempt', methods=['POST'])
@login_required
def attempt_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    data = request.get_json()
    answers = data['answers']  # Dictionary with question_id: selected_option
    time_taken = data.get('time_taken', 0)
    
    correct_answers = 0
    total_questions = len(quiz.questions)
    
    for question in quiz.questions:
        if str(question.id) in answers:
            if answers[str(question.id)] == question.correct_option:
                correct_answers += 1
    
    score = Score(
        quiz_id=quiz_id,
        user_id=current_user.id,
        total_scored=correct_answers,
        total_questions=total_questions,
        time_taken=time_taken
    )
    
    db.session.add(score)
    db.session.commit()
    
    return jsonify({
        'message': 'Quiz submitted successfully',
        'score': correct_answers,
        'total': total_questions,
        'percentage': (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    }), 200

# User scores route
@app.route('/api/my-scores', methods=['GET'])
@login_required
def my_scores():
    scores = Score.query.filter_by(user_id=current_user.id).all()
    scores_data = [{
        'id': score.id,
        'quiz_title': score.quiz.title,
        'chapter_name': score.quiz.chapter.name,
        'subject_name': score.quiz.chapter.subject.name,
        'score': score.total_scored,
        'total_questions': score.total_questions,
        'percentage': (score.total_scored / score.total_questions) * 100,
        'attempt_date': score.time_stamp_of_attempt.isoformat(),
        'time_taken': score.time_taken
    } for score in scores]
    
    return jsonify(scores_data), 200

# All scores route (admin only)
@app.route('/api/all-scores', methods=['GET'])
@login_required
def all_scores():
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    
    scores = Score.query.join(Quiz).join(Chapter).join(Subject).join(User).all()
    scores_data = [{
        'id': score.id,
        'user_id': score.user_id,
        'user_name': score.user.full_name,
        'user_email': score.user.email,
        'quiz_id': score.quiz_id,
        'quiz_title': score.quiz.title,
        'chapter_id': score.quiz.chapter_id,
        'chapter_name': score.quiz.chapter.name,
        'subject_id': score.quiz.chapter.subject_id,
        'subject_name': score.quiz.chapter.subject.name,
        'score': score.total_scored,
        'total_questions': score.total_questions,
        'percentage': (score.total_scored / score.total_questions) * 100 if score.total_questions > 0 else 0,
        'attempt_date': score.time_stamp_of_attempt.isoformat(),
        'time_taken': score.time_taken
    } for score in scores]
    
    return jsonify(scores_data), 200

# Dashboard stats
@app.route('/api/dashboard-stats', methods=['GET'])
@login_required
def dashboard_stats():
    if current_user.is_admin:
        stats = {
            'total_users': User.query.filter_by(is_admin=False).count(),
            'total_subjects': Subject.query.count(),
            'total_quizzes': Quiz.query.count(),
            'total_attempts': Score.query.count()
        }
    else:
        user_scores = Score.query.filter_by(user_id=current_user.id).all()
        stats = {
            'quizzes_attempted': len(user_scores),
            'average_score': sum(s.total_scored / s.total_questions * 100 for s in user_scores) / len(user_scores) if user_scores else 0,
            'total_subjects': Subject.query.count(),
            'total_quizzes': Quiz.query.count()
        }
    
    return jsonify(stats), 200

# Quiz delete route
@app.route('/api/quizzes/<int:quiz_id>', methods=['DELETE'])
@login_required
def delete_quiz(quiz_id):
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    quiz = Quiz.query.get_or_404(quiz_id)
    chapter_id = quiz.chapter_id
    subject_id = quiz.chapter.subject_id  # Fetch before deleting!
    db.session.delete(quiz)
    db.session.commit()
    return jsonify({'message': 'Quiz deleted successfully'}), 200

# User routes
@app.route('/api/users', methods=['GET'])
@login_required
def list_users():
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    users = User.query.filter_by(is_admin=False).all()
    users_data = [{
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'full_name': user.full_name,
        'qualification': user.qualification,
        'dob': user.dob.isoformat() if user.dob else None
    } for user in users]
    return jsonify(users_data), 200

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        return jsonify({'error': 'Cannot delete admin user'}), 400
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted successfully'}), 200

# Recent activity route
@app.route('/api/recent-activity', methods=['GET'])
@login_required
def recent_activity():
    if not current_user.is_admin:
        return jsonify({'error': 'Admin access required'}), 403
    attempts = Score.query.order_by(Score.time_stamp_of_attempt.desc()).limit(10).all()
    activity = [{
        'user': attempt.user.full_name,
        'quiz': attempt.quiz.title,
        'score': attempt.total_scored,
        'total_questions': attempt.total_questions,
        'percentage': (attempt.total_scored / attempt.total_questions) * 100 if attempt.total_questions else 0,
        'date': attempt.time_stamp_of_attempt.isoformat()
    } for attempt in attempts]
    return jsonify(activity), 200

# Export routes for Celery tasks
@app.route('/api/export-csv', methods=['POST'])
@login_required
def export_and_email_csv():
    """Generate CSV for current user and send via email (MailHog)"""
    from worker import export_user_quiz_data_sync
    user_id = current_user.id
    result = export_user_quiz_data_sync(user_id)
    if not isinstance(result, dict) or result.get('status') != 'success':
        return jsonify({'error': 'Failed to generate and send export'}), 500
    return jsonify({'message': 'CSV export sent to your email address.'}), 200

@app.route('/api/tasks/<task_id>', methods=['GET'])
@login_required
def get_task_status(task_id):
    from celery.result import AsyncResult
    task = AsyncResult(task_id)
    response = {
        'task_id': task_id,
        'status': task.status,
        'ready': task.ready()
    }
    if task.ready():
        if task.successful():
            result = task.result
            response['result'] = result
            if isinstance(result, dict) and 'filepath' in result:
                response['download_url'] = f'/api/exports/{task_id}'
        else:
            response['error'] = str(task.result)
    return jsonify(response), 200

@app.route('/api/exports/<task_id>', methods=['GET'])
@login_required
def download_export(task_id):
    from celery.result import AsyncResult
    import os
    task = AsyncResult(task_id)
    if not task.ready() or not task.successful():
        return jsonify({'error': 'Export not ready'}), 400
    result = task.result
    if not isinstance(result, dict) or 'filepath' not in result:
        return jsonify({'error': 'Invalid export result'}), 400
    if not os.path.exists(result['filepath']):
        return jsonify({'error': 'Export file not found'}), 404
    return send_file(
        result['filepath'],
        as_attachment=True,
        download_name=result['filename'],
        mimetype='text/csv'
    )

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    status = {
        'flask': 'healthy',
        'database': 'unknown',
        'redis': 'unknown'
    }
    try:
        db.session.execute('SELECT 1')
        status['database'] = 'healthy'
    except Exception as e:
        status['database'] = f'unhealthy: {str(e)}'
    try:
        if redis_client and redis_client.ping():
            status['redis'] = 'healthy'
        else:
            status['redis'] = 'unhealthy'
    except Exception as e:
        status['redis'] = f'unhealthy: {str(e)}'
    return jsonify(status), 200

# Initialize database and create admin user
def init_db():
    with app.app_context():
        db.create_all()
        # Create admin user if doesn't exist
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@quizmaster.com',
                password_hash=generate_password_hash('admin123'),
                full_name='Quiz Master Admin',
                qualification='MSc Computer Science',
                dob=datetime(1990, 1, 1),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created: username=admin, password=admin123")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000, host='0.0.0.0')