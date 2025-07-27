from celery import Celery, Task
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import csv
import io
import tempfile
import os
from app import app

CELERY_CONFIG = {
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

def celery_init_app(app):
    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object(CELERY_CONFIG)
    celery_app.set_default()
    return celery_app

celery = celery_init_app(app)

CSV_EXPORT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'csv_exports')
os.makedirs(CSV_EXPORT_DIR, exist_ok=True)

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

@celery.task(bind=True, max_retries=3)
def send_daily_reminder(self):
    print("Task started: send_daily_reminder")
    from app import app
    with app.app_context():
        from models import db, User, Score
        try:
            since = datetime.utcnow() - timedelta(days=1)
            new_users = db.session.query(User).filter(
                User.created_at > since,
                User.is_admin == False,
                ~User.id.in_(db.session.query(Score.user_id))
            ).all()
            for user in new_users:
                send_reminder_email(user.email, user.full_name)
            return f"Sent reminders to {len(new_users)} users"
        except Exception as e:
            self.retry(exc=e, countdown=60)

@celery.task(bind=True, max_retries=3)
def generate_monthly_report(self):
    print("Task started: generate_monthly_report")
    from app import app
    with app.app_context():
        from models import db, User, Score
        try:
            report_date = datetime.utcnow().strftime('%B %Y')
            last_month = datetime.utcnow() - timedelta(days=30)
            user_ids = db.session.query(Score.user_id).filter(Score.time_stamp_of_attempt > last_month).distinct()
            users = db.session.query(User).filter(User.id.in_(user_ids), User.is_admin == False).all()
            for user in users:
                scores = Score.query.filter(
                    Score.user_id == user.id,
                    Score.time_stamp_of_attempt > last_month
                ).all()
                if scores:
                    report_html = generate_user_report_html(user, scores, report_date)
                    msg = MIMEMultipart('alternative')
                    msg['Subject'] = f"Your Monthly Quiz Report - {report_date}"
                    msg['From'] = 'reports@quizmaster.com'
                    msg['To'] = user.email
                    html_part = MIMEText(report_html, 'html')
                    msg.attach(html_part)
                    try:
                        with smtplib.SMTP('localhost', 1025) as server:
                            server.send_message(msg)
                        self.update_state(state='PROGRESS', meta={'current': user.id, 'total': len(users)})
                    except Exception as e:
                        print(f"Failed to send report to {user.email}: {str(e)}")
                        continue
            return {
                'status': 'completed',
                'users_processed': len(users),
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            self.retry(exc=e, countdown=60)

def export_user_quiz_data_sync(user_id):
    print("Task started: export_user_quiz_data_sync")
    from app import app
    with app.app_context():
        from models import db, User, Score
        try:
            user = User.query.get(user_id)
            if not user:
                raise ValueError(f"User {user_id} not found")
            scores = Score.query.filter_by(user_id=user_id).order_by(Score.time_stamp_of_attempt.desc()).all()
            if not scores:
                return {
                    'status': 'success',
                    'message': 'No quiz data to export',
                    'empty': True
                }
            output = io.StringIO()
            writer = csv.writer(output)
            output.write('\ufeff')
            writer.writerow([
                'Quiz ID', 'Quiz Title', 'Chapter', 'Subject',
                'Date Attempted', 'Score', 'Total Questions',
                'Percentage', 'Time Taken (seconds)'
            ])
            for score in scores:
                writer.writerow([
                    score.quiz_id,
                    score.quiz.title,
                    score.quiz.chapter.name,
                    score.quiz.chapter.subject.name,
                    score.time_stamp_of_attempt.strftime('%Y-%m-%d %H:%M:%S'),
                    score.total_scored,
                    score.total_questions,
                    round((score.total_scored / score.total_questions) * 100, 2) if score.total_questions else 0,
                    score.time_taken or 0
                ])
            csv_content = output.getvalue()
            output.close()
            filename = f"quiz_scores_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = os.path.join(CSV_EXPORT_DIR, filename)
            with open(filepath, 'w', encoding='utf-8-sig') as f:
                f.write(csv_content)
            msg = MIMEMultipart()
            msg['Subject'] = f"Your Quiz Data Export"
            msg['From'] = 'exports@quizmaster.com'
            msg['To'] = user.email
            body = f"Hi {user.full_name},\n\nAttached is your exported quiz data.\n\nBest regards,\nQuiz Master Team"
            msg.attach(MIMEText(body, 'plain'))
            with open(filepath, 'rb') as f:
                part = MIMEText(f.read().decode('utf-8-sig'), 'csv', 'utf-8')
                part.add_header('Content-Disposition', 'attachment', filename=filename)
                msg.attach(part)
            try:
                with smtplib.SMTP('localhost', 1025) as server:
                    server.send_message(msg)
            except Exception as e:
                print(f"Failed to send export email to {user.email}: {str(e)}")
            return {
                'status': 'success',
                'filepath': filepath,
                'filename': filename,
                'user_id': user_id,
                'records': len(scores),
                'generated_at': datetime.utcnow().isoformat(),
                'email_sent': True
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

@celery.task(bind=True, max_retries=3)
def export_user_quiz_data(self, user_id):
    result = export_user_quiz_data_sync(user_id)
    if result.get('status') == 'error':
        self.retry(exc=Exception(result['message']), countdown=60)
    return result

@celery.task
def cleanup_old_exports(days=1):
    print("Task started: cleanup_old_exports")
    temp_dir = tempfile.gettempdir()
    cutoff = datetime.now() - timedelta(days=days)
    for filename in os.listdir(temp_dir):
        if filename.startswith('quiz_scores_'):
            filepath = os.path.join(temp_dir, filename)
            if os.path.getmtime(filepath) < cutoff.timestamp():
                try:
                    os.remove(filepath)
                except Exception as e:
                    print(f"Failed to remove {filepath}: {str(e)}")
    return {'status': 'completed', 'removed': 'old_files'}

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib

def send_reminder_email(email, name):
    print(f"Sending reminder email to {email} ({name})")

    subject = "Don't forget to take your quiz!"
    body = f"""
    Hi {name},

    We noticed you haven't taken any quizzes yet. 
    There are new quizzes available for you right now on Quiz Master.

    Login and start your learning journey today!

    Best regards,  
    Quiz Master Team
    """

    msg = MIMEMultipart()
    msg['Subject'] = subject
    msg['From'] = 'reminders@quizmaster.com'
    msg['To'] = email
    msg.attach(MIMEText(body, 'plain'))

    try:
        with smtplib.SMTP('localhost', 1025) as server:
            server.send_message(msg)
        print(f"✅ Reminder email sent to {email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send reminder to {email}: {str(e)}")
        return False


def generate_user_report_html(user, scores, report_date):
    total_quizzes = len(scores)
    total_score = sum(score.total_scored for score in scores)
    total_questions = sum(score.total_questions for score in scores)
    average_percentage = (total_score / total_questions * 100) if total_questions > 0 else 0
    html = f"""
    <html>
    <head>
        <title>Monthly Quiz Report - {user.full_name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ background-color: #007bff; color: white; padding: 20px; text-align: center; }}
            .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
            .stat {{ text-align: center; padding: 15px; background-color: #f8f9fa; border-radius: 8px; }}
            .quiz-list {{ margin-top: 20px; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
            th {{ background-color: #f8f9fa; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Monthly Quiz Report</h1>
            <h2>{report_date}</h2>
        </div>
        <div class="stats">
            <div class="stat">
                <h3>Quizzes Taken</h3>
                <p>{total_quizzes}</p>
            </div>
            <div class="stat">
                <h3>Average Score</h3>
                <p>{round(average_percentage, 2)}%</p>
            </div>
        </div>
        <div class="quiz-list">
            <h3>Quiz Details</h3>
            <table>
                <thead>
                    <tr>
                        <th>Quiz</th>
                        <th>Date</th>
                        <th>Score</th>
                        <th>Percentage</th>
                    </tr>
                </thead>
                <tbody>
    """
    for score in scores:
        percentage = (score.total_scored / score.total_questions * 100) if score.total_questions > 0 else 0
        html += f"""
                    <tr>
                        <td>{score.quiz.title}</td>
                        <td>{score.time_stamp_of_attempt.strftime('%Y-%m-%d')}</td>
                        <td>{score.total_scored}/{score.total_questions}</td>
                        <td>{round(percentage, 2)}%</td>
                    </tr>
        """
    html += """
                </tbody>
            </table>
        </div>
    </body>
    </html>
    """
    return html