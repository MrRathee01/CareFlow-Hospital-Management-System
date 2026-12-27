import os
import sys

os.environ['HMS_SKIP_MODULE_APP'] = '1'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from datetime import date, timedelta

from app import create_app
from extensions import db, limiter
from models.availability import Availability
from models.department import Department
from models.doctor import Doctor
from models.patient import Patient
from models.user import User
from utils.cache import reset_local_idempotency_keys


@pytest.fixture()
def app(tmp_path):
    db_file = tmp_path / 'test_hms.db'
    test_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_file}',
        'SQLALCHEMY_ENGINE_OPTIONS': {'connect_args': {'check_same_thread': False}},
        'CACHE_TYPE': 'SimpleCache',
        'SKIP_REDIS_INIT': True,
        'RATELIMIT_STORAGE_URI': 'memory://',
        'MAIL_SUPPRESS_SEND': True,
        'JWT_SECRET_KEY': 'test-secret-key-for-pytest-only',
        'EXPORT_DIR': str(tmp_path / 'exports'),
    })
    reset_local_idempotency_keys()
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def seed_users(app):
    with app.app_context():
        dept = Department(name='Cardiology', description='Heart care')
        db.session.add(dept)
        db.session.flush()

        admin = User(username='admin_test', email='admin@hms.test', role='admin')
        admin.set_password('Password123!')
        db.session.add(admin)

        doc_user = User(username='doc_test', email='doc@hms.test', role='doctor')
        doc_user.set_password('Password123!')
        db.session.add(doc_user)
        db.session.flush()

        doctor = Doctor(
            user_id=doc_user.id,
            name='Dr. Alice',
            specialization='Cardiology',
            department_id=dept.id,
            experience_years=8,
        )
        db.session.add(doctor)
        db.session.flush()

        tomorrow = date.today() + timedelta(days=1)
        avail = Availability(
            doctor_id=doctor.id,
            date=tomorrow,
            start_time='09:00',
            end_time='17:00',
        )
        db.session.add(avail)

        pat1_user = User(username='pat1_test', email='pat1@hms.test', role='patient')
        pat1_user.set_password('Password123!')
        db.session.add(pat1_user)
        db.session.flush()
        pat1 = Patient(user_id=pat1_user.id, name='Patient One', phone='1111111111')
        db.session.add(pat1)

        pat2_user = User(username='pat2_test', email='pat2@hms.test', role='patient')
        pat2_user.set_password('Password123!')
        db.session.add(pat2_user)
        db.session.flush()
        pat2 = Patient(user_id=pat2_user.id, name='Patient Two', phone='2222222222')
        db.session.add(pat2)

        db.session.commit()

        return {
            'admin_id': admin.id,
            'doctor_user_id': doc_user.id,
            'doctor_id': doctor.id,
            'pat1_user_id': pat1_user.id,
            'pat1_id': pat1.id,
            'pat2_user_id': pat2_user.id,
            'pat2_id': pat2.id,
            'tomorrow': tomorrow.isoformat(),
        }


def get_auth_headers(client, username, password='Password123!'):
    res = client.post('/api/v1/auth/login', json={'username': username, 'password': password})
    assert res.status_code == 200, res.get_json()
    token = res.get_json()['token']
    return {'Authorization': f'Bearer {token}'}
