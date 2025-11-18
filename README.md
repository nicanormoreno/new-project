# Python Backend - Property Rental API

A scalable Django REST API backend with clean architecture, following best practices for separation of concerns. Built for a property rental platform with advanced features like map clustering, location-based search, and booking management.

## Tech Stack

- **Python 3.11+**
- **Django 5.0** - Web framework
- **Django REST Framework** - RESTful API toolkit
- **MySQL** - Database
- **Pydantic** - Data validation (Zod equivalent for Python)
- **JWT** - Authentication
- **PyTest** - Testing framework

## Architecture

This project follows a strict layered architecture:

```
├── Controllers (Views)    → Handle HTTP requests/responses
├── Services              → Business logic
├── Repositories          → Database operations via Django ORM
├── Middlewares           → Request/response processing
├── Validators            → Pydantic schemas for validation
└── Models                → Django ORM models
```

## Project Structure

```
python-backend/
├── config/                 # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/                   # Django applications
│   └── core/
│       ├── controllers/    # API views/controllers
│       ├── services/       # Business logic
│       ├── repositories/   # Data access layer
│       ├── validators/     # Pydantic schemas
│       ├── models/         # Django models
│       ├── middlewares/    # Custom middlewares
│       └── utils/          # Helper functions
├── requirements.txt
└── manage.py
```

## Setup Instructions

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 4. Setup MySQL Database

```sql
CREATE DATABASE your_database_name CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'your_database_user'@'localhost' IDENTIFIED BY 'your_database_password';
GRANT ALL PRIVILEGES ON your_database_name.* TO 'your_database_user'@'localhost';
FLUSH PRIVILEGES;
```

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser

```bash
python manage.py createsuperuser
```

### 7. Run Development Server

```bash
python manage.py runserver
```

Visit: `http://localhost:8000/`

## API Documentation

Once the server is running, access the API documentation at:
- Swagger UI: `http://localhost:8000/api/docs/`
- ReDoc: `http://localhost:8000/api/redoc/`

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps

# Run specific test file
pytest apps/core/tests/test_services.py
```

## Code Quality

```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .
```

## REST API Conventions

- **GET** `/api/v1/resources/` - List all resources
- **GET** `/api/v1/resources/{id}/` - Get single resource
- **POST** `/api/v1/resources/` - Create resource
- **PUT** `/api/v1/resources/{id}/` - Update resource (full)
- **PATCH** `/api/v1/resources/{id}/` - Update resource (partial)
- **DELETE** `/api/v1/resources/{id}/` - Delete resource

## Security Features

- JWT Authentication
- CORS configuration
- Rate limiting
- Input validation with Pydantic
- SQL injection protection (Django ORM)
- XSS protection
- CSRF protection

## Environment Variables

See `.env.example` for all required environment variables.

## Contributing

1. Follow the architecture patterns
2. Write tests for new features
3. Run code quality checks before committing
4. Keep controllers thin, services focused
5. Validate all inputs with Pydantic

## License

MIT

