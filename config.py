import os
from dotenv import load_dotenv

load_dotenv()


def _find_database_url():
    """Resolve a Postgres connection string from the environment.

    Checks the standard names first, then falls back to the prefixed
    variables that the Vercel/Neon Postgres integration creates
    (e.g. MY_DB_DATABASE_URL / MY_DB_POSTGRES_URL). The integration names
    every variable "<STORE>_...", so there is no plain DATABASE_URL unless
    one is added by hand; this lets the app work without that manual alias.
    Pooled URLs are preferred over "_UNPOOLED" ones for serverless use.
    """
    for key in ('DATABASE_URL', 'SQLALCHEMY_DATABASE_URI', 'POSTGRES_URL'):
        value = os.environ.get(key)
        if value:
            return value

    pooled = None
    unpooled = None
    for key, value in os.environ.items():
        if not value:
            continue
        is_unpooled = key.endswith('_UNPOOLED')
        base = key[:-len('_UNPOOLED')] if is_unpooled else key
        if base.endswith('_DATABASE_URL') or base.endswith('_POSTGRES_URL'):
            if is_unpooled:
                unpooled = unpooled or value
            else:
                pooled = pooled or value
    return pooled or unpooled


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    FROM_EMAIL = os.environ.get('FROM_EMAIL', 'security@yourcompany.com')
    FROM_NAME = os.environ.get('FROM_NAME', 'IT Security Team')
    
    BASE_URL = os.environ.get('BASE_URL', 'http://localhost:5000')
    
    SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
    SMTP_USER = os.environ.get('SMTP_USER')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD')
    
    POSTGRES_HOST = os.environ.get('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = os.environ.get('POSTGRES_PORT', '5432')
    POSTGRES_DB = os.environ.get('POSTGRES_DB', 'phishing_simulator')
    POSTGRES_USER = os.environ.get('POSTGRES_USER', 'postgres')
    POSTGRES_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'postgres')
    # If a provider (Render, Heroku, etc.) supplies a full DATABASE_URL, prefer it.
    # Some providers use the legacy `postgres://` scheme which SQLAlchemy warns about;
    # normalize to `postgresql://` when needed.
    DATABASE_URL = _find_database_url()

    if DATABASE_URL:
        # normalize scheme
        if DATABASE_URL.startswith('postgres://'):
            DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    else:
        SQLALCHEMY_DATABASE_URI = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
