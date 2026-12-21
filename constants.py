"""Toolshop API paths and local test defaults."""

import os
from urllib.parse import urlsplit

BASE_URL = os.getenv('TOOLSHOP_BASE_URL', 'http://localhost:8091').rstrip('/')
ENVIRONMENT = (
    'local'
    if urlsplit(BASE_URL).hostname in {'localhost', '127.0.0.1', '::1', 'host.docker.internal'} else 'production'
)
APP_VERSION = os.getenv('TOOLSHOP_VERSION', '5.0')
APP_NAME = 'Toolshop'
REQUEST_TIMEOUT = 10.0
STATUS_PATH = '/status'
PRODUCTS_PATH = '/products'
BRANDS_PATH = '/brands'
CATEGORIES_PATH = '/categories'
LOGIN_PATH = '/users/login'
DB_HOST = urlsplit(BASE_URL).hostname
DB_NAME = os.getenv('TOOLSHOP_DB_NAME', 'toolshop')
DB_PORT = os.getenv('TOOLSHOP_DB_PORT', '3306')
DB_USER = os.getenv('TOOLSHOP_DB_USER', 'user')
DB_PASSWORD = os.getenv('TOOLSHOP_DB_PASSWORD', 'root')
DB_TIMEOUT = 10
HEALTH_ATTEMPTS = 3
HEALTH_TIMEOUT = 3.0
HEALTH_RETRY_DELAY = 1.0
