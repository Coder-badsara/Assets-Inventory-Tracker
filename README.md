# Professional Asset & Inventory Tracker

A full-stack internal admin dashboard for tracking company assets, employee assignments, and software licenses.

This project combines:
- Backend: Django data layer + FastAPI REST API
- Frontend: React (Vite) admin dashboard
- Database: MySQL (configured in Django settings)

## What This Project Solves

Many teams track assets in spreadsheets, which causes:
- Missing assignment history
- Duplicate or inconsistent records
- Poor visibility of available vs assigned inventory
- Missed software license renewals

This application centralizes those workflows into one dashboard with API-driven modules.

## Implemented Features

### Dashboard
- KPI cards:
  - Total assets
  - Assigned assets
  - Available assets
  - Maintenance assets
  - Retired assets
  - Expiring licenses (30 days)
- Pie chart: Assigned vs Available assets (Recharts)
- Recent assignments list
- Quick create forms directly from dashboard for:
  - Employee
  - Asset
  - Assignment
  - License

### Employees
- Create, list, retrieve, update, deactivate
- Search by name, email, employee code, department
- View employee assets
- View employee assignment history

### Assets
- Create, list, retrieve, update
- Retire asset (soft-delete behavior via status)
- Change asset status
- Filter/search support
- View assignment history by asset

### Assignments
- Create assignment
- Return assignment
- List active and historical assignments
- Business-rule enforcement for assignment state

### Licenses
- Create, list, retrieve, update
- Archive license (status-based)
- Expiring licenses endpoint
- License key masking in API response

### Supporting Modules
- Categories: create/list
- Locations: create/list

## Core Business Rules Enforced

- Only available assets can be assigned
- Inactive users cannot receive assignments
- Asset status updates are restricted for actively assigned assets
- Returning assignment updates asset status back to available
- Assignment return date cannot be before checkout date
- Cannot deactivate user while they have active assignments
- Unique constraints on employee code/email and asset tag/serial number
- License seats_used cannot exceed seats_total
- License status auto-derived from expiry date (active, expiring soon, expired)

## Tech Stack

### Backend
- Django 6
- FastAPI
- Uvicorn
- django-cors-headers
- mysqlclient
- Pydantic + email-validator
- a2wsgi (bridge for Django runserver compatibility)

### Frontend
- React 19
- Vite
- Axios
- React Router DOM
- TanStack React Table
- Recharts
- ESLint

## Project Structure

```
backend/
  requirements.txt
  Asset_Inventory_Tracker/
    manage.py
    Asset_Inventory_Tracker/
      settings.py
      urls.py
      asgi.py
      wsgi.py
      api.py
    accounts/
    core/
    inventory/
    assignments/
    licenses/
    dashboard/

Frontend/
  Asset_Inventory_Tracker/
    package.json
    src/
      App.jsx
      api/client.js
      components/
      pages/
```

## API Overview

Base URL:
- http://127.0.0.1:8000/api/v1

Health:
- GET /api/v1/health

Users:
- GET /api/v1/users
- GET /api/v1/users/{id}
- POST /api/v1/users
- PUT /api/v1/users/{id}
- DELETE /api/v1/users/{id}
- GET /api/v1/users/{id}/assets
- GET /api/v1/users/{id}/assignments

Assets:
- GET /api/v1/assets
- GET /api/v1/assets/{id}
- POST /api/v1/assets
- PUT /api/v1/assets/{id}
- DELETE /api/v1/assets/{id}
- PATCH /api/v1/assets/{id}/status
- GET /api/v1/assets/{id}/assignments

Assignments:
- GET /api/v1/assignments
- GET /api/v1/assignments/{id}
- POST /api/v1/assignments
- PATCH /api/v1/assignments/{id}/return

Licenses:
- GET /api/v1/licenses
- GET /api/v1/licenses/{id}
- POST /api/v1/licenses
- PUT /api/v1/licenses/{id}
- DELETE /api/v1/licenses/{id}
- GET /api/v1/licenses/expiring?days=30

Dashboard:
- GET /api/v1/dashboard/summary

Categories and Locations:
- GET /api/v1/categories
- POST /api/v1/categories
- GET /api/v1/locations
- POST /api/v1/locations

## Setup and Run

## 1) Clone and move into project root

```bash
git clone <your-repo-url>
cd "Assessment for internship"
```

## 2) Backend setup

```bash
cd backend
python -m venv venv
# PowerShell activation
. .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Configure database

Update Django DB settings in backend/Asset_Inventory_Tracker/Asset_Inventory_Tracker/settings.py if needed.

### Run migrations

```bash
cd Asset_Inventory_Tracker
python manage.py makemigrations
python manage.py migrate
```

### Start backend

Option A (recommended for this repo setup):
```bash
python manage.py runserver
```

Option B (direct ASGI):
```bash
uvicorn Asset_Inventory_Tracker.asgi:application --reload --host 127.0.0.1 --port 8000
```

## 3) Frontend setup

Open another terminal:

```bash
cd Frontend/Asset_Inventory_Tracker
npm install
npm run dev
```

Frontend runs at:
- http://localhost:5173

## Environment Notes

- Frontend API client defaults to:
  - http://127.0.0.1:8000/api/v1
- You can override with VITE_API_BASE_URL

## Current UI Modules

- Dashboard page with analytics and quick-create forms
- Assets table (search, sort, pagination, status badges)
- Employees table (search, sort, pagination, status badges)
- Assignments table with return action
- Licenses table with status badges

## API Response Format

Success:

```json
{
  "success": true,
  "message": "Asset created successfully",
  "data": {}
}
```

Error:

```json
{
  "success": false,
  "message": "Asset is already assigned",
  "errors": {
    "asset_id": ["This asset has an active assignment"]
  }
}
```

## Known Limitations (Current Version)

- No authentication/authorization layer yet
- Django admin is available but model registrations are not customized
- Dashboard create forms are basic and can be expanded with richer validation UX
- No seed command yet for demo data

## Suggested Next Improvements

- Add role-based authentication (Admin/Viewer)
- Register and customize models in Django admin
- Add advanced frontend forms (field-level validation, modal workflows)
- Add CSV import/export
- Add automated tests for API business rules
- Add deployment configuration and production environment variables

## Author Notes

This implementation is designed as an internship-ready portfolio project with practical CRUD workflows, business-rule enforcement, and a clean admin dashboard foundation.
