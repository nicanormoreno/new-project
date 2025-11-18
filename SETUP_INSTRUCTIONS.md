# PostgreSQL Setup and Data Migration Instructions

This guide will help you set up PostgreSQL in Docker and migrate data from `sample-data.db` (SQLite) to PostgreSQL.

## Prerequisites

- Docker Desktop installed and running
- Python 3.11+ installed
- Virtual environment activated

## Quick Setup (Automated)

Run the automated setup script:

```bash
chmod +x setup_database.sh
./setup_database.sh
```

This script will:
1. Start PostgreSQL in Docker
2. Install dependencies
3. Create database tables
4. Migrate data from SQLite
5. Optionally create a superuser

## Manual Setup

If you prefer to run the steps manually:

### Step 1: Start Docker Desktop

Make sure Docker Desktop is running. You can check by running:

```bash
docker ps
```

If you see an error, start Docker Desktop application.

### Step 2: Start PostgreSQL Container

```bash
docker compose up -d
```

Wait a few seconds for PostgreSQL to initialize. Check the status:

```bash
docker compose ps
```

You should see the `django_api_postgres` container running.

### Step 3: Activate Virtual Environment

```bash
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Django 5.0
- Django REST Framework
- psycopg2-binary (PostgreSQL adapter)
- Pydantic (validation)
- JWT authentication
- And more...

### Step 5: Create Database Tables

Run Django migrations to create all tables:

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Migrate Data from SQLite

Run the migration script to transfer data from `sample-data.db` to PostgreSQL:

```bash
python migrate_sqlite_to_postgres.py
```

This will migrate:
- Properties (rental properties)
- Property Amenities (WiFi, Pool, etc.)
- Property Images
- Pricing Rules (dynamic pricing)
- Bookings

### Step 7: Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin user.

### Step 8: Start Development Server

```bash
python manage.py runserver
```

## Verify the Setup

### 1. Check API Endpoints

- API Root: http://localhost:8000/api/v1/
- Swagger Docs: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/
- Admin Panel: http://localhost:8000/admin/

### 2. Test Database Connection

Connect to PostgreSQL directly:

```bash
docker compose exec postgres psql -U django_user -d django_api
```

Once connected, you can run SQL queries:

```sql
-- List all tables
\dt

-- Count properties
SELECT COUNT(*) FROM properties;

-- View sample data
SELECT id, name, city, country FROM properties LIMIT 5;

-- Exit
\q
```

### 3. Check Migrated Data

In the Django shell:

```bash
python manage.py shell
```

```python
from apps.core.models import Property, Booking, PropertyAmenity

# Count records
print(f"Properties: {Property.objects.count()}")
print(f"Bookings: {Booking.objects.count()}")
print(f"Amenities: {PropertyAmenity.objects.count()}")

# View sample property
property = Property.objects.first()
print(f"{property.name} in {property.city}, {property.country}")
print(f"Price: ${property.base_price_per_night} per night")
```

## Database Schema

The migrated schema includes:

### Properties
- Rental properties with details (name, type, location, pricing, etc.)

### Property Amenities
- Amenities for each property (WiFi, Pool, Parking, etc.)

### Property Images
- Image URLs for properties

### Pricing Rules
- Dynamic pricing based on date ranges

### Bookings
- Guest bookings with check-in/check-out dates

## Troubleshooting

### Docker is not running

**Error:** `Cannot connect to the Docker daemon`

**Solution:** Start Docker Desktop application and wait for it to fully start.

### Port 5432 is already in use

**Error:** `port is already allocated`

**Solution:** Stop the existing PostgreSQL service or change the port in `docker-compose.yml`:

```yaml
ports:
  - "5433:5432"  # Use port 5433 instead
```

Then update `.env.docker`:

```
DB_PORT=5433
```

### psycopg2 installation fails

**Error:** `pg_config executable not found`

**Solution:** We're using `psycopg2-binary` which doesn't require compilation. If you still have issues:

```bash
pip install psycopg2-binary --no-cache-dir
```

### Migration script fails

**Error:** `sample-data.db not found`

**Solution:** Make sure `sample-data.db` is in the project root directory.

### Connection refused to PostgreSQL

**Error:** `could not connect to server`

**Solution:** Wait a few more seconds for PostgreSQL to fully start, then try again.

## Useful Commands

### Docker Commands

```bash
# Start PostgreSQL
docker compose up -d

# Stop PostgreSQL
docker compose down

# View logs
docker compose logs postgres

# Restart PostgreSQL
docker compose restart postgres

# Remove container and data (WARNING: deletes all data!)
docker compose down -v
```

### Django Commands

```bash
# Run migrations
python manage.py migrate

# Create new migration
python manage.py makemigrations

# Django shell
python manage.py shell

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic
```

### Database Commands

```bash
# Connect to PostgreSQL
docker compose exec postgres psql -U django_user -d django_api

# Backup database
docker compose exec postgres pg_dump -U django_user django_api > backup.sql

# Restore database
docker compose exec -T postgres psql -U django_user django_api < backup.sql
```

## Environment Variables

The database configuration is in `.env.docker`:

```env
DB_NAME=django_api
DB_USER=django_user
DB_PASSWORD=django_password_secure_123
DB_HOST=localhost
DB_PORT=5432
```

**⚠️ IMPORTANT:** Change the password in production!

## Next Steps

1. ✅ PostgreSQL is running in Docker
2. ✅ Django models created and migrated
3. ✅ Data migrated from SQLite
4. ✅ Development server running

You can now:
- Build RESTful API endpoints for properties and bookings
- Add authentication with JWT
- Implement search and filtering
- Add more features to your application

## Support

If you encounter any issues, check:
1. Docker Desktop is running
2. Virtual environment is activated
3. All dependencies are installed
4. PostgreSQL container is healthy: `docker compose ps`
5. Django settings are correct in `config/settings.py`

