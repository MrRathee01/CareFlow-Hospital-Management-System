from concurrent.futures import ThreadPoolExecutor
from models.appointment import Appointment
from tests.conftest import get_auth_headers


def test_booking_reschedule_and_cancel_frees_slot_for_other_patient(client, seed_users):
    pat1_h = get_auth_headers(client, 'pat1_test')
    pat2_h = get_auth_headers(client, 'pat2_test')

    # Patient 1 books 11:00
    res = client.post(
        '/api/v1/patient/appointments',
        headers=pat1_h,
        json={
            'doctor_id': seed_users['doctor_id'],
            'date': seed_users['tomorrow'],
            'time': '11:00',
        },
    )
    assert res.status_code == 201
    appt_id = res.get_json()['appointment']['id']

    # Patient 1 reschedules 11:00 -> 12:00
    res_put = client.put(
        f'/api/v1/patient/appointments/{appt_id}',
        headers=pat1_h,
        json={'date': seed_users['tomorrow'], 'time': '12:00'},
    )
    assert res_put.status_code == 200
    assert res_put.get_json()['appointment']['time'] == '12:00'

    # Old slot (11:00) is now freed so Patient 2 can book it
    res_pat2_old = client.post(
        '/api/v1/patient/appointments',
        headers=pat2_h,
        json={
            'doctor_id': seed_users['doctor_id'],
            'date': seed_users['tomorrow'],
            'time': '11:00',
        },
    )
    assert res_pat2_old.status_code == 201

    # Patient 1 cancels 12:00
    res_del = client.delete(f'/api/v1/patient/appointments/{appt_id}', headers=pat1_h)
    assert res_del.status_code == 200

    # Partial unique index only blocks status='Booked', so Patient 2 can now book 12:00
    res_rebook = client.post(
        '/api/v1/patient/appointments',
        headers=pat2_h,
        json={
            'doctor_id': seed_users['doctor_id'],
            'date': seed_users['tomorrow'],
            'time': '12:00',
        },
    )
    assert res_rebook.status_code == 201


def test_concurrent_booking_allows_only_one_winner(app, client, seed_users):
    pat1_h = get_auth_headers(client, 'pat1_test')
    pat2_h = get_auth_headers(client, 'pat2_test')

    payload = {
        'doctor_id': seed_users['doctor_id'],
        'date': seed_users['tomorrow'],
        'time': '14:00',
    }

    def attempt_book(headers):
        with app.test_client() as thread_client:
            return thread_client.post('/api/v1/patient/appointments', headers=headers, json=payload).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(attempt_book, pat1_h)
        f2 = pool.submit(attempt_book, pat2_h)
        statuses = sorted([f1.result(), f2.result()])

    assert statuses == [201, 409]
    with app.app_context():
        booked_count = Appointment.query.filter_by(
            doctor_id=seed_users['doctor_id'],
            time='14:00',
            status='Booked',
        ).count()
        assert booked_count == 1
