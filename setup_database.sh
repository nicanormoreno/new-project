#!/bin/bash

# Script to setup PostgreSQL and migrate data
# This script automates the entire database setup process

set -e  # Exit on error

echo "🚀 Django REST API - Database Setup Script"
echo "==========================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Start Docker PostgreSQL
echo -e "\n${BLUE}Step 1: Starting PostgreSQL Docker container...${NC}"
if ! docker ps | grep -q django_api_postgres; then
    docker compose up -d
    echo -e "${GREEN}✓ PostgreSQL container started${NC}"
    echo "⏳ Waiting for PostgreSQL to be ready..."
    sleep 5
else
    echo -e "${GREEN}✓ PostgreSQL container already running${NC}"
fi

# Step 2: Activate virtual environment
echo -e "\n${BLUE}Step 2: Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Step 3: Install dependencies
echo -e "\n${BLUE}Step 3: Installing dependencies...${NC}"
pip install -r requirements.txt --quiet
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Step 4: Run Django migrations
echo -e "\n${BLUE}Step 4: Creating database tables...${NC}"
python manage.py makemigrations
python manage.py migrate
echo -e "${GREEN}✓ Database tables created${NC}"

# Step 5: Migrate data from SQLite
echo -e "\n${BLUE}Step 5: Migrating data from sample-data.db...${NC}"
if [ -f "sample-data.db" ]; then
    python migrate_sqlite_to_postgres.py
    echo -e "${GREEN}✓ Data migration completed${NC}"
else
    echo -e "${YELLOW}⚠ sample-data.db not found, skipping data migration${NC}"
fi

# Step 6: Create superuser (optional)
echo -e "\n${BLUE}Step 6: Create superuser (optional)${NC}"
echo -e "${YELLOW}Would you like to create a superuser? (y/n)${NC}"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    python manage.py createsuperuser
fi

echo -e "\n${GREEN}==========================================="
echo -e "✅ Database setup completed successfully!"
echo -e "===========================================${NC}"

echo -e "\n📝 Next steps:"
echo "   1. Start the development server: python manage.py runserver"
echo "   2. Access the API at: http://localhost:8000/api/v1/"
echo "   3. View API docs at: http://localhost:8000/api/docs/"
echo "   4. Admin panel at: http://localhost:8000/admin/"

echo -e "\n💡 Useful commands:"
echo "   • Stop PostgreSQL: docker compose down"
echo "   • View PostgreSQL logs: docker compose logs postgres"
echo "   • Connect to PostgreSQL: docker compose exec postgres psql -U django_user -d django_api"

