# Complete Installation Guide

This guide provides detailed installation instructions for setting up the Python Backend on different operating systems.

## Table of Contents

- [macOS Installation](#macos-installation)
- [Linux Installation](#linux-installation)
- [Windows Installation](#windows-installation)
- [Common Issues](#common-issues)

---

## macOS Installation

### Prerequisites

#### 1. Install Homebrew (if not installed)

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### 2. Install Python 3.11+

```bash
# Install Python
brew install python@3.11

# Verify installation
python3 --version
```

#### 3. Install Docker Desktop

Download and install from: https://www.docker.com/products/docker-desktop/

**After installation:**
1. Open Docker Desktop
2. Wait for it to fully start
3. You'll see the Docker icon in the menu bar

### Installation Steps

```bash
# Navigate to project directory
cd python-backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt

# Install additional dependencies
pip install email-validator
pip install psycopg2-binary --only-binary=psycopg2-binary

# Start PostgreSQL
docker compose up -d

# Wait for PostgreSQL to be ready
sleep 10

# Run migrations
python manage.py migrate

# (Optional) Load sample data
python migrate_sqlite_to_postgres.py

# Start server
python manage.py runserver
```

### macOS-Specific Issues

**Issue: SSL Certificate Errors**
```bash
# Install certificates
/Applications/Python\ 3.11/Install\ Certificates.command
```

**Issue: Permission Denied on Docker**
```bash
# Add your user to docker group (rare on macOS, usually not needed)
sudo dseditgroup -o edit -a $(whoami) -t user docker
```

---

## Linux Installation

### Ubuntu/Debian

#### Prerequisites

```bash
# Update package list
sudo apt update

# Install Python and pip
sudo apt install python3 python3-pip python3-venv

# Install Docker
sudo apt install docker.io docker-compose

# Start Docker service
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group (to avoid using sudo)
sudo usermod -aG docker $USER
newgrp docker
```

#### Installation Steps

```bash
# Navigate to project directory
cd python-backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Install additional dependencies
pip install email-validator
pip install psycopg2-binary

# Start PostgreSQL
docker compose up -d

# Wait for PostgreSQL
sleep 10

# Run migrations
python manage.py migrate

# Load sample data
python migrate_sqlite_to_postgres.py

# Start server
python manage.py runserver
```

### Fedora/RHEL/CentOS

#### Prerequisites

```bash
# Install Python
sudo dnf install python3 python3-pip

# Install Docker
sudo dnf install docker docker-compose

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### Arch Linux

#### Prerequisites

```bash
# Install Python
sudo pacman -S python python-pip

# Install Docker
sudo pacman -S docker docker-compose

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### Linux-Specific Issues

**Issue: Docker permission denied**
```bash
# If you get permission errors with docker
sudo chmod 666 /var/run/docker.sock

# Or add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

**Issue: PostgreSQL port conflict**
```bash
# Stop system PostgreSQL if installed
sudo systemctl stop postgresql
sudo systemctl disable postgresql
```

---

## Windows Installation

### Prerequisites

#### 1. Install Python

1. Download Python 3.11+ from: https://www.python.org/downloads/
2. **Important:** Check "Add Python to PATH" during installation
3. Verify installation:
   ```cmd
   python --version
   ```

#### 2. Install Docker Desktop

1. Download from: https://www.docker.com/products/docker-desktop/
2. Install and restart your computer
3. Enable WSL 2 backend (recommended)
4. Start Docker Desktop

#### 3. Install Git (if not installed)

Download from: https://git-scm.com/download/win

### Installation Steps (PowerShell)

```powershell
# Navigate to project directory
cd python-backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Install dependencies
pip install -r requirements.txt

# Install additional dependencies
pip install email-validator
pip install psycopg2-binary

# Start PostgreSQL
docker compose up -d

# Wait for PostgreSQL
Start-Sleep -Seconds 10

# Run migrations
python manage.py migrate

# Load sample data
python migrate_sqlite_to_postgres.py

# Start server
python manage.py runserver
```

### Installation Steps (Command Prompt)

```cmd
cd python-backend
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
pip install email-validator psycopg2-binary
docker compose up -d
timeout /t 10
python manage.py migrate
python migrate_sqlite_to_postgres.py
python manage.py runserver
```

### Windows-Specific Issues

**Issue: Virtual environment activation fails**
```powershell
# PowerShell - Allow script execution
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1

# Or use Command Prompt instead
venv\Scripts\activate.bat
```

**Issue: Docker not starting**
1. Enable Hyper-V in Windows Features
2. Enable WSL 2
3. Update Windows to the latest version
4. Restart Docker Desktop

**Issue: psycopg2 installation fails**
```cmd
# Install Microsoft Visual C++ Build Tools
# Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/

# Or use binary package
pip install psycopg2-binary --only-binary=psycopg2-binary
```

---

## Common Issues (All Platforms)

### Issue: Docker Compose Not Found

**On older systems, use `docker-compose` (with hyphen):**
```bash
docker-compose up -d
docker-compose down
docker-compose ps
```

### Issue: Port Conflicts

**Port 5432 (PostgreSQL):**
```bash
# Find what's using the port
# macOS/Linux:
lsof -i :5432

# Windows:
netstat -ano | findstr :5432

# Kill the process or change docker-compose.yml:
ports:
  - "5433:5432"
```

**Port 8000 (Django):**
```bash
# macOS/Linux:
lsof -ti:8000 | xargs kill -9

# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Issue: Python Version Mismatch

```bash
# Check Python version
python3 --version

# If less than 3.11, install newer version
# macOS:
brew install python@3.11

# Linux:
sudo apt install python3.11

# Windows:
# Download from python.org
```

### Issue: Dependencies Installation Fails

```bash
# Upgrade pip first
pip install --upgrade pip setuptools wheel

# Try installing requirements again
pip install -r requirements.txt

# If SSL errors:
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### Issue: Database Connection Fails

```bash
# Check PostgreSQL is running
docker ps

# Check PostgreSQL logs
docker compose logs postgres

# Restart PostgreSQL
docker compose restart postgres

# Wait before connecting
sleep 10
python manage.py migrate
```

### Issue: Migrations Fail

```bash
# Remove all migration files (except __init__.py)
find . -path "*/migrations/*.py" -not -name "__init__.py" -delete
find . -path "*/migrations/*.pyc" -delete

# Create fresh migrations
python manage.py makemigrations
python manage.py migrate
```

---

## Verification Steps

After installation, verify everything works:

```bash
# 1. Check Python version
python3 --version  # Should be 3.11+

# 2. Check Docker is running
docker ps

# 3. Check PostgreSQL is healthy
docker compose ps

# 4. Check Django can connect to database
python manage.py check

# 5. Test API endpoint
curl http://localhost:8000/api/v1/properties/

# 6. Open in browser
# http://localhost:8000/api/docs/
```

---

## Next Steps

After successful installation:

1. ✅ Read [QUICKSTART.md](QUICKSTART.md) for development workflow
2. ✅ Check [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for API usage
3. ✅ Review [FEATURES_IMPLEMENTED.md](FEATURES_IMPLEMENTED.md) for available features
4. ✅ See [TESTING_GUIDE.md](TESTING_GUIDE.md) for running tests

---

## Getting Help

If you encounter issues not covered here:

1. Check Docker Desktop is running
2. Check virtual environment is activated (`(venv)` in prompt)
3. Check PostgreSQL logs: `docker compose logs postgres`
4. Check Django logs when running server
5. See [SETUP_INSTRUCTIONS.md](SETUP_INSTRUCTIONS.md) for more details

---

## Clean Uninstall

If you need to start fresh:

```bash
# Stop and remove all containers
docker compose down -v

# Deactivate virtual environment
deactivate

# Remove virtual environment
rm -rf venv  # macOS/Linux
rmdir /s venv  # Windows

# Remove database file (if exists)
rm sample-data.db

# Start fresh installation
# Follow steps above
```

