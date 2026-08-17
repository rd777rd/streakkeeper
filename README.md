# StreakKeeper

A free, minimalist daily habit tracker: add a habit, tap to check in, and watch
your streak grow on a simple 12-week calendar heatmap. Built as a single
server-rendered Django application — no frontend build step, no JS framework.

**Live demo:** deployed on Render (see repo description / deployment section below).

## Features

- **Accounts** — username + password signup and login (Django's built-in auth), no email required.
- **Habits** — create, edit, and delete habits with a name, optional note, and a color tag.
- **One-tap check-ins** — an AJAX toggle button on the dashboard and habit detail page marks today done/undone without a page reload (falls back to a plain form submit if JS is unavailable).
- **Streak math** — current streak (with a one-day grace window so a late check-in doesn't zero out the streak before the day ends), longest streak, and total check-ins, computed from real check-in history rather than a cached counter.
- **Calendar heatmap** — a CSS-grid heatmap of the last 12 weeks per habit.
- **SEO basics** — descriptive titles/meta descriptions, Open Graph tags, `WebApplication` JSON-LD structured data on the landing page, `robots.txt`, and `sitemap.xml`.
- **Fully responsive** — mobile-first layout with a collapsing nav; audited for horizontal overflow on narrow viewports.

## Tech stack

- **Backend:** Django 6.1 (Python), SQLite
- **Frontend:** server-rendered Django templates, hand-written CSS (no Tailwind/Bootstrap), vanilla JS for the check-in toggle and mobile nav — no build tooling required
- **Static files:** WhiteNoise (compressed + manifest storage in production)
- **Server:** Gunicorn
- **Fonts/icons:** Google Fonts (Sora + Inter), original inline SVG art (no icon library, no stock imagery)
- **Deployment:** Render (Web Service, free tier)

## Project structure

```
streakkeeper/
├── core/                 # Project settings, root URLconf, home/robots/sitemap views
├── accounts/             # Signup/login/logout (thin wrapper around Django auth)
├── habits/               # Habit + CheckIn models, dashboard, detail, forms, tests
│   ├── models.py         # Streak calculation lives here (current_streak/longest_streak)
│   ├── views.py
│   ├── forms.py
│   ├── tests.py          # 16 tests: streak edge cases, auth gating, CRUD, signup
│   └── templates/habits/
├── accounts/templates/accounts/
├── templates/            # Shared base.html + landing page
├── static/
│   ├── css/styles.css    # Full design system as CSS custom properties
│   ├── js/app.js         # Nav toggle + check-in AJAX handler
│   └── img/              # Original SVG logo/favicon
├── requirements.txt
├── build.sh              # Render build command (install → collectstatic → migrate)
└── manage.py
```

## Data model

- `Habit`: belongs to a `User`; has a name, optional description, a color tag, and archival flag.
- `CheckIn`: belongs to a `Habit`; one row per day it was completed, enforced with a `UniqueConstraint` on `(habit, date)` so double-checking in is a no-op rather than a duplicate row.

Streaks aren't stored — they're computed on read from the `CheckIn` rows, which keeps the model simple and makes the logic easy to unit test (see `habits/tests.py::HabitStreakTests`).

## Persistence caveat (read this before treating it as a real product)

This project uses **SQLite** for simplicity, matching this pipeline's default
for small Django demos. On Render's **free tier**, a web service's disk is
**ephemeral** — anything written to it (including `db.sqlite3`) is wiped on
every deploy and can be reset on a dyno restart/spin-down. That means:

- Every fresh deploy of this demo starts with an empty database.
- Accounts/habits/check-ins created against the live demo will **not** persist indefinitely.

This is an acceptable, explicit tradeoff for a portfolio piece. If this were
becoming a real product, the fix is straightforward: swap `DATABASES` to a
managed Postgres instance (Render's free Postgres tier works fine for
low-traffic apps) and nothing else in the codebase needs to change — Django's
ORM abstracts the engine.

## Local development

See [instructions.md](instructions.md) for full setup steps. Quick version:

```bash
python -m venv venv
source venv/Scripts/activate   # venv\Scripts\activate on Windows cmd
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Testing

```bash
python manage.py test
```

16 tests cover streak math (including the grace-window and gap-breaking
edge cases), per-user habit isolation (a user can't view or check in on
someone else's habit — 404, not 403, to avoid leaking existence), the
AJAX check-in toggle, and the signup flow.

## Deployment

Deployed to Render as a single Python web service:

- **Build command:** `bash build.sh` (installs deps, collects static files, runs migrations)
- **Start command:** `gunicorn core.wsgi:application --bind 0.0.0.0:$PORT`
- **Env vars:** `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`

WhiteNoise serves static files directly from the app process, so no separate
CDN or static host is required.
