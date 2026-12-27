from extensions import db
from datetime import datetime

class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=True)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.String(10), nullable=False)  # HH:MM format
    status = db.Column(db.String(20), default='Booked')  # Booked, Completed, Cancelled
    notes = db.Column(db.Text, nullable=True)
    archived_patient_name = db.Column(db.String(100), nullable=True)
    archived_doctor_name = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    treatment = db.relationship('Treatment', backref='appointment', uselist=False, cascade='all, delete-orphan')

    __table_args__ = (
        db.Index('ix_appointments_doctor_date_status', 'doctor_id', 'date', 'status'),
        db.Index('ix_appointments_patient_date', 'patient_id', 'date'),
        db.Index(
            'uq_booked_doctor_slot',
            'doctor_id', 'date', 'time',
            unique=True,
            postgresql_where=db.text("status = 'Booked'"),
            sqlite_where=db.text("status = 'Booked'"),
        ),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'doctor_id': self.doctor_id,
            'patient_name': self.patient.name if self.patient else self.archived_patient_name,
            'doctor_name': self.doctor.name if self.doctor else self.archived_doctor_name,
            'doctor_specialization': self.doctor.specialization if self.doctor else None,
            'date': self.date.isoformat() if self.date else None,
            'time': self.time,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'treatment': self.treatment.to_dict() if self.treatment else None
        }
