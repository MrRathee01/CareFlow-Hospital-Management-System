from marshmallow import Schema, ValidationError, fields, validate


def validate_payload(schema_cls, data):
    """Validate JSON request payload with a Marshmallow schema."""
    if data is None or not isinstance(data, dict):
        return None, {'error': 'Request body must be valid JSON', 'code': 'INVALID_JSON', 'status': 400}
    try:
        loaded = schema_cls().load(data)
        return loaded, None
    except ValidationError as err:
        return None, {
            'error': 'Validation failed',
            'code': 'VALIDATION_ERROR',
            'details': err.messages,
            'status': 422,
        }


class RegisterSchema(Schema):
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=6, max=128))
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    phone = fields.Str(load_default='', validate=validate.Length(max=20))
    address = fields.Str(load_default='')
    gender = fields.Str(load_default='', validate=validate.Length(max=10))
    blood_group = fields.Str(load_default='', validate=validate.Length(max=5))


class LoginSchema(Schema):
    username = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    password = fields.Str(required=True, validate=validate.Length(min=1, max=128))


class BookAppointmentSchema(Schema):
    doctor_id = fields.Int(required=True, strict=False)
    date = fields.Date(required=True, format='%Y-%m-%d')
    time = fields.Str(required=True, validate=validate.Regexp(r'^\d{2}:\d{2}$', error='time must be in HH:MM format'))
    notes = fields.Str(load_default='')


class RescheduleAppointmentSchema(Schema):
    date = fields.Date(required=True, format='%Y-%m-%d')
    time = fields.Str(required=True, validate=validate.Regexp(r'^\d{2}:\d{2}$', error='time must be in HH:MM format'))


class AddDoctorSchema(Schema):
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email = fields.Email(required=True)
    password = fields.Str(required=True, validate=validate.Length(min=6, max=128))
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    specialization = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    department_id = fields.Int(load_default=None, allow_none=True)
    phone = fields.Str(load_default='', validate=validate.Length(max=20))
    qualifications = fields.Str(load_default='', validate=validate.Length(max=200))
    experience_years = fields.Int(load_default=0, validate=validate.Range(min=0, max=80))


class AvailabilitySlotSchema(Schema):
    date = fields.Date(required=True, format='%Y-%m-%d')
    start_time = fields.Str(required=True, validate=validate.Regexp(r'^\d{2}:\d{2}$'))
    end_time = fields.Str(required=True, validate=validate.Regexp(r'^\d{2}:\d{2}$'))


class SetAvailabilitySchema(Schema):
    slots = fields.List(fields.Nested(AvailabilitySlotSchema), required=True)


class TreatmentSchema(Schema):
    appointment_id = fields.Int(required=True, strict=False)
    diagnosis = fields.Str(load_default='')
    prescription = fields.Str(load_default='')
    notes = fields.Str(load_default='')
    next_visit = fields.Date(load_default=None, allow_none=True, format='%Y-%m-%d')
