# Hospital Management System V2

A full-stack Hospital Management System built with Flask (backend) and VueJS (frontend).

## Tech Stack
- **Backend**: Flask, SQLAlchemy, Flask-JWT-Extended, Celery, Redis
- **Frontend**: VueJS 3 (Vite), Vue Router, Bootstrap 5
- **Database**: SQLite
- **Caching**: Redis
- **Background Jobs**: Celery + Redis

## Roles
- **Admin**: Manages doctors, patients, and appointments
- **Doctor**: Views appointments, manages patient treatments, sets availability
- **Patient**: Books appointments, views treatment history

## Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- Redis Server

### Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate     # Windows
pip install -r requirements.txt
python seed.py            # Create DB and seed data
python app.py             # Run Flask server on port 5000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev               # Run Vite dev server on port 5173
```

### Celery Worker & Beat
```bash
cd backend
celery -A app.celery worker --loglevel=info
celery -A app.celery beat --loglevel=info
```

## Default Credentials
| Role    | Username | Password  |
|---------|----------|-----------|
| Admin   | admin    | admin123  |
| Doctor  | dr.smith | doctor123 |
| Patient | john     | patient123|
