from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from flask_cors import CORS
from flask_caching import Cache
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import redis

db = SQLAlchemy()
jwt = JWTManager()
mail = Mail()
cors = CORS()
cache = Cache()
migrate = Migrate()
limiter = Limiter(key_func=get_remote_address, default_limits=[])
redis_client = None

def init_redis(app):
    global redis_client
    if app.config.get('SKIP_REDIS_INIT'):
        redis_client = None
        return None
    try:
        redis_client = redis.from_url(
            app.config['REDIS_URL'],
            decode_responses=True,
            socket_connect_timeout=1,
        )
        redis_client.ping()
        print("✅ Redis connected successfully")
    except Exception as e:
        print(f"⚠️  Redis not available: {e}. Caching will be disabled.")
        redis_client = None
    return redis_client
