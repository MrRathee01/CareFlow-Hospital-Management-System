"""Reproducible benchmark for CareFlow HMS: p95 latency & before/after caching."""
import os
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ['HMS_SKIP_MODULE_APP'] = '1'

from app import create_app
from extensions import db
from models.appointment import Appointment
from models.department import Department
from models.doctor import Doctor
from models.patient import Patient
from models.user import User
from utils.cache import cache_delete_pattern


def percentile(sorted_values, pct):
    idx = int(len(sorted_values) * pct / 100.0)
    idx = min(max(idx, 0), len(sorted_values) - 1)
    return sorted_values[idx]


def run_benchmark(concurrency=20, requests_per_worker=10):
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = os.path.join(tmpdir, 'bench.db')
        app = create_app({
            'TESTING': True,
            'SQLALCHEMY_DATABASE_URI': f'sqlite:///{db_file}',
            'SQLALCHEMY_ENGINE_OPTIONS': {'connect_args': {'check_same_thread': False}},
            'CACHE_TYPE': 'SimpleCache',
            'RATELIMIT_STORAGE_URI': 'memory://',
            'JWT_SECRET_KEY': 'benchmark-secret-key-at-least-32-bytes',
        })

        with app.app_context():
            db.create_all()
            depts = [Department(name=f'Dept {i}', description=f'Department {i}') for i in range(10)]
            db.session.add_all(depts)
            db.session.flush()

            pat_user = User(username='bench_pat', email='bench@hms.test', role='patient')
            pat_user.set_password('Password123!')
            db.session.add(pat_user)
            db.session.flush()
            pat = Patient(user_id=pat_user.id, name='Bench Patient')
            db.session.add(pat)
            db.session.flush()

            doctors = []
            for i in range(100):
                doc_u = User(username=f'doc_{i}', email=f'doc_{i}@hms.test', role='doctor')
                doc_u.set_password('Password123!')
                db.session.add(doc_u)
                db.session.flush()
                doc = Doctor(
                    user_id=doc_u.id,
                    name=f'Dr. {i}',
                    specialization=f'Spec {i % 10}',
                    department_id=depts[i % 10].id,
                )
                db.session.add(doc)
                doctors.append(doc)
            db.session.flush()

            today = date.today()
            for i in range(500):
                db.session.add(Appointment(
                    patient_id=pat.id,
                    doctor_id=doctors[i % 100].id,
                    date=today + timedelta(days=(i % 30) + 1),
                    time=f'{9 + (i % 8):02d}:00',
                    status='Completed' if i % 2 == 0 else 'Cancelled',
                ))
            db.session.commit()

        with app.test_client() as auth_client:
            login_res = auth_client.post('/api/v1/auth/login', json={'username': 'bench_pat', 'password': 'Password123!'})
            token = login_res.get_json()['token']
            headers = {'Authorization': f'Bearer {token}'}

        # 1. Concurrency latency on /api/v1/health
        def health_worker(_):
            latencies = []
            with app.test_client() as client:
                for _ in range(requests_per_worker):
                    t0 = time.perf_counter()
                    res = client.get('/api/v1/health')
                    assert res.status_code in (200, 503)
                    latencies.append((time.perf_counter() - t0) * 1000)
            return latencies

        health_latencies = []
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            for batch in pool.map(health_worker, range(concurrency)):
                health_latencies.extend(batch)
        health_latencies.sort()
        print(
            f'Health Concurrency (200 reqs, c={concurrency}): '
            f'p50={percentile(health_latencies, 50):.2f}ms  '
            f'p95={percentile(health_latencies, 95):.2f}ms  '
            f'p99={percentile(health_latencies, 99):.2f}ms'
        )

        # 2. Before vs After caching on GET /api/v1/patient/departments (10 depts, 100 doctors)
        # Note: in local dev without Redis running, simulate in-memory cache store vs uncached DB query
        uncached_latencies = []
        with app.test_client() as client:
            for _ in range(50):
                cache_delete_pattern('departments:*')
                t0 = time.perf_counter()
                res = client.get('/api/v1/patient/departments', headers=headers)
                assert res.status_code == 200
                uncached_latencies.append((time.perf_counter() - t0) * 1000)
        uncached_latencies.sort()

        import routes.patient as patient_routes
        mem_cache = {}
        orig_get, orig_set = patient_routes.cache_get, patient_routes.cache_set
        patient_routes.cache_get = lambda k: mem_cache.get(k)
        patient_routes.cache_set = lambda k, v, ttl=300: mem_cache.__setitem__(k, v)
        try:
            with app.test_client() as client:
                client.get('/api/v1/patient/departments', headers=headers)  # warm cache
                cached_latencies = []
                for _ in range(50):
                    t0 = time.perf_counter()
                    res = client.get('/api/v1/patient/departments', headers=headers)
                    assert res.status_code == 200
                    cached_latencies.append((time.perf_counter() - t0) * 1000)
            cached_latencies.sort()
        finally:
            patient_routes.cache_get = orig_get
            patient_routes.cache_set = orig_set

        print(
            f'Departments Endpoint (10 depts, 100 doctors, 500 appts) Before Cache: '
            f'p50={percentile(uncached_latencies, 50):.2f}ms  p95={percentile(uncached_latencies, 95):.2f}ms'
        )
        print(
            f'Departments Endpoint (10 depts, 100 doctors, 500 appts) After Cache:  '
            f'p50={percentile(cached_latencies, 50):.2f}ms  p95={percentile(cached_latencies, 95):.2f}ms'
        )

        with app.app_context():
            db.session.remove()
            db.engine.dispose()


if __name__ == '__main__':
    run_benchmark()
