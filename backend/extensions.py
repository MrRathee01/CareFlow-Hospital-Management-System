from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from flask_cors import CORS
import redis

db = SQLAlchemy()
jwt = JWTManager()
mail = Mail()
cors = CORS()
redis_client = None

def init_redis(app):
    global redis_client
    try:
        redis_client = redis.from_url(app.config['REDIS_URL'], decode_responses=True)
        redis_client.ping()
        print("✅ Redis connected successfully")
    except Exception as e:
        print(f"⚠️  Redis not available: {e}. Caching will be disabled.")
        redis_client = None
    return redis_client
