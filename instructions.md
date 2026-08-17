# Local development setup

## Prerequisites

- Python 3.11+ (developed against 3.14)
- No Node.js/npm needed — there's no frontend build step.

## 1. Clone and enter the project

```bash
git clone https://github.com/rd777rd/streakkeeper.git
cd streakkeeper
```

## 2. Create and activate a virtual environment

```bash
python -m venv venv
```

macOS/Linux:
```bash
source venv/bin/activate
```

Windows (Git Bash):
```bash
source venv/Scripts/activate
```

Windows (PowerShell):
```powershell
venv\Scripts\Activate.ps1
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Apply migrations

```bash
python manage.py migrate
```

This creates a local `db.sqlite3` file (already git-ignored).

## 5. (Optional) Create an admin user

```bash
python manage.py createsuperuser
```

Lets you browse habits/check-ins at `/admin/`.

## 6. Run the dev server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/`. Sign up for an account, add a habit, and
check in — no email verification, no external services required.

## 7. Run the test suite

```bash
python manage.py test
```

## Environment variables (optional for local dev)

The app runs with sane defaults locally (`DJANGO_DEBUG` defaults to `True`,
`DJANGO_SECRET_KEY` falls back to an insecure dev-only key). For a
production-like run, set:

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django's cryptographic signing key |
| `DJANGO_DEBUG` | Set to `False` to enable production security settings |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated list of extra allowed hostnames |

## Static files in production

If you want to test the production static-file pipeline locally:

```bash
DJANGO_DEBUG=False python manage.py collectstatic --no-input
DJANGO_DEBUG=False python manage.py runserver
```

This runs WhiteNoise's compressed manifest storage exactly as it runs on Render.
