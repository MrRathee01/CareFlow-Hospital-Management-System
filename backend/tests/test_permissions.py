import pytest
from extensions import db
from models.doctor import Doctor
from models.user import User
from tests.conftest import get_auth_headers


PROTECTED_ROUTES = [
    # Auth
    ('GET', '/api/v1/auth/me', {'admin', 'doctor', 'patient'}),
    # Admin
    ('GET', '/api/v1/admin/dashboard', {'admin'}),
    ('GET', '/api/v1/admin/doctors', {'admin'}),
    ('POST', '/api/v1/admin/doctors', {'admin'}),
    ('PUT', '/api/v1/admin/doctors/1', {'admin'}),
    ('DELETE', '/api/v1/admin/doctors/1', {'admin'}),
    ('PUT', '/api/v1/admin/doctors/1/restore', {'admin'}),
    ('DELETE', '/api/v1/admin/doctors/1/hard', {'admin'}),
    ('GET', '/api/v1/admin/patients', {'admin'}),
    ('PUT', '/api/v1/admin/patients/1', {'admin'}),
    ('DELETE', '/api/v1/admin/patients/1', {'admin'}),
    ('PUT', '/api/v1/admin/patients/1/restore', {'admin'}),
    ('DELETE', '/api/v1/admin/patients/1/hard', {'admin'}),
    ('GET', '/api/v1/admin/appointments', {'admin'}),
    ('PUT', '/api/v1/admin/appointments/1/status', {'admin'}),
    ('DELETE', '/api/v1/admin/appointments/1', {'admin'}),
    ('GET', '/api/v1/admin/departments', {'admin'}),
    ('POST', '/api/v1/admin/departments', {'admin'}),
    ('POST', '/api/v1/admin/trigger/reminders', {'admin'}),
    ('POST', '/api/v1/admin/trigger/reports', {'admin'}),
    # Doctor
    ('GET', '/api/v1/doctor/dashboard', {'doctor'}),
    ('GET', '/api/v1/doctor/appointments', {'doctor'}),
    ('PUT', '/api/v1/doctor/appointments/1/status', {'doctor'}),
    ('GET', '/api/v1/doctor/patients', {'doctor'}),
    ('GET', '/api/v1/doctor/patients/1/history', {'doctor'}),
    ('POST', '/api/v1/doctor/treatments', {'doctor'}),
    ('PUT', '/api/v1/doctor/treatments/1', {'doctor'}),
    ('GET', '/api/v1/doctor/availability', {'doctor'}),
    ('POST', '/api/v1/doctor/availability', {'doctor'}),
    # Patient
    ('GET', '/api/v1/patient/dashboard', {'patient'}),
    ('GET', '/api/v1/patient/profile', {'patient'}),
    ('PUT', '/api/v1/patient/profile', {'patient'}),
    ('GET', '/api/v1/patient/departments', {'patient'}),
    ('GET', '/api/v1/patient/doctors', {'patient'}),
    ('GET', '/api/v1/patient/doctors/1', {'patient'}),
    ('GET', '/api/v1/patient/appointments', {'patient'}),
    ('POST', '/api/v1/patient/appointments', {'patient'}),
    ('PUT', '/api/v1/patient/appointments/1', {'patient'}),
    ('DELETE', '/api/v1/patient/appointments/1', {'patient'}),
    ('GET', '/api/v1/patient/history', {'patient'}),
    # Appointment & Export
    ('GET', '/api/v1/appointments/1', {'admin', 'doctor', 'patient'}),
    ('GET', '/api/v1/export/csv', {'patient'}),
    ('POST', '/api/v1/export/csv/async', {'patient'}),
]


@pytest.mark.parametrize('method,path,_roles', PROTECTED_ROUTES)
def test_protected_routes_require_auth(client, method, path, _roles):
    res = client.open(path, method=method)
    assert res.status_code == 401


@pytest.mark.parametrize('method,path,allowed_roles', PROTECTED_ROUTES)
def test_wrong_role_gets_403_on_every_protected_route(client, seed_users, method, path, allowed_roles):
    tokens = {
        'admin': get_auth_headers(client, 'admin_test'),
        'doctor': get_auth_headers(client, 'doc_test'),
        'patient': get_auth_headers(client, 'pat1_test'),
    }
    for role, headers in tokens.items():
        if role not in allowed_roles:
            res = client.open(path, method=method, headers=headers, json={})
            assert res.status_code == 403, f'{method} {path} as {role} returned {res.status_code}'


def test_cross_user_ownership_checks(app, client, seed_users):
    pat1_h = get_auth_headers(client, 'pat1_test')
    pat2_h = get_auth_headers(client, 'pat2_test')
    doc1_h = get_auth_headers(client, 'doc_test')
    admin_h = get_auth_headers(client, 'admin_test')

    # Create a second doctor to test cross-doctor isolation
    with app.app_context():
        doc2_u = User(username='doc2_test', email='doc2@hms.test', role='doctor')
        doc2_u.set_password('Password123!')
        db.session.add(doc2_u)
        db.session.flush()
        db.session.add(Doctor(user_id=doc2_u.id, name='Dr. Bob', specialization='Neurology'))
        db.session.commit()
    doc2_h = get_auth_headers(client, 'doc2_test')

    # Patient 1 books appointment with Doctor 1
    book_res = client.post(
        '/api/v1/patient/appointments',
        headers=pat1_h,
        json={'doctor_id': seed_users['doctor_id'], 'date': seed_users['tomorrow'], 'time': '10:00'},
    )
    assert book_res.status_code == 201
    appt_id = book_res.get_json()['appointment']['id']

    # Patient 2 cannot view, reschedule, or cancel Patient 1's appointment
    assert client.get(f'/api/v1/appointments/{appt_id}', headers=pat2_h).status_code == 403
    assert client.put(
        f'/api/v1/patient/appointments/{appt_id}',
        headers=pat2_h,
        json={'date': seed_users['tomorrow'], 'time': '11:00'},
    ).status_code == 404
    assert client.delete(f'/api/v1/patient/appointments/{appt_id}', headers=pat2_h).status_code == 404

    # Doctor 2 cannot view, update status, or add treatment for Doctor 1's appointment
    assert client.get(f'/api/v1/appointments/{appt_id}', headers=doc2_h).status_code == 403
    assert client.put(
        f'/api/v1/doctor/appointments/{appt_id}/status',
        headers=doc2_h,
        json={'status': 'Completed'},
    ).status_code == 404
    assert client.post(
        '/api/v1/doctor/treatments',
        headers=doc2_h,
        json={'appointment_id': appt_id, 'diagnosis': 'Test'},
    ).status_code == 404

    # Owner patient, assigned doctor, and admin succeed
    assert client.get(f'/api/v1/appointments/{appt_id}', headers=pat1_h).status_code == 200
    assert client.get(f'/api/v1/appointments/{appt_id}', headers=doc1_h).status_code == 200
    assert client.get(f'/api/v1/appointments/{appt_id}', headers=admin_h).status_code == 200
