# Python Backend - Property Rental API

A scalable Django REST API backend with clean architecture, following best practices for separation of concerns. Built for a property rental platform with advanced features like map clustering, location-based search, and booking management.

## Tech Stack

- **Python 3.11+**
- **Django 5.0** - Web framework
- **Django REST Framework** - RESTful API toolkit
- **PostgreSQL 16** - Database (running in Docker)
- **Pydantic** - Data validation (Zod equivalent for Python)
- **JWT** - Authentication
- **PyTest** - Testing framework
- **Docker** - Container platform for PostgreSQL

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

## 🚀 Quick Start

**For detailed setup instructions, see [QUICKSTART.md](QUICKSTART.md)**

### Prerequisites

- ✅ Python 3.11 or higher
- ✅ Docker Desktop installed and **running**
- ✅ Git (for cloning the repository)

### Installation (5 minutes)

```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install all dependencies
pip install -r requirements.txt
pip install email-validator  # Required by Pydantic

# 3. Start PostgreSQL with Docker
docker compose up -d

# 4. Wait for PostgreSQL to be ready (5-10 seconds)
sleep 10

# 5. Run migrations
python manage.py migrate

# 6. Migrate sample data from SQLite (Required for testing)
# Make sure sample-data.db is in the python-backend/ directory
python migrate_sqlite_to_postgres.py

# 7. Start the development server
python manage.py runserver
```

Visit: `http://localhost:8000/api/v1/`

### First Time Setup - Important Notes

⚠️ **Common Issues & Solutions:**

1. **sample-data.db not found or empty:** Make sure `sample-data.db` is in the `python-backend/` directory with actual data (100 properties). Verify with: `sqlite3 sample-data.db "SELECT COUNT(*) FROM properties;"`
2. **Docker not running:** Start Docker Desktop before running `docker compose up -d`
3. **SSL Certificate errors:** Use `pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt`
4. **psycopg2 compilation errors:** Use `pip install psycopg2-binary --only-binary=psycopg2-binary`
5. **Port 8000 already in use:** Kill existing process: `lsof -ti:8000 | xargs kill -9`
6. **Port 5432 already in use:** Stop other PostgreSQL instances or change port in `docker-compose.yml`

For more troubleshooting, see [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md)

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

