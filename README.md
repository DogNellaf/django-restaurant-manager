# Restaurant Management System

> 🇬🇧 English | [🇷🇺 Русский](README.ru.md)

A web application for managing restaurants, dishes, and orders built with Django. Browse restaurant menus, explore dishes, and place orders through a clean web interface.

## Features

- Restaurant catalog with location details (country, city, area)
- Per-restaurant dish menus with images, descriptions, and prices
- Order creation with dish selection and automatic total calculation
- Order history with detailed view per order
- Responsive UI built with Bootstrap 5
- Django admin panel for full content management

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Django 5 |
| Database | SQLite (default) |
| Frontend | Bootstrap 5.3 |
| Image handling | Pillow |

## Requirements

- Python 3.10+
- pip

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd restaurant

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate      # Linux / macOS
.venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Apply migrations
python manage.py migrate

# (Optional) Create an admin account
python manage.py createsuperuser

# Run the development server
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`.

## Environment Variables

For production deployments, set these environment variables instead of using defaults:

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Django secret key | insecure dev key |
| `DEBUG` | Enable debug mode (`True`/`False`) | `True` |
| `ALLOWED_HOSTS` | Comma-separated list of allowed hosts | _(empty)_ |

## Running Tests

```bash
python manage.py test
```

## Project Structure

```
restaurant/
├── restaurant/        # Django project settings and root URL conf
├── core/              # Application: models, views, forms, templates
│   ├── migrations/    # Database migrations
│   ├── templates/     # HTML templates
│   ├── models.py      # Domain models (Restaurant, Dish, Order, ...)
│   ├── views.py       # View functions
│   ├── forms.py       # Form classes
│   ├── urls.py        # URL patterns
│   ├── admin.py       # Admin configuration
│   └── tests.py       # Test suite
├── media/             # User-uploaded files (dish images)
├── manage.py
└── requirements.txt
```

## License

[MIT](LICENSE)
