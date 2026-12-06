# BlogSite

BlogSite is a Django-based blogging application where users can register, publish posts, browse blogs, follow other users, like posts, update their profile photo, and reset their passwords.

**Live demo:** [https://blogsite-by-lakhi.onrender.com/](https://blogsite-by-lakhi.onrender.com/)

![BlogSite screenshot](./screenshots/blogs.png)

## Features

- Email and password-based registration and login
- Custom Django user and profile models
- Create blog posts with a title, image, and content
- Browse all posts from the home page
- View individual blog posts
- Search posts by blog title
- Like or unlike posts with live like counts
- Follow and unfollow other users
- View profile pages and uploaded posts
- Change profile photo
- Password reset by email
- Responsive Bootstrap 5 interface
- Django admin panel

## Tech Stack

- Python 3.10
- Django 3.2
- SQLite
- Pillow
- Gunicorn
- WhiteNoise
- HTML, CSS, JavaScript, Bootstrap 5

## Project Structure

```text
Blogsite/
├── manage.py
├── Procfile
├── requirements.txt
├── runtime.txt
├── .env.example
├── screenshots/
├── myapp/
│   ├── models.py
│   ├── views.py
│   ├── templates/
│   └── static/
└── mysite/
    ├── settings.py
    ├── urls.py
    ├── asgi.py
    └── wsgi.py
```

## Local Setup

### Prerequisites

- Python 3.10 or newer
- `pip`
- A virtual environment tool such as `venv`

### 1. Clone the repository

```bash
git clone https://github.com/W-lakhi-W/Blogsite.git
cd Blogsite
```

### 2. Create and activate a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Create an administrator account

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in a browser.

The Django admin is available at [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).

## Available Routes

| Route | Purpose |
|---|---|
| `/` | Public landing page |
| `/register/` | User registration |
| `/login` | User login |
| `/logout` | Logout |
| `/home/` | Blog feed |
| `/profile/<id>` | User profile |
| `/upload_blog` | Create a blog post |
| `/search?search=<term>` | Search blog posts |
| `/show/<id>` | View a post |
| `/like/<id>` | Like or unlike a post |
| `/follow/<id>` | Follow or unfollow a user |
| `/change_photo` | Change profile photo |
| `/reset_password` | Request a password reset |

## Data Models

- **User:** Custom Django user model that authenticates with email and retains a username.
- **Profile:** Linked to a user; includes name, profile picture, followers, and following relationships.
- **BlogPost:** Linked to a user and profile; contains an image, title, content, upload date, and likes.

## Static and Media Files

- Static assets are collected by Django into `staticfiles/`.
- Uploaded blog images are stored under `media/posts/`.
- Uploaded profile photos are stored under `media/profile_photos/`.
- WhiteNoise is configured to serve static assets in production.

## Deployment

The project includes a `Procfile` for a Gunicorn web process:

```text
web: gunicorn mysite.wsgi --log-file -
```

Before deploying to a production service:

1. Set a secure `SECRET_KEY` through environment variables.
2. Set `DEBUG=False`.
3. Restrict `ALLOWED_HOSTS` to trusted domains.
4. Configure an environment-based database for persistent data.
5. Configure persistent storage for media uploads.
6. Collect static files with `python manage.py collectstatic --noinput`.

## Running Tests

```bash
python manage.py test
```

