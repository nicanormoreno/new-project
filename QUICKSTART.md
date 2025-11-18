# Python Backend - Quick Start Guide

Get the backend up and running in 5 minutes!

## Prerequisites

- ✅ **Docker Desktop** - Must be installed AND running
- ✅ **Python 3.11+** - Check with `python3 --version`
- ✅ **Git** - For cloning the repository

## ⚡ Quick Setup (Copy & Paste)

### Option 1: One-Command Setup

```bash
# Complete setup in one command (macOS/Linux)
python3 -m venv venv && \
source venv/bin/activate && \
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt email-validator && \
docker compose up -d && \
sleep 10 && \
python manage.py migrate && \
python migrate_sqlite_to_postgres.py && \
echo "✅ Setup complete! Run: python manage.py runserver"
```

### Option 2: Step-by-Step Setup (Recommended for beginners)

#### Step 1: Verify Docker is Running

```bash
# Check Docker is running
docker --version
docker ps

# If you get errors, open Docker Desktop and wait for it to start
```

#### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate     # Windows
```

You should see `(venv)` in your terminal prompt.

#### Step 3: Install Python Dependencies

```bash
# Option A: If you have SSL certificate issues (common on corporate networks)
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt

# Option B: Standard installation (try this first)
pip install -r requirements.txt

# Install additional required package
pip install email-validator
```

**Important:** If `psycopg2-binary` fails to install:
```bash
pip install psycopg2-binary --only-binary=psycopg2-binary
```

#### Step 4: Start PostgreSQL Database

```bash
# Start PostgreSQL in Docker
docker compose up -d

# Verify it's running (wait 5-10 seconds)
docker ps

# You should see: django_api_postgres with status "Up" and "(healthy)"
```

#### Step 5: Create Database Tables

```bash
# Create migrations for the core app (if not already created)
python manage.py makemigrations

# Apply all migrations
python manage.py migrate

# You should see: "Applying core.0001_initial... OK"
```

#### Step 6: Load Sample Data (Required for testing)

**Important:** Make sure `sample-data.db` is in the `python-backend/` directory before running migration.

```bash
# Verify sample-data.db exists
ls -lh sample-data.db

# Migrate data from SQLite to PostgreSQL
python migrate_sqlite_to_postgres.py

# This will migrate:
# - 100 Properties
# - 869 Amenities
# - 572 Images
# - 188 Pricing rules
# - 266 Bookings
```

#### Step 7: Start the Server

```bash
python manage.py runserver

# Server will start on http://localhost:8000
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

## ✅ Verify Everything Works

### Test 1: Check API Response

```bash
# Should return JSON with properties list
curl http://localhost:8000/api/v1/properties/

# Or open in browser: http://localhost:8000/api/v1/properties/
```

### Test 2: Check PostgreSQL Connection

```bash
# Connect to database
docker compose exec postgres psql -U django_user -d django_api

# Inside PostgreSQL, run:
\dt                    # List all tables
SELECT COUNT(*) FROM properties;  # Count properties
\q                     # Exit
```

### Test 3: Open API Documentation

- Swagger UI: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/
- Admin Panel: http://localhost:8000/admin/

## 🛠️ Useful Commands

### Django Commands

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

# Run tests
pytest
```

### Docker Commands

```bash
# Start PostgreSQL
docker compose up -d

# Stop PostgreSQL
docker compose down

# View logs
docker compose logs -f postgres

# Restart PostgreSQL
docker compose restart postgres

# Connect to database
docker compose exec postgres psql -U django_user -d django_api

# Remove everything (including data!)
docker compose down -v
```

### Development Commands

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Check what's running on port 8000
lsof -ti:8000

# Check Django version
python -m django --version

# Format code
black .

# Lint code
flake8 .
```

## 🚨 Troubleshooting

### Problem: Docker not running
**Error:** `Cannot connect to the Docker daemon`

**Solution:**
1. Open Docker Desktop application
2. Wait for it to fully start (icon in menu bar shows "Docker Desktop is running")
3. Run `docker ps` to verify
4. Try `docker compose up -d` again

### Problem: Port 5432 already in use
**Error:** `Bind for 0.0.0.0:5432 failed: port is already allocated`

**Solution:**
```bash
# Option 1: Stop existing PostgreSQL
brew services stop postgresql  # macOS
sudo service postgresql stop   # Linux

# Option 2: Change port in docker-compose.yml
# Edit ports to "5433:5432" and update DB_PORT in settings
```

### Problem: Port 8000 already in use
**Error:** `Error: That port is already in use`

**Solution:**
```bash
# Kill the process using port 8000
lsof -ti:8000 | xargs kill -9

# Or use a different port
python manage.py runserver 8001
```

### Problem: psycopg2 installation fails
**Error:** `pg_config executable not found`

**Solution:**
```bash
# Use binary package (no compilation needed)
pip install psycopg2-binary --only-binary=psycopg2-binary
```

### Problem: SSL Certificate errors during pip install
**Error:** `SSLError` or certificate verification failed

**Solution:**
```bash
# Install with trusted hosts
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### Problem: email-validator not found
**Error:** `ModuleNotFoundError: No module named 'email_validator'`

**Solution:**
```bash
pip install email-validator
```

### Problem: Cannot connect to PostgreSQL
**Error:** `django.db.utils.OperationalError: could not connect to server`

**Solution:**
1. Check Docker is running: `docker ps`
2. Check PostgreSQL is healthy: `docker compose ps`
3. Wait 10 seconds after starting: `sleep 10 && python manage.py migrate`
4. Check logs: `docker compose logs postgres`

### Problem: Migrations directory not found
**Error:** `No such file or directory: 'apps/core/migrations'`

**Solution:**
```bash
# Create migrations directory
mkdir -p apps/core/migrations
touch apps/core/migrations/__init__.py

# Generate migrations
python manage.py makemigrations
python manage.py migrate
```

### Problem: Virtual environment issues
**Error:** Commands not found or wrong Python version

**Solution:**
```bash
# Deactivate current environment
deactivate

# Remove old venv
rm -rf venv

# Create new venv
python3 -m venv venv

# Activate and reinstall
source venv/bin/activate
pip install -r requirements.txt email-validator
```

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

