from extensions import db

class Doctor(db.Model):
    __tablename__ = 'doctors'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    qualifications = db.Column(db.String(200), nullable=True)
    experience_years = db.Column(db.Integer, default=0)
    is_blacklisted = db.Column(db.Boolean, default=False)
    
    # Relationships
    availabilities = db.relationship('Availability', backref='doctor', lazy='dynamic', cascade='all, delete-orphan')
    appointments = db.relationship('Appointment', backref='doctor', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'specialization': self.specialization,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'phone': self.phone,
            'qualifications': self.qualifications,
            'experience_years': self.experience_years,
            'is_blacklisted': self.is_blacklisted,
            'email': self.user.email if self.user else None,
            'username': self.user.username if self.user else None
        }
