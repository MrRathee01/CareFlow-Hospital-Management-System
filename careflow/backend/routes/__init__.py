from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.doctor import doctor_bp
from routes.patient import patient_bp
from routes.appointment import appointment_bp
from routes.export import export_bp


def register_routes(app):
    """Register versioned /api/v1 routes and legacy /api aliases."""
    blueprints = [
        (auth_bp, 'auth'),
        (admin_bp, 'admin'),
        (doctor_bp, 'doctor'),
        (patient_bp, 'patient'),
        (appointment_bp, 'appointments'),
        (export_bp, 'export'),
    ]

    for bp, suffix in blueprints:
        app.register_blueprint(bp, url_prefix=f'/api/v1/{suffix}', name=f'{bp.name}_v1')
        app.register_blueprint(bp, url_prefix=f'/api/{suffix}', name=f'{bp.name}_legacy')
