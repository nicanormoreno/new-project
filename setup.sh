#!/bin/bash

# Django REST API - Automated Setup Script
# This script automates the entire setup process

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_step() {
    echo ""
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}$1${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

# Check prerequisites
check_prerequisites() {
    print_step "Checking Prerequisites"
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.11 or higher."
        exit 1
    fi
    
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    print_success "Python $PYTHON_VERSION found"
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker Desktop."
        exit 1
    fi
    print_success "Docker found"
    
    # Check if Docker is running
    if ! docker ps &> /dev/null; then
        print_error "Docker is not running. Please start Docker Desktop."
        exit 1
    fi
    print_success "Docker is running"
}

# Create virtual environment
setup_venv() {
    print_step "Setting up Virtual Environment"
    
    if [ -d "venv" ]; then
        print_info "Virtual environment already exists, skipping creation"
    else
        python3 -m venv venv
        print_success "Virtual environment created"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    print_success "Virtual environment activated"
}

# Install dependencies
install_dependencies() {
    print_step "Installing Python Dependencies"
    
    print_info "Upgrading pip..."
    pip install --upgrade pip setuptools wheel --quiet
    
    print_info "Installing requirements..."
    # Try with SSL verification first
    if pip install -r requirements.txt --quiet; then
        print_success "Requirements installed successfully"
    else
        print_info "SSL error detected, retrying with trusted hosts..."
        pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt
        print_success "Requirements installed with trusted hosts"
    fi
    
    print_info "Checking for additional dependencies..."
    pip show email-validator &> /dev/null || pip install email-validator --quiet
    print_success "All dependencies installed"
}

# Setup PostgreSQL
setup_postgresql() {
    print_step "Setting up PostgreSQL"
    
    # Check if container already exists
    if docker ps -a --format '{{.Names}}' | grep -q '^django_api_postgres$'; then
        print_info "PostgreSQL container already exists"
        
        # Check if it's running
        if docker ps --format '{{.Names}}' | grep -q '^django_api_postgres$'; then
            print_info "PostgreSQL is already running"
        else
            print_info "Starting existing PostgreSQL container..."
            docker compose start
            print_success "PostgreSQL started"
        fi
    else
        print_info "Creating and starting PostgreSQL container..."
        docker compose up -d
        print_success "PostgreSQL container created and started"
    fi
    
    print_info "Waiting for PostgreSQL to be ready..."
    sleep 10
    
    # Check if PostgreSQL is healthy
    if docker ps --filter "name=django_api_postgres" --format '{{.Status}}' | grep -q "healthy"; then
        print_success "PostgreSQL is healthy and ready"
    else
        print_info "Waiting a bit more for PostgreSQL..."
        sleep 5
        print_success "PostgreSQL should be ready now"
    fi
}

# Create migrations directory if it doesn't exist
ensure_migrations_dir() {
    print_step "Ensuring Migrations Directory Exists"
    
    if [ ! -d "apps/core/migrations" ]; then
        mkdir -p apps/core/migrations
        touch apps/core/migrations/__init__.py
        print_success "Created migrations directory"
    else
        print_info "Migrations directory already exists"
    fi
}

# Run migrations
run_migrations() {
    print_step "Running Database Migrations"
    
    print_info "Creating migrations..."
    python manage.py makemigrations
    
    print_info "Applying migrations..."
    python manage.py migrate
    
    print_success "Migrations completed"
}

# Migrate data from SQLite
migrate_data() {
    print_step "Migrating Data from SQLite"
    
    if [ -f "sample-data.db" ]; then
        # Verify database has data
        RECORD_COUNT=$(sqlite3 sample-data.db "SELECT COUNT(*) FROM properties;" 2>/dev/null || echo "0")
        
        if [ "$RECORD_COUNT" -gt "0" ]; then
            print_info "Found sample-data.db with $RECORD_COUNT properties, migrating data..."
            python migrate_sqlite_to_postgres.py
            print_success "Data migration completed"
        else
            print_error "sample-data.db exists but has no data or invalid schema"
            print_info "Skipping data migration"
        fi
    else
        print_error "sample-data.db not found in python-backend/ directory"
        print_info "Please copy sample-data.db to python-backend/ directory"
        print_info "Skipping data migration - database will be empty"
    fi
}

# Create superuser (optional)
create_superuser() {
    print_step "Create Superuser (Optional)"
    
    read -p "Do you want to create a superuser? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        python manage.py createsuperuser
        print_success "Superuser created"
    else
        print_info "Skipped superuser creation"
    fi
}

# Display final instructions
display_instructions() {
    print_step "Setup Complete! 🎉"
    
    echo ""
    echo "Your Django REST API is now configured and ready to use!"
    echo ""
    echo "To start the development server:"
    echo "  1. Activate virtual environment: ${GREEN}source venv/bin/activate${NC}"
    echo "  2. Start the server: ${GREEN}python manage.py runserver${NC}"
    echo ""
    echo "Access the API at:"
    echo "  • API Root: ${GREEN}http://localhost:8000/api/v1/${NC}"
    echo "  • Swagger Docs: ${GREEN}http://localhost:8000/api/docs/${NC}"
    echo "  • ReDoc: ${GREEN}http://localhost:8000/api/redoc/${NC}"
    echo "  • Admin Panel: ${GREEN}http://localhost:8000/admin/${NC}"
    echo ""
    echo "Useful commands:"
    echo "  • Stop PostgreSQL: ${GREEN}docker compose down${NC}"
    echo "  • View logs: ${GREEN}docker compose logs postgres${NC}"
    echo "  • Django shell: ${GREEN}python manage.py shell${NC}"
    echo ""
    print_success "Happy coding!"
}

# Main setup function
main() {
    echo ""
    echo "╔════════════════════════════════════════════╗"
    echo "║   Django REST API - Automated Setup        ║"
    echo "╚════════════════════════════════════════════╝"
    echo ""
    
    check_prerequisites
    setup_venv
    install_dependencies
    setup_postgresql
    ensure_migrations_dir
    run_migrations
    migrate_data
    create_superuser
    display_instructions
}

# Run main function
main

