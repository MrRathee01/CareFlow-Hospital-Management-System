import json
import logging
import os
import sys
import time
import uuid
from datetime import timedelta

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from flask import Flask, g, jsonify, request, send_from_directory
from sqlalchemy import text
from werkzeug.exceptions import HTTPException

from config import Config
from extensions import cache, cors, db, init_redis, jwt, limiter, mail, migrate


class JsonFormatter(logging.Formatter):
    """Format log records as single-line JSON for structured log aggregation."""

    def format(self, record):
        payload = {
            'timestamp': self.formatTime(record, self.datefmt),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
        }
        for attr in ('request_id', 'method', 'path', 'status', 'duration_ms', 'user_id'):
            if hasattr(record, attr):
                payload[attr] = getattr(record, attr)
        if record.exc_info:
            payload['exception'] = self.formatException(record.exc_info)
        return json.dumps(payload)


def configure_logging(app):
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO)
    app.logger.handlers = [handler]
    app.logger.setLevel(logging.INFO)


def register_error_handlers(app):
    """Return consistent JSON error payloads across all HTTP & validation errors."""

    @app.errorhandler(HTTPException)
    def handle_http_exception(err):
        return jsonify({
            'error': err.description or err.name,
            'code': err.name.upper().replace(' ', '_'),
            'status': err.code,
        }), err.code

    @app.errorhandler(429)
    def handle_rate_limit(err):
        return jsonify({
            'error': 'Rate limit exceeded. Please try again later.',
            'code': 'RATE_LIMIT_EXCEEDED',
            'status': 429,
        }), 429

    @app.errorhandler(Exception)
    def handle_unexpected_exception(err):
        app.logger.exception('Unhandled server error: %s', err)
        return jsonify({
            'error': 'Internal server error',
            'code': 'INTERNAL_SERVER_ERROR',
            'status': 500,
        }), 500


def create_app(config_overrides=None):
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    configure_logging(app)

    os.makedirs(os.path.join(Config.BASE_DIR, 'instance'), exist_ok=True)
    os.makedirs(app.config.get('EXPORT_DIR', Config.EXPORT_DIR), exist_ok=True)

    expires = app.config['JWT_ACCESS_TOKEN_EXPIRES']
    if isinstance(expires, int):
        app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(seconds=expires)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    mail.init_app(app)

    allowed_origins = os.environ.get(
        'CORS_ORIGINS',
        'http://localhost:5173,http://localhost:8080,http://127.0.0.1:5000',
    ).split(',')
    cors.init_app(app, resources={r"/api/*": {"origins": allowed_origins}})

    # Caching (Redis if configured/available, else SimpleCache)
    if 'CACHE_TYPE' not in app.config:
        app.config['CACHE_TYPE'] = 'RedisCache'
        app.config['CACHE_REDIS_URL'] = app.config['REDIS_URL']
        app.config['CACHE_DEFAULT_TIMEOUT'] = 300
    cache.init_app(app)

    # Initialize Redis for manual operations (non-blocking)
    redis_conn = init_redis(app)

    # Rate limiting (Redis-backed when available, memory fallback otherwise)
    if 'RATELIMIT_STORAGE_URI' not in app.config:
        app.config['RATELIMIT_STORAGE_URI'] = (
            app.config['REDIS_URL'] if redis_conn is not None else 'memory://'
        )
    limiter.init_app(app)

    register_error_handlers(app)

    @app.before_request
    def start_request_timer():
        g.request_id = request.headers.get('X-Request-ID', str(uuid.uuid4())[:8])
        g.start_time = time.perf_counter()

    @app.after_request
    def log_request(response):
        duration_ms = round((time.perf_counter() - getattr(g, 'start_time', time.perf_counter())) * 1000, 2)
        response.headers['X-Request-ID'] = getattr(g, 'request_id', '')
        if not request.path.startswith('/assets/'):
            app.logger.info(
                'http_request',
                extra={
                    'request_id': getattr(g, 'request_id', ''),
                    'method': request.method,
                    'path': request.path,
                    'status': response.status_code,
                    'duration_ms': duration_ms,
                },
            )
        return response

    @app.route('/health', methods=['GET'])
    @app.route('/api/v1/health', methods=['GET'])
    def health_check():
        db_ok = False
        redis_ok = False
        try:
            db.session.execute(text('SELECT 1'))
            db_ok = True
        except Exception as exc:
            app.logger.error('Healthcheck DB failure: %s', exc)

        try:
            from extensions import redis_client
            if redis_client is not None:
                redis_client.ping()
                redis_ok = True
        except Exception:
            redis_ok = False

        status_code = 200 if db_ok else 503
        return jsonify({
            'status': 'healthy' if db_ok else 'degraded',
            'database': 'up' if db_ok else 'down',
            'redis': 'up' if redis_ok else 'down',
        }), status_code

    # Register versioned & legacy routes
    from routes import register_routes
    register_routes(app)

    # Serve frontend (in production or dev)
    frontend_dist = os.path.join(os.path.dirname(Config.BASE_DIR), 'frontend', 'dist')

    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        if path and os.path.exists(os.path.join(frontend_dist, path)):
            return send_from_directory(frontend_dist, path)
        if os.path.exists(os.path.join(frontend_dist, 'index.html')):
            return send_from_directory(frontend_dist, 'index.html')
        return jsonify({'message': 'CareFlow HMS API running'}), 200

    # Create tables automatically only when not using Alembic migrations in tests/dev
    if not app.config.get('SKIP_CREATE_ALL', False):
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
            backend=app.config['CELERY_RESULT_BACKEND'],
        )

        celery_conf = {k: v for k, v in app.config.items() if not k.startswith('CELERY_')}
        celery.conf.update(celery_conf)

        celery.conf.beat_schedule = {
            'daily-reminder': {
                'task': 'tasks.send_daily_reminders',
                'schedule': crontab(hour=8, minute=0),
            },
            'monthly-report': {
                'task': 'tasks.send_monthly_report',
                'schedule': crontab(day_of_month=1, hour=9, minute=0),
            },
        }

        class ContextTask(celery.Task):
            def __call__(self, *args, **kwargs):
                with app.app_context():
                    return self.run(*args, **kwargs)

        celery.Task = ContextTask

        @celery.task(
            name='tasks.send_daily_reminders',
            bind=True,
            autoretry_for=(Exception,),
            retry_backoff=True,
            retry_backoff_max=600,
            max_retries=3,
        )
        def daily_reminder_task(self):
            from tasks.daily_reminder import send_daily_reminders
            return send_daily_reminders(app)

        @celery.task(
            name='tasks.send_monthly_report',
            bind=True,
            autoretry_for=(Exception,),
            retry_backoff=True,
            retry_backoff_max=600,
            max_retries=3,
        )
        def monthly_report_task(self):
            from tasks.monthly_report import generate_monthly_report
            return generate_monthly_report(app)

        @celery.task(
            name='tasks.generate_csv_export',
            bind=True,
            autoretry_for=(Exception,),
            retry_backoff=True,
            retry_backoff_max=300,
            max_retries=3,
        )
        def csv_export_task(self, user_id):
            from tasks.csv_export import generate_csv_export_task
            return generate_csv_export_task(app, user_id)

        return celery
    except ImportError:
        print("⚠️  Celery not installed. Background jobs disabled.")
        return None


# ─── Run ──────────────────────────────────────────────────────

if os.environ.get('HMS_SKIP_MODULE_APP', '0') != '1':
    app = create_app()
    try:
        celery = make_celery(app)
    except Exception as e:
        print(f"⚠️  Celery setup failed: {e}. Background jobs disabled.")
        celery = None
else:
    app = None
    celery = None

if __name__ == '__main__':
    print("\n🏥 CareFlow Hospital Management System - Backend Server")
    print("=" * 50)
    print("Server: http://localhost:5000")
    print("API Base: http://localhost:5000/api/v1/")
    print("=" * 50)
    app.run(debug=True, port=5000)
