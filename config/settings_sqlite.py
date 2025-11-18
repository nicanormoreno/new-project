"""
SQLite settings for quick testing without Docker.
Use this for development/testing when PostgreSQL is not available.
"""
from config.settings import *

# Override database to use SQLite
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'sample-data.db',
    }
}

print("🔄 Using SQLite database (sample-data.db)")

