# Blog CMS API

A RESTful blog/content management API built with **Django REST Framework**. Features JWT authentication, role-based permissions, filtering, search, pagination, and auto-generated Swagger documentation.

## Tech Stack

- **Python 3.11** / **Django 5.1** / **Django REST Framework 3.15**
- **JWT Authentication** via `djangorestframework-simplejwt`
- **Filtering & Search** via `django-filter`
- **API Documentation** via `drf-spectacular` (OpenAPI 3.0 / Swagger UI)
- **SQLite** (development) — easily swappable for PostgreSQL

## Features

- **User Management** — Registration, JWT login/refresh, profile management
- **Blog Posts** — Full CRUD with draft/published workflow, slug-based URLs
- **Categories & Tags** — Organize posts with categories (ForeignKey) and tags (ManyToMany)
- **Comments** — Nested under posts, with author-only edit/delete permissions
- **Filtering** — Filter posts by category, tag, author, status, and date range
- **Search** — Full-text search across post titles and content
- **Pagination** — Page-number pagination with configurable page size
- **Permissions** — Only authors can edit/delete their own posts and comments

## Quick Start

```bash
# Clone and install
git clone <repository-url>
cd python-api
pip install -r requirements.txt

# Run migrations and start the server
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit `http://localhost:8000/` for the web application UI.
Visit `http://localhost:8000/api/docs/` for interactive Swagger documentation.

## Web Application

The project includes a React frontend (served by Django templates/static files) in `apps/web`.

- URL: `/`
- React SPA features:
  - Account registration, JWT login/refresh/logout
  - Profile read/update (`/api/auth/me/`)
  - API workspace for all endpoints and methods
  - Full CRUD support for posts, comments, categories, and tags
  - Filtering/search/ordering/pagination via query parameters

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Create a new account |
| POST | `/api/auth/login/` | Get JWT access + refresh tokens |
| POST | `/api/auth/refresh/` | Refresh an access token |
| GET/PATCH | `/api/auth/me/` | View/update your profile |

### Posts
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/posts/` | List published posts (authors see their drafts too) |
| POST | `/api/posts/` | Create a new post (authenticated) |
| GET | `/api/posts/{slug}/` | Get post detail with comments |
| PUT/PATCH | `/api/posts/{slug}/` | Update a post (author only) |
| DELETE | `/api/posts/{slug}/` | Delete a post (author only) |

### Comments
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/posts/{slug}/comments/` | List comments on a post |
| POST | `/api/posts/{slug}/comments/` | Add a comment (authenticated) |
| PUT/PATCH | `/api/posts/{slug}/comments/{id}/` | Update a comment (author only) |
| DELETE | `/api/posts/{slug}/comments/{id}/` | Delete a comment (author only) |

### Categories & Tags
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/categories/` | List/create categories |
| GET/PUT/DELETE | `/api/categories/{slug}/` | Category detail |
| GET/POST | `/api/tags/` | List/create tags |
| GET/PUT/DELETE | `/api/tags/{slug}/` | Tag detail |

### Filtering & Search

```
GET /api/posts/?category=python          # Filter by category slug
GET /api/posts/?tag=django               # Filter by tag slug
GET /api/posts/?author=johndoe           # Filter by author username
GET /api/posts/?status=published         # Filter by status
GET /api/posts/?search=REST+framework    # Search in title and content
GET /api/posts/?ordering=-created_at     # Order by field
GET /api/posts/?page=2                   # Pagination
```

## Example Usage

```bash
# Register a new user
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "johndoe", "email": "john@example.com", "password": "securepass123", "password_confirm": "securepass123"}'

# Login to get JWT tokens
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "johndoe", "password": "securepass123"}'

# Create a post (use the access token from login)
curl -X POST http://localhost:8000/api/posts/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "My First Post", "content": "Hello world!", "status": "published"}'

# List all published posts
curl http://localhost:8000/api/posts/

# Add a comment
curl -X POST http://localhost:8000/api/posts/my-first-post/comments/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"content": "Great post!"}'
```

## Running Tests

```bash
python manage.py test apps
```

48 tests covering models, API endpoints, authentication, permissions, filtering, and pagination.

## Project Structure

```
├── config/              # Django project configuration
│   ├── settings.py      # DRF, JWT, filter, and API doc settings
│   └── urls.py          # Root URL configuration
├── apps/
│   ├── users/           # Custom user model, JWT auth, registration
│   ├── posts/           # Post, Category, Tag models + API
│   └── comments/        # Comment model + nested API under posts
├── requirements.txt
└── manage.py
```
