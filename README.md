# Waymark — Mountain Expedition & Trekking Management Platform

Waymark is an outdoor adventure management and trail booking system built with **Python Flask** and **Vue.js 3**. It provides dedicated workflows for outdoor expedition organizers, field guides, and participants.

---

## Key Features

### 1. Role-Based Portals
- **Admin Console**: Trail catalog management, guide provisioning, expedition slot scheduling, user directory administration, and organization-wide revenue metrics.
- **Staff Field Portal**: Dedicated workspace for expedition leaders to view assigned departures, monitor live capacity, update trek statuses, and access passenger safety rosters with emergency contacts.
- **Trekker Discovery Hub**: Public trail discovery with instant search by destination, state, and difficulty level (`Easy`, `Moderate`, `Hard`), combined with real-time seat booking.

### 2. High-Reliability Booking Flow
- Atomic seat inventory tracking backed by SQLAlchemy transactions to prevent overbooking.
- Real-time slot status transitions (`Open`, `Full`, `Completed`, `Cancelled`).
- Automatic slot restoration upon user-initiated cancellations.

### 3. Background Services & Performance
- **Scheduled Daily Reminders**: Automated job that identifies upcoming departures within 24 to 48 hours and delivers packing guidelines and route advisories with duplicate prevention.
- **Monthly Rollup Reports**: Automatic 30-day KPI rollup detailing treks conducted, participant attendance, and popular trails.
- **Asynchronous CSV Export**: Non-blocking export jobs for booking archives.
- **Redis Cache-Aside**: High-speed caching for public catalog endpoints with automatic cache invalidation on catalog edits.

---

## Tech Stack

| Tier | Technologies |
| :--- | :--- |
| **Backend** | Python 3.12, Flask 3, Flask-SQLAlchemy, Werkzeug |
| **Frontend** | Vue 3 (Composition API), Vite, Bootstrap 5, Bootstrap Icons |
| **Database** | SQLite 3 |
| **Caching** | Redis (with in-memory fallback) |
| **Background Tasks** | Native scheduled threads and concurrent workers |
| **Specification** | OpenAPI 3.0 (`api.yaml`) |

---

## Project Structure

```text
├── backend/
│   ├── routes/              # Flask Blueprints (auth, treks, bookings, staff, admin, user)
│   ├── tests/               # Automated unit and integration test suite
│   ├── app.py               # Application factory and entry point
│   ├── models.py            # Relational database models
│   ├── jobs.py              # Background workers & reminders
│   ├── redis_service.py     # Redis caching layer
│   ├── database.py          # Database and cache connectors
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/      # Shared UI layouts, navbar, and footer
│   │   ├── pages/           # Role-based dashboard and discovery views
│   │   ├── router/          # Client navigation guards
│   │   └── services/        # Axios API client and auth state
│   ├── public/              # Static media, icons, and schema diagrams
│   └── package.json         # Node.js dependencies and build scripts
├── api.yaml                 # Complete REST API specification
└── README.md
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- Redis server (optional; application operates with built-in memory fallback if Redis is offline)

### 1. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the Flask API server (seeds initial data automatically)
python app.py
```
The API server will run at `http://127.0.0.1:5000`.

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```
The client application will run at `http://localhost:5173`.

---

## Demo Accounts

The application automatically seeds the following accounts on first startup:

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@trekmate.in` | `Admin@123` |
| **Staff Guide** | `staff@trekmate.in` | `Staff@123` |
| **Trekker** | `trekker@trekmate.in` | `Trekker@123` |

---

## Automated Tests

To execute the test suite:

```bash
cd backend
python -m unittest discover tests
```

---

## License

This project is open-source under the MIT License.
