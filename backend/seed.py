"""Seed the database with admin user, departments, and sample data"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from extensions import db
from models.user import User
from models.department import Department
from models.doctor import Doctor
from models.patient import Patient
from models.availability import Availability
from models.appointment import Appointment
from models.treatment import Treatment
from datetime import date, timedelta

def seed():
    app = create_app()
    with app.app_context():
        # Drop and recreate all tables
        db.drop_all()
        db.create_all()
        print("✅ Database tables created")
        
        # ─── Admin User ──────────────────────────────────────────
        admin_user = User(
            username='admin',
            email='admin@hospital.com',
            role='admin'
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        print("✅ Admin user created (admin / admin123)")
        
        # ─── Departments ─────────────────────────────────────────
        departments_data = [
            {'name': 'Cardiology', 'description': 'Heart and cardiovascular system disorders'},
            {'name': 'Neurology', 'description': 'Brain and nervous system disorders'},
            {'name': 'Orthopedics', 'description': 'Musculoskeletal system, bones and joints'},
            {'name': 'Dermatology', 'description': 'Skin, hair, and nail conditions'},
            {'name': 'Pediatrics', 'description': 'Medical care for infants, children, and adolescents'},
            {'name': 'Ophthalmology', 'description': 'Eye diseases and vision care'},
            {'name': 'Psychiatry', 'description': 'Mental health and behavioral disorders'},
            {'name': 'General Medicine', 'description': 'General health care and primary treatment'},
        ]
        
        departments = {}
        for dept_data in departments_data:
            dept = Department(**dept_data)
            db.session.add(dept)
            departments[dept_data['name']] = dept
        
        db.session.flush()
        print(f"✅ {len(departments_data)} departments created")
        
        # ─── Sample Doctors ───────────────────────────────────────
        doctors_data = [
            {
                'username': 'dr.smith', 'email': 'smith@hospital.com', 'password': 'doctor123',
                'name': 'Dr. John Smith', 'specialization': 'Cardiology',
                'department': 'Cardiology', 'phone': '9876543210',
                'qualifications': 'MBBS, MD Cardiology', 'experience_years': 12
            },
            {
                'username': 'dr.patel', 'email': 'patel@hospital.com', 'password': 'doctor123',
                'name': 'Dr. Priya Patel', 'specialization': 'Neurology',
                'department': 'Neurology', 'phone': '9876543211',
                'qualifications': 'MBBS, DM Neurology', 'experience_years': 8
            },
            {
                'username': 'dr.kumar', 'email': 'kumar@hospital.com', 'password': 'doctor123',
                'name': 'Dr. Rajesh Kumar', 'specialization': 'Orthopedics',
                'department': 'Orthopedics', 'phone': '9876543212',
                'qualifications': 'MBBS, MS Orthopedics', 'experience_years': 15
            },
            {
                'username': 'dr.sharma', 'email': 'sharma@hospital.com', 'password': 'doctor123',
                'name': 'Dr. Anita Sharma', 'specialization': 'Dermatology',
                'department': 'Dermatology', 'phone': '9876543213',
                'qualifications': 'MBBS, MD Dermatology', 'experience_years': 6
            },
            {
                'username': 'dr.gupta', 'email': 'gupta@hospital.com', 'password': 'doctor123',
                'name': 'Dr. Vikram Gupta', 'specialization': 'Pediatrics',
                'department': 'Pediatrics', 'phone': '9876543214',
                'qualifications': 'MBBS, MD Pediatrics', 'experience_years': 10
            },
        ]
        
        doctor_objs = []
        for doc_data in doctors_data:
            user = User(username=doc_data['username'], email=doc_data['email'], role='doctor')
            user.set_password(doc_data['password'])
            db.session.add(user)
            db.session.flush()
            
            doctor = Doctor(
                user_id=user.id,
                name=doc_data['name'],
                specialization=doc_data['specialization'],
                department_id=departments[doc_data['department']].id,
                phone=doc_data['phone'],
                qualifications=doc_data['qualifications'],
                experience_years=doc_data['experience_years']
            )
            db.session.add(doctor)
            doctor_objs.append(doctor)
        
        db.session.flush()
        print(f"✅ {len(doctors_data)} sample doctors created")
        
        # ─── Sample Patients ─────────────────────────────────────
        patients_data = [
            {
                'username': 'john', 'email': 'john@email.com', 'password': 'patient123',
                'name': 'John Doe', 'phone': '9123456780', 'gender': 'Male',
                'address': '123 Main St, City', 'blood_group': 'O+'
            },
            {
                'username': 'jane', 'email': 'jane@email.com', 'password': 'patient123',
                'name': 'Jane Wilson', 'phone': '9123456781', 'gender': 'Female',
                'address': '456 Oak Ave, Town', 'blood_group': 'A+'
            },
            {
                'username': 'rahul', 'email': 'rahul@email.com', 'password': 'patient123',
                'name': 'Rahul Verma', 'phone': '9123456782', 'gender': 'Male',
                'address': '789 Park Rd, Village', 'blood_group': 'B+'
            },
        ]
        
        patient_objs = []
        for pat_data in patients_data:
            user = User(username=pat_data['username'], email=pat_data['email'], role='patient')
            user.set_password(pat_data['password'])
            db.session.add(user)
            db.session.flush()
            
            patient = Patient(
                user_id=user.id,
                name=pat_data['name'],
                phone=pat_data['phone'],
                gender=pat_data['gender'],
                address=pat_data['address'],
                blood_group=pat_data['blood_group']
            )
            db.session.add(patient)
            patient_objs.append(patient)
        
        db.session.flush()
        print(f"✅ {len(patients_data)} sample patients created")
        
        # ─── Doctor Availability (next 7 days) ───────────────────
        today = date.today()
        for doctor in doctor_objs:
            for i in range(7):
                d = today + timedelta(days=i)
                if d.weekday() < 6:  # Monday-Saturday
                    avail = Availability(
                        doctor_id=doctor.id,
                        date=d,
                        start_time='09:00',
                        end_time='17:00'
                    )
                    db.session.add(avail)
        
        db.session.flush()
        print("✅ Doctor availability set for next 7 days")
        
        # ─── Sample Appointments ─────────────────────────────────
        # Past completed appointment with treatment
        past_appt = Appointment(
            patient_id=patient_objs[0].id,
            doctor_id=doctor_objs[0].id,
            date=today - timedelta(days=5),
            time='10:00',
            status='Completed',
            notes='Regular checkup'
        )
        db.session.add(past_appt)
        db.session.flush()
        
        treatment = Treatment(
            appointment_id=past_appt.id,
            diagnosis='Mild hypertension',
            prescription='Amlodipine 5mg daily',
            notes='Monitor blood pressure weekly. Reduce salt intake.',
            next_visit=today + timedelta(days=30)
        )
        db.session.add(treatment)
        
        # Another past appointment
        past_appt2 = Appointment(
            patient_id=patient_objs[1].id,
            doctor_id=doctor_objs[1].id,
            date=today - timedelta(days=3),
            time='11:00',
            status='Completed'
        )
        db.session.add(past_appt2)
        db.session.flush()
        
        treatment2 = Treatment(
            appointment_id=past_appt2.id,
            diagnosis='Tension headache',
            prescription='Paracetamol 500mg as needed',
            notes='Stress management recommended. Follow up in 2 weeks.',
            next_visit=today + timedelta(days=14)
        )
        db.session.add(treatment2)
        
        # Upcoming appointment
        upcoming_appt = Appointment(
            patient_id=patient_objs[0].id,
            doctor_id=doctor_objs[2].id,
            date=today + timedelta(days=2),
            time='14:00',
            status='Booked',
            notes='Knee pain consultation'
        )
        db.session.add(upcoming_appt)
        
        # Another upcoming
        upcoming_appt2 = Appointment(
            patient_id=patient_objs[2].id,
            doctor_id=doctor_objs[0].id,
            date=today + timedelta(days=1),
            time='09:30',
            status='Booked',
            notes='Heart checkup'
        )
        db.session.add(upcoming_appt2)
        
        db.session.commit()
        print("✅ Sample appointments and treatments created")
        
        print("\n" + "="*50)
        print("🏥 Database seeded successfully!")
        print("="*50)
        print("\nLogin Credentials:")
        print(f"  Admin:   admin / admin123")
        print(f"  Doctor:  dr.smith / doctor123  (also: dr.patel, dr.kumar, dr.sharma, dr.gupta)")
        print(f"  Patient: john / patient123  (also: jane, rahul)")
        print("="*50)

if __name__ == '__main__':
    seed()
