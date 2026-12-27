# Django Blog Website (DevBlog)

A complete blog web application built with **Django** using **Models, Views, Templates, Forms**, and a customized **Django Admin Panel**.

## Features

- **Blog Posts & Categories**: Create, edit, delete, and browse published articles organized by categories.
- **Draft & Published Workflow**: Authors can save drafts and manage all their posts from the **My Posts** dashboard.
- **Reader Comments**: Readers can submit validated comments directly on each article page, with moderation controls in Django Admin.
- **Search & Pagination**: Filter posts by keyword (`?q=...`) or category with clean pagination.
- **Authentication**: User registration, login, and logout with ownership checks so only authors (or staff) can modify or delete their posts.
- **Customized Admin Panel**: Manage categories, posts (with inline comments and bulk publish/draft actions), and approve/hide comments.

## Tech Stack

- **Backend**: Python 3.12, Django
- **Frontend**: Django Templates, Bootstrap 5, Custom CSS
- **Database**: SQLite (default for local development)

## Project Structure

```text
django-blog-website/
├── blog/
│   ├── management/commands/seed_blog.py
│   ├── migrations/
│   ├── static/blog/css/style.css
│   ├── templates/blog/
│   ├── admin.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── blog_project/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── templates/registration/login.html
├── manage.py
└── requirements.txt
```

## Quick Start

```bash
git clone https://github.com/vijaykryadav2/django-blog-website.git
cd django-blog-website
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_blog  # Optional: loads sample categories, posts, and comments
python manage.py createsuperuser  # Optional: for /admin/ access
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser (or `http://127.0.0.1:8000/admin/` for the admin panel).

## Running Tests

```bash
python manage.py test
```

## Author

**Vijay Kumar Yadav** — Python & Django Developer  
GitHub: [https://github.com/vijaykryadav2](https://github.com/vijaykryadav2)
