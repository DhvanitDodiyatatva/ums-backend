# UMS Backend (Django REST Framework + MySQL 8.0)

Standalone REST API backend for the University Management System (UMS) Academic Setup modules.

## Local Setup

1. Create an empty database `ums_db` (`utf8mb4` / `utf8mb4_unicode_ci`) in MySQL Workbench 8.0 CE on `127.0.0.1:3307`.
2. Create and activate the virtual environment:
   ```powershell
   & "C:\Program Files\Python312\python.exe" -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and update `DB_USER` / `DB_PASSWORD` (and `DB_NAME` if different from `ums_db`).
4. Run migrations and seed the Super Admin user:
   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   python manage.py create_default_superadmin
   python manage.py runserver 8000
   ```
5. Open Swagger docs at `http://127.0.0.1:8000/api/docs/`.
