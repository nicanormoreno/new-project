# Python Backend - Quick Start Guide

Get the backend up and running in 5 minutes!

## Prerequisites

- ✅ Docker Desktop (running)
- ✅ Python 3.11+
- ✅ Virtual environment activated

## Installation

### Option 1: Automated Setup (Recommended)

```bash
# Make script executable
chmod +x setup_database.sh

# Run setup script
./setup_database.sh
```

### Option 2: Manual Setup

```bash
# 1. Start PostgreSQL
docker compose up -d

# 2. Activate virtual environment
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run migrations
python manage.py makemigrations
python manage.py migrate

# 5. Migrate data from SQLite
python migrate_sqlite_to_postgres.py

# 6. Create superuser
python manage.py createsuperuser

# 7. Start server
python manage.py runserver
```

## Access the API

Once running, visit:

- **API Root:** http://localhost:8000/api/v1/
- **Swagger Docs:** http://localhost:8000/api/docs/
- **ReDoc:** http://localhost:8000/api/redoc/
- **Admin Panel:** http://localhost:8000/admin/

## API Endpoints

### Authentication

```bash
# Register/Create User
POST http://localhost:8000/api/v1/users/
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}

# Login
POST http://localhost:8000/api/v1/auth/login/
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}

# Response includes:
# - access_token (use in Authorization header)
# - refresh_token (to get new access token)
```

### Using JWT Token

Add to all authenticated requests:

```
Authorization: Bearer <your_access_token>
```

### Example Requests

```bash
# List all users (requires authentication)
GET http://localhost:8000/api/v1/users/
Header: Authorization: Bearer <token>

# Get user by ID
GET http://localhost:8000/api/v1/users/1/
Header: Authorization: Bearer <token>

# Update user
PATCH http://localhost:8000/api/v1/users/1/
Header: Authorization: Bearer <token>
{
  "first_name": "Jane"
}

# Delete user
DELETE http://localhost:8000/api/v1/users/1/
Header: Authorization: Bearer <token>
```

## Database Schema

The migrated database includes:

### Properties Table
- Rental properties (apartments, houses, villas, etc.)
- Location data (address, city, country, lat/long)
- Pricing information
- Property details (bedrooms, bathrooms, max guests)

### Property Amenities
- WiFi, Pool, Parking, Kitchen, etc.

### Property Images
- Image URLs with primary image flag

### Pricing Rules
- Dynamic pricing based on date ranges
- Price multipliers for seasonal pricing

### Bookings
- Guest bookings with check-in/out dates
- Total price and booking status

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps

# Run specific test file
pytest apps/core/tests/test_models.py
```

## Useful Commands

```bash
# Django Shell
python manage.py shell

# Create migrations
python manage.py makemigrations

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic
```

## Docker Commands

```bash
# Start PostgreSQL
docker compose up -d

# Stop PostgreSQL
docker compose down

# View logs
docker compose logs -f postgres

# Connect to database
docker compose exec postgres psql -U django_user -d django_api
```

## Troubleshooting

### Docker not running
**Solution:** Start Docker Desktop application

### Port already in use
**Solution:** Stop other services using port 5432 or change port in docker-compose.yml

### Import errors
**Solution:** Make sure virtual environment is activated and dependencies installed

## Project Structure

```
new-project/
├── config/              # Django settings
│   ├── settings.py      # Main settings (with OWASP security)
│   ├── urls.py          # URL routing
│   └── wsgi.py          # WSGI config
├── apps/
│   └── core/            # Main app
│       ├── controllers/ # API views (thin layer)
│       ├── services/    # Business logic
│       ├── repositories/ # Data access layer
│       ├── validators/  # Pydantic schemas (Zod equivalent)
│       ├── models/      # Django ORM models
│       ├── middlewares/ # Custom middlewares
│       └── utils/       # Helper functions
├── manage.py            # Django CLI
├── docker-compose.yml   # PostgreSQL container
└── requirements.txt     # Python dependencies
```

## Architecture Highlights

✅ **Layered Architecture:**
- Controllers → Services → Repositories → Models

✅ **Validation with Pydantic:**
- Python's equivalent to Zod
- Validates all inputs (request body, query params)

✅ **Security (OWASP Top 10):**
- JWT authentication
- Password hashing with bcrypt
- Rate limiting
- Security headers
- Input validation
- SQL injection protection (Django ORM)

✅ **RESTful Best Practices:**
- Proper HTTP methods (GET, POST, PUT, PATCH, DELETE)
- Correct status codes
- Consistent error responses
- Pagination support

✅ **Centralized Error Handling:**
- Custom exception classes
- Consistent JSON error format
- No stack traces in production

## Next Steps

1. Explore the Swagger docs at http://localhost:8000/api/docs/
2. Test API endpoints with Postman or curl
3. Add more models and endpoints
4. Customize business logic in services
5. Deploy to production

## Support

For detailed instructions, see `SETUP_INSTRUCTIONS.md`

Happy coding! 🚀

