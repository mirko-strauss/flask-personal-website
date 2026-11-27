# Personal Website with Admin Area (Flask + PostgreSQL)

A personal portfolio website with its own content management system. Visitors see a profile and a project gallery. After logging in, the site owner can edit the profile and **create, edit and delete projects**, including image uploads, without touching any code.

Built as part of the *Software Engineering & AI* program at WBS Coding School (module: Web Development with Flask).

![Homepage](docs/screenshots/homepage.jpg)

## Features

**Public site**
- Profile card with photo, location and e-mail
- "About" section and a responsive project grid with demo links
- Shared layout (header and footer) on every page through Jinja template inheritance
- Custom 404 page

**Authentication**
- Login with e-mail and password. Passwords are stored as **scrypt hashes**, never in plain text
- Session-based login (signed cookie) and logout
- `@login_required` decorator that protects every admin route
- Error messages via Flask `flash()`

**Admin area (CRUD)**
- Dashboard with links to all admin functions
- Edit profile: name, bio, location, e-mail and profile picture (UPSERT with `ON CONFLICT`)
- Manage projects: list, **create**, **edit**, **delete**
- Image upload with validation (JPEG/PNG only, max. 5 MB), stored as a base64 data URI
- Deleting works only via POST, so a plain link or a browser prefetch can never delete data

## Screenshots

| Login with error message | Admin dashboard |
|---|---|
| ![Login](docs/screenshots/login-error.jpg) | ![Dashboard](docs/screenshots/admin-dashboard.jpg) |

| Edit profile | Manage projects |
|---|---|
| ![Edit profile](docs/screenshots/edit-profile.jpg) | ![Manage projects](docs/screenshots/manage-projects.jpg) |

## Tech stack

| Area | Tools |
|---|---|
| Backend | Python 3.13, Flask 3 (blueprints, application factory, sessions) |
| Database | PostgreSQL on Neon, psycopg2, raw SQL with parameterised queries |
| Frontend | Jinja2 templates, Tailwind CSS 4, daisyUI 5 (theme "retro") |
| Security | werkzeug password hashing, signed session cookies, secrets via environment variables |

## Project structure

```
personal_website/
├── __init__.py          # create_app(): app factory, blueprints, context processor
├── config.py            # reads PG_URI and SECRET_KEY from environment variables
├── db.py                # get_connection() for PostgreSQL
├── routes/
│   ├── home.py          # public homepage
│   ├── auth.py          # login, logout, @login_required
│   └── admin.py         # profile + project CRUD
├── static/              # profile picture
└── templates/
    ├── base.html        # shared layout
    ├── 404.html
    ├── homepage/        # home.html, projects.html
    ├── auth/            # login.html
    └── admin/           # dashboard and edit forms
schema.sql               # tables to create in the database
```

## What I added and fixed

The course provided the main steps. While building it, I found and fixed several problems:

- **Missing imports** in `admin.py` (`base64`, `flash`, `redirect`, `url_for`). The app crashed without them.
- **Broken image URLs:** the course built `data:image/image/jpeg;base64,...`. The MIME type already contains `image/`, so uploaded images never displayed.
- **Crash when editing a project:** `data_uri` was never initialised. Editing without a new image raised a `NameError`.
- **Image upload was forced on every edit.** It is now optional, and the existing image is kept.
- **Wrong field in the template:** the project form checked `data['picture']` instead of `data['image']`.
- **Name and e-mail only appeared on the homepage.** A `context_processor` now provides them to every page.
- **Database columns too short for images:** `picture` and `image` were changed to `TEXT`.
- Kept my own header/footer design instead of replacing it with the course's minimal layout, and added the login/logout links to it.

## Run it locally

```bash
# 1. Virtual environment + dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Create the tables: run schema.sql in your PostgreSQL database (e.g. in the Neon SQL editor)

# 3. Create an admin user with your own password
python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR-PASSWORD'))"
#    then in SQL:
#    INSERT INTO users (username, password, email) VALUES ('admin', '<hash>', 'you@example.com');

# 4. Set the secrets as environment variables (never commit them)
export PG_URI="postgresql://..."      # your database connection string
export SECRET_KEY="a-long-random-string"

# 5. Start
flask --app personal_website run --debug --port 8080
```

Then open http://127.0.0.1:8080, and use http://127.0.0.1:8080/auth/login for the admin area.

## Possible next steps

- Store images in object storage instead of the database
- CSRF protection for the forms (Flask-WTF)
- Deploy online (e.g. Render) with a live demo link

## Author

**Mirko Strauss**, Junior Software Engineer (Python & AI), coming from 15 years in retail.
[Portfolio](https://mirko-strauss.github.io) · [GitHub](https://github.com/mirko-strauss) · [LinkedIn](https://www.linkedin.com/in/mirko-strauss-dev)
