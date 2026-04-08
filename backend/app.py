import os
import sys
from datetime import timedelta

from flask import Flask, send_from_directory
from config import Config
from extensions import db, jwt, mail, cors, init_redis

def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    
    # Ensure instance folder exists
    os.makedirs(os.path.join(Config.BASE_DIR, 'instance'), exist_ok=True)
    os.makedirs(Config.EXPORT_DIR, exist_ok=True)
    
    # JWT config
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(seconds=app.config['JWT_ACCESS_TOKEN_EXPIRES'])
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})
    
    # Initialize Redis (non-blocking)
    init_redis(app)
    
    # Register routes
    from routes import register_routes
    register_routes(app)
    
    # Serve frontend (in production or dev)
    frontend_dist = os.path.join(os.path.dirname(Config.BASE_DIR), 'frontend', 'dist')
    
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        if path and os.path.exists(os.path.join(frontend_dist, path)):
            return send_from_directory(frontend_dist, path)
        return send_from_directory(frontend_dist, 'index.html')
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    return app

# ─── Celery Setup ─────────────────────────────────────────────

def make_celery(app=None):
    if app is None:
        app = create_app()
    
    try:
        from celery import Celery
        from celery.schedules import crontab
        
        celery = Celery(
            app.import_name,
            broker=app.config['CELERY_BROKER_URL'],
            backend=app.config['CELERY_RESULT_BACKEND']
        )
        
        celery.conf.update(app.config)
        
        # Scheduled tasks
        celery.conf.beat_schedule = {
            'daily-reminder': {
                'task': 'tasks.send_daily_reminders',
                'schedule': crontab(hour=8, minute=0),  # Every day at 8 AM
            },
            'monthly-report': {
                'task': 'tasks.send_monthly_report',
                'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 1st of every month at 9 AM
            },
        }
        
        class ContextTask(celery.Task):
            def __call__(self, *args, **kwargs):
                with app.app_context():
                    return self.run(*args, **kwargs)
        
        celery.Task = ContextTask
        
        # Register tasks
        @celery.task(name='tasks.send_daily_reminders')
        def daily_reminder_task():
            from tasks.daily_reminder import send_daily_reminders
            send_daily_reminders(app)
        
        @celery.task(name='tasks.send_monthly_report')
        def monthly_report_task():
            from tasks.monthly_report import generate_monthly_report
            generate_monthly_report(app)
        
        @celery.task(name='tasks.generate_csv_export')
        def csv_export_task(user_id):
            from tasks.csv_export import generate_csv_export_task
            return generate_csv_export_task(app, user_id)
        
        return celery
    except ImportError:
        print("⚠️  Celery not installed. Background jobs disabled.")
        return None

# ─── Run ──────────────────────────────────────────────────────

app = create_app()

try:
    celery = make_celery(app)
except Exception as e:
    print(f"⚠️  Celery setup failed: {e}. Background jobs disabled.")
    celery = None

if __name__ == '__main__':
    print("\n🏥 Hospital Management System - Backend Server")
    print("=" * 50)
    print(f"Server: http://localhost:5000")
    print(f"API Base: http://localhost:5000/api/")
    print("=" * 50)
    app.run(debug=True, port=5000)
