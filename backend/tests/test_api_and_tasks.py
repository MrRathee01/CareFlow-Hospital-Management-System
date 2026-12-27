from datetime import date
from unittest.mock import patch

from extensions import db
from models.appointment import Appointment
from tasks.daily_reminder import send_daily_reminders
from tasks.monthly_report import generate_monthly_report
from tests.conftest import get_auth_headers


def test_health_endpoint(client):
    res = client.get('/api/v1/health')
    assert res.status_code == 200
    data = res.get_json()
    assert data['database'] == 'up'
    assert data['status'] in ('healthy', 'degraded')


def test_validation_returns_422(client, seed_users):
    pat1_h = get_auth_headers(client, 'pat1_test')
    res = client.post(
        '/api/v1/patient/appointments',
        headers=pat1_h,
        json={'doctor_id': seed_users['doctor_id'], 'date': 'not-a-date', 'time': '99:99'},
    )
    assert res.status_code == 422
    assert res.get_json()['code'] == 'VALIDATION_ERROR'


def test_pagination_metadata(client, seed_users):
    admin_h = get_auth_headers(client, 'admin_test')
    res = client.get('/api/v1/admin/doctors?page=1&per_page=1', headers=admin_h)
    assert res.status_code == 200
    body = res.get_json()
    assert 'items' in body and 'pagination' in body
    assert body['pagination']['page'] == 1
    assert body['pagination']['per_page'] == 1
    assert body['pagination']['total'] >= 1


def test_celery_tasks_are_idempotent(app, seed_users):
    with app.app_context():
        appt = Appointment(
            patient_id=seed_users['pat1_id'],
            doctor_id=seed_users['doctor_id'],
            date=date.today(),
            time='09:30',
            status='Booked',
        )
        db.session.add(appt)
        db.session.commit()

    with patch('tasks.daily_reminder.send_email') as mock_reminder_mail:
        first = send_daily_reminders(app)
        second = send_daily_reminders(app)
        assert first == 1
        assert second == 0
        assert mock_reminder_mail.call_count == 1

    with patch('tasks.monthly_report.send_email') as mock_report_mail:
        first_rep = generate_monthly_report(app)
        second_rep = generate_monthly_report(app)
        assert first_rep == 1
        assert second_rep == 0
        assert mock_report_mail.call_count == 1
