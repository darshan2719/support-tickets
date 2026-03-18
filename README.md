# Support Ticket Management System

A full-stack support ticket management platform built with FastAPI, React, PostgreSQL, and Apache Superset.

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React + Vite + Tailwind CSS
- **Database**: PostgreSQL
- **Analytics**: Apache Superset (Docker)
- **Cache**: In-memory cache

## Features

- Session-based authentication
- Role-based access control (Admin, Support Agent, Viewer)
- Ticket management with status transitions
- Analytics dashboard via Apache Superset
- User registration and management

## Project Structure
```
support-tickets/
├── backend/          # FastAPI backend
│   ├── app/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── dependencies.py
│   │   └── main.py
│   ├── alembic/
│   ├── requirements.txt
│   └── seed.py
├── frontend/         # React frontend
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── context/
│   │   └── pages/
│   └── package.json
├── docker-compose.yml
└── superset_config.py
```

## Setup

### Prerequisites
- Python 3.12+
- Node.js 18+
- PostgreSQL
- Docker Desktop

### Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload --workers 1 --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Superset Setup
```bash
docker compose up -d
docker exec -it tickets-superset superset db upgrade
docker exec -it tickets-superset superset fab create-admin --username admin --firstname Admin --lastname User --email admin@superset.com --password admin123
docker exec -it tickets-superset superset init
```

## Default Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@example.com | admin123 |
| Agent | agent@example.com | agent123 |
| Viewer | viewer@example.com | viewer123 |

## API Documentation

Visit `http://localhost:8000/docs` for the interactive API documentation.