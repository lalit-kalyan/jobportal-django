# JOB-Port — Django Job Board & Freelancer Portal

A full-stack job portal and freelancer marketplace built with **Django 5.2**. Employers can post jobs, job seekers can browse, filter, and apply with resumes, and freelancers can showcase rich public profiles with ratings, skills, hourly rates, and portfolio links.

---

## Features

### Jobs & Applications
- **Job Listings & Search** — Browse paginated active jobs with filtering by title, location, and multiple job types (`Full Time`, `Part Time`, `Contract`, `Internship`, `Temporary`, `Freelance`, `Remote`).
- **Hero Search Bar** — Search directly from the homepage and jump straight to filtered results on `/jobs/all/`.
- **Jobs in Demand** — Dynamic homepage showcase with category filter pills and direct links to each job's detail page.
- **Job Details & Application Flow** — View full job information, requirements, education, deadline, and submit applications with PDF/Word resume uploads (duplicate applications prevented).
- **Employer Job Posting** — Authenticated employers can post new jobs linked to their company.

### Freelancers & User Profiles
- **Custom User Authentication** — Email-based `CustomUser` model with registration, login, and logout.
- **Role-Based User Profiles** — `Profile` model supporting `Job Seeker`, `Freelancer`, and `Employer` roles with Cloudinary-hosted profile pictures.
- **Dedicated Freelancer Profiles** — Separate `FreelancerProfile` model linked one-to-one with `Profile`, featuring headline, hourly rate, availability status, rating, completed projects, languages, education, certifications, GitHub/LinkedIn links, and response time.
- **Highest Rated Freelancers** — Homepage highlights the top 4 freelancers ordered by rating and completed projects.
- **Freelancer Directory & Search** — Dedicated `/jobs/freelancers/` page with search across name, email, headline, skills, and location, plus availability filtering and pagination.

### UX, Media & Deployment Ready
- **Custom 404 Page & Redirect Middleware** — Styled 404 page matching the `JOB-Port` theme; `NotFoundRedirectMiddleware` redirects missing `GET`/`HEAD` routes to `/404/` while preserving Django's `APPEND_SLASH` behavior and skipping static files.
- **Cloudinary Media Storage** — Profile pictures stored on Cloudinary (`secure=True`) via `cloudinary` and `django-cloudinary-storage`.
- **Production Configuration** — Environment-driven settings via `python-dotenv`, PostgreSQL support via `dj-database-url`, static serving via WhiteNoise, HTTPS security headers when `DEBUG=False`, and `Procfile` / `build.sh` for deployment.

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.13, Django 5.2, Gunicorn |
| Database | PostgreSQL (`psycopg2-binary` + `dj-database-url`) or SQLite for local dev |
| Media Storage | Cloudinary (`cloudinary`, `django-cloudinary-storage`, `Pillow`) |
| Static Files | WhiteNoise |
| Frontend | Django Templates, HTML5, CSS3, Vanilla JavaScript, Boxicons |
| Config | `python-dotenv` (`.env`) |

---

## Project Structure

```text
JobPort/
├── accounts/                  # Custom email-based auth (register, login, logout)
├── home/                      # Homepage, contact page, custom 404 & redirect middleware
│   ├── static/                # Base CSS, JS, and images
│   └── templates/             # base.html, contact.html, 404.html
├── jobs/                      # Core models, forms, views, admin, and templates
│   ├── migrations/
│   ├── static/css/            # Job, profile, and freelancer styles
│   └── templates/jobs/        # Job list/detail/form, apply, profile & freelancer templates
├── jobPort/                   # Project settings, URLs, WSGI/ASGI
├── build.sh                   # Build script (install, collectstatic, migrate)
├── Procfile                   # Gunicorn web process definition
├── requirements.txt           # Python dependencies
├── manage.py
└── .gitignore
```

---

## Key Data Models

- **`accounts.CustomUser`** — Email-authenticated user model (`USERNAME_FIELD = 'email'`).
- **`jobs.Company`** — Company profile owned by a `CustomUser`.
- **`jobs.Job`** — Job posting linked to `Company` with type, location, salary, deadline, requirements, and active status.
- **`jobs.Application`** — Job application linking `Job` and applicant (`unique_together`), storing resume and status.
- **`jobs.Profile`** — One-to-one user profile with role, bio, skills, location, experience, Cloudinary profile picture, and employer fields.
- **`jobs.FreelancerProfile`** — One-to-one extension of `Profile` with headline, hourly rate, availability, rating, completed projects, languages, education, certifications, social URLs, and response time.

---

## Main Routes

| URL | Description |
| --- | --- |
| `/` | Homepage (hero search, jobs in demand, top 4 freelancers) |
| `/contact/` | Contact page |
| `/404/` | Custom 404 Not Found page |
| `/auth/register/` | User registration |
| `/auth/login/` | User login |
| `/auth/` | User logout |
| `/jobs/all/` | Job listings with title, location, and job-type filters |
| `/jobs/create/` | Create a new job posting (login required) |
| `/jobs/details/<id>/` | Job detail page |
| `/jobs/apply/<id>/` | Apply to a job with resume upload |
| `/jobs/complete-profile/` | Create initial user profile (login required) |
| `/jobs/profile/edit/` | Edit user profile (login required) |
| `/jobs/profile/<id>/` | View user profile (login required) |
| `/jobs/freelancers/` | Freelancer directory with search & availability filter |
| `/jobs/freelancer/edit/` | Create/edit freelancer profile (login required) |
| `/jobs/freelancer/<id>/` | Public freelancer profile page |
| `/admin/` | Django Admin panel |

---

## Local Setup

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd JobPort
```

### 2. Create and activate a virtual environment
**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file in the project root:
```env
SECRET_KEY=your-django-secret-key
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

### 5. Run migrations and create a superuser
```bash
python manage.py migrate
python manage.py createsuperuser
```

### 6. Start the development server
```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

---

## Deployment Notes

This repository includes `build.sh` and `Procfile` for platforms like Render, Railway, or Heroku:

- **Build command:** `./build.sh` (installs dependencies, runs `collectstatic`, and applies migrations).
- **Start command:** `gunicorn jobPort.wsgi` (note the capital `P` in `jobPort`).
- **Required production env vars:** `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL` (PostgreSQL), `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, and `CLOUDINARY_API_SECRET`.
- Remember to update `ALLOWED_HOSTS` in `jobPort/settings.py` with your production domain.

---

## Environment Variables Reference

| Variable | Required | Description |
| --- | --- | --- |
| `SECRET_KEY` | Yes | Django cryptographic signing key |
| `DEBUG` | Yes | Set to `True` locally, `False` in production |
| `DATABASE_URL` | Yes | Database connection URL (`sqlite:///db.sqlite3` or Postgres URI) |
| `CLOUDINARY_CLOUD_NAME` | Yes | Cloudinary cloud name for media uploads |
| `CLOUDINARY_API_KEY` | Yes | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | Yes | Cloudinary API secret |

---

## License

This project is intended for portfolio and educational purposes. Feel free to customize and extend it for your own needs.
