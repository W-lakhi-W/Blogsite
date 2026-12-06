# BlogSite

BlogSite is a Django blogging community for publishing stories, discovering writers, and following other readers.

**Live site:** [blogsite-by-lakhi.onrender.com](https://blogsite-by-lakhi.onrender.com/)

![BlogSite screenshot](./screenshots/blogs.png)

## Features

- Account registration, login, logout, and password reset
- Create, edit, and delete your own stories
- Discover and search stories
- Like and unlike stories
- Follow and unfollow writers
- View followers and following lists
- Profiles with circular avatars and inline photo uploads
- Notifications for account and story interactions
- Responsive Django-template interface using Bootstrap 5
- Django admin

## Tech stack

- Python 3.10
- Django 3.2.16
- SQLite
- Gunicorn and WhiteNoise
- Pillow
- Django templates, HTML, CSS, JavaScript, and Bootstrap 5

## Project layout

```text
Blogsite/
├── manage.py
├── Procfile
├── requirements.txt
├── runtime.txt
├── .env.example
├── screenshots/
├── myapp/
│   ├── migrations/
│   ├── static/
│   ├── templates/
│   ├── models.py
│   ├── tests.py
│   └── views.py
└── mysite/
    ├── settings.py
    ├── urls.py
    └── wsgi.py
```

## Run locally

Requirements: Python 3.10 and `pip`.

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/W-lakhi-W/Blogsite.git
   cd Blogsite
   ```

2. Create and activate a virtual environment:

   **Windows (PowerShell)**

   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS/Linux**

   ```bash
   python3.10 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies, apply migrations, and start Django:

   ```bash
   python -m pip install -r requirements.txt
   python manage.py migrate
   python manage.py runserver
   ```

   Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). To create an admin account, run `python manage.py createsuperuser` and visit `/admin/`.

Email-based password reset requires valid `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` environment variables. `.env.example` contains placeholders only; Django reads these settings from the process environment and does not load a `.env` file automatically.

## Main routes

| Route | Purpose |
|---|---|
| `/` | Public landing page |
| `/register/`, `/login`, `/logout` | Account access |
| `/home/` | Story feed and discovery |
| `/profile/<id>` | Profile and published stories |
| `/profile/<id>/followers/` | Followers list |
| `/profile/<id>/following/` | Following list |
| `/upload_blog` | Create a story |
| `/blog/<id>/edit/`, `/blog/<id>/delete/` | Edit or delete your story |
| `/show/<id>` | View a story |
| `/search?search=<term>` | Search stories |
| `/like/<id>`, `/follow/<id>` | Like or follow actions |
| `/change_photo` | Update profile photo |
| `/reset_password` | Request a password reset |

## Deploy on Render

The Render web service is linked to the `main` branch. Its current commands are:

**Build**

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput
```

**Start**

```bash
python manage.py migrate --noinput && gunicorn mysite.wsgi --log-file -
```

Set these environment variables in the Render service:

- `DJANGO_SECRET_KEY`: a long, unique secret. Generate one with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` and keep it out of Git.
- `DJANGO_DEBUG`: `False`
- `DJANGO_ALLOWED_HOSTS`: the service hostname, for example `blogsite-by-lakhi.onrender.com`
- `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`: only if password-reset email is enabled

**Storage warning:** The current deployment uses SQLite and local media storage on Render's temporary filesystem. Database contents and uploaded images can be lost when the service restarts or redeploys. Use a persistent database and durable media storage before relying on this deployment for production data.

## Tests and checks

Run the test suite and Django system check:

```bash
python manage.py test
python manage.py check
```
