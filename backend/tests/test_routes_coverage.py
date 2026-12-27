from datetime import date, timedelta
from tests.conftest import get_auth_headers


def test_auth_register_me_and_time(client, seed_users):
    reg_res = client.post(
        '/api/v1/auth/register',
        json={
            'username': 'new_pat',
            'email': 'new_pat@hms.test',
            'password': 'Password123!',
            'name': 'New Patient',
        },
    )
    assert reg_res.status_code == 201
    token = reg_res.get_json()['token']
    headers = {'Authorization': f'Bearer {token}'}

    me_res = client.get('/api/v1/auth/me', headers=headers)
    assert me_res.status_code == 200
    assert me_res.get_json()['user']['username'] == 'new_pat'

    time_res = client.get('/api/v1/auth/time')
    assert time_res.status_code == 200
    assert 'time' in time_res.get_json()


def test_admin_crud_lifecycle(client, seed_users):
    admin_h = get_auth_headers(client, 'admin_test')

    # Departments
    assert client.get('/api/v1/admin/departments', headers=admin_h).status_code == 200
    dept_res = client.post(
        '/api/v1/admin/departments',
        headers=admin_h,
        json={'name': 'Orthopedics', 'description': 'Bone care'},
    )
    assert dept_res.status_code == 201
    dept_id = dept_res.get_json()['department']['id']

    # Add, update, blacklist, restore doctor
    add_doc = client.post(
        '/api/v1/admin/doctors',
        headers=admin_h,
        json={
            'username': 'dr_ortho',
            'email': 'ortho@hms.test',
            'password': 'Password123!',
            'name': 'Dr. Ortho',
            'specialization': 'Orthopedics',
            'department_id': dept_id,
        },
    )
    assert add_doc.status_code == 201
    doc_id = add_doc.get_json()['doctor']['id']

    assert client.put(f'/api/v1/admin/doctors/{doc_id}', headers=admin_h, json={'phone': '9999999999'}).status_code == 200
    assert client.delete(f'/api/v1/admin/doctors/{doc_id}', headers=admin_h).status_code == 200
    assert client.put(f'/api/v1/admin/doctors/{doc_id}/restore', headers=admin_h).status_code == 200

    # Patient search, update, blacklist, restore
    assert client.get('/api/v1/admin/patients?search=Patient', headers=admin_h).status_code == 200
    pat_id = seed_users['pat1_id']
    assert client.put(f'/api/v1/admin/patients/{pat_id}', headers=admin_h, json={'address': '123 Main St'}).status_code == 200
    assert client.delete(f'/api/v1/admin/patients/{pat_id}', headers=admin_h).status_code == 200
    assert client.put(f'/api/v1/admin/patients/{pat_id}/restore', headers=admin_h).status_code == 200


def test_doctor_and_patient_end_to_end_clinical_flow(client, seed_users):
    doc_h = get_auth_headers(client, 'doc_test')
    pat_h = get_auth_headers(client, 'pat1_test')

    # Doctor sets availability
    day_after = (date.today() + timedelta(days=2)).isoformat()
    avail_res = client.post(
        '/api/v1/doctor/availability',
        headers=doc_h,
        json={'slots': [{'date': day_after, 'start_time': '09:00', 'end_time': '13:00'}]},
    )
    assert avail_res.status_code == 200
    assert len(client.get('/api/v1/doctor/availability', headers=doc_h).get_json()) >= 1

    # Patient searches departments & doctors, updates profile, books appointment
    assert client.get('/api/v1/patient/departments', headers=pat_h).status_code == 200
    assert client.get('/api/v1/patient/doctors?search=Alice', headers=pat_h).status_code == 200
    assert client.get(f"/api/v1/patient/doctors/{seed_users['doctor_id']}", headers=pat_h).status_code == 200
    assert client.put('/api/v1/patient/profile', headers=pat_h, json={'blood_group': 'O+'}).status_code == 200

    book_res = client.post(
        '/api/v1/patient/appointments',
        headers=pat_h,
        json={'doctor_id': seed_users['doctor_id'], 'date': day_after, 'time': '10:00'},
    )
    assert book_res.status_code == 201
    appt_id = book_res.get_json()['appointment']['id']

    # Doctor adds and updates treatment (auto-completes appointment)
    treat_res = client.post(
        '/api/v1/doctor/treatments',
        headers=doc_h,
        json={'appointment_id': appt_id, 'diagnosis': 'Seasonal Flu', 'prescription': 'Rest'},
    )
    assert treat_res.status_code == 201
    treat_id = treat_res.get_json()['treatment']['id']

    assert client.put(
        f'/api/v1/doctor/treatments/{treat_id}',
        headers=doc_h,
        json={'notes': 'Hydrate well'},
    ).status_code == 200

    # Doctor views patient history; patient views history & exports CSV
    assert client.get(f"/api/v1/doctor/patients/{seed_users['pat1_id']}/history", headers=doc_h).status_code == 200
    hist_res = client.get('/api/v1/patient/history', headers=pat_h)
    assert hist_res.status_code == 200
    assert len(hist_res.get_json()) == 1

    csv_res = client.get('/api/v1/export/csv', headers=pat_h)
    assert csv_res.status_code == 200
    assert b'Seasonal Flu' in csv_res.data


def test_dashboards_and_csv_export_task(app, client, seed_users):
    from unittest.mock import patch
    from tasks.csv_export import generate_csv_export_task

    admin_h = get_auth_headers(client, 'admin_test')
    doc_h = get_auth_headers(client, 'doc_test')
    pat_h = get_auth_headers(client, 'pat1_test')

    assert client.get('/api/v1/admin/dashboard', headers=admin_h).status_code == 200
    assert client.get('/api/v1/doctor/dashboard', headers=doc_h).status_code == 200
    assert client.get('/api/v1/doctor/appointments?period=week', headers=doc_h).status_code == 200
    assert client.get('/api/v1/doctor/patients', headers=doc_h).status_code == 200
    assert client.get('/api/v1/patient/dashboard', headers=pat_h).status_code == 200
    assert client.get('/api/v1/patient/profile', headers=pat_h).status_code == 200
    assert client.get('/api/v1/patient/appointments', headers=pat_h).status_code == 200

    with patch('tasks.csv_export.send_email') as mock_mail:
        filepath = generate_csv_export_task(app, seed_users['pat1_user_id'])
        assert filepath is not None
        assert mock_mail.call_count == 1
