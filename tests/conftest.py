"""Local API client and session readiness fixtures."""

import math
import os
from collections.abc import Iterator
from secrets import token_urlsafe
from time import sleep

import bcrypt
import pytest
import ulid
from peewee import MySQLDatabase
from requests import RequestException

from checkers.errors import CleanupError
from constants import APP_NAME
from constants import APP_VERSION
from constants import BASE_URL
from constants import DB_HOST
from constants import DB_NAME
from constants import DB_PASSWORD
from constants import DB_PORT
from constants import DB_TIMEOUT
from constants import DB_USER
from constants import ENVIRONMENT
from constants import HEALTH_ATTEMPTS
from constants import HEALTH_RETRY_DELAY
from constants import REQUEST_TIMEOUT
from helpers.database import DatabaseModel
from helpers.database import ProductImage
from helpers.database import User
from helpers.database import database
from tests.client import ApiClient
from tests.session import ApiSession


@pytest.fixture(scope='session')
def api() -> Iterator[ApiClient]:
    """Provide a session-scoped client for the local Sprint 5 stack.

    Yields:
        A client with a reusable session and explicit timeout.
    """
    timeout = float(os.getenv('TOOLSHOP_TIMEOUT', str(REQUEST_TIMEOUT)))
    if not math.isfinite(timeout) or timeout <= 0:
        pytest.exit('TOOLSHOP_TIMEOUT must be a finite positive number', returncode=2)

    with ApiSession() as session:
        session.headers['Accept'] = 'application/json'
        yield ApiClient(session, BASE_URL, timeout)


@pytest.fixture(scope='session', autouse=True)
def service_available(api: ApiClient) -> None:
    """Check the local Sprint 5 API before running scenarios.

    Args:
        api: Client connected to the local stack.

    Raises:
        pytest.exit.Exception: The local stack does not become ready.
    """
    expected_status = {'version': APP_VERSION, 'environment': ENVIRONMENT, 'app_name': APP_NAME}
    failures = []
    for attempt in range(1, HEALTH_ATTEMPTS + 1):
        try:
            status_response = api.get_status()
            status = status_response.json()
            assert status == expected_status
        except (RequestException, ValueError, AssertionError) as error:
            failures.append(f'Attempt {attempt}: {type(error).__name__}: {error}')
            if attempt < HEALTH_ATTEMPTS:
                sleep(HEALTH_RETRY_DELAY)
        else:
            return

    pytest.exit('Local Toolshop Sprint 5 failed readiness checks:\n' + '\n'.join(failures), returncode=2)


@pytest.fixture(scope='session')
def db() -> Iterator[MySQLDatabase]:
    """Open a Peewee connection to the dedicated local Toolshop database.

    Yields:
        A connected database using the PyMySQL driver.

    Raises:
        pytest.exit.Exception: The configured API is outside the local environment.
    """
    if ENVIRONMENT != 'local':
        pytest.exit('Database fixtures require the dedicated local Toolshop environment', returncode=2)
    database.init(
        DB_NAME,
        host=DB_HOST,
        port=int(DB_PORT),
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=DB_TIMEOUT,
        read_timeout=DB_TIMEOUT,
        write_timeout=DB_TIMEOUT
    )
    with database.connection_context():
        yield database


def delete_reference_record(model: type[DatabaseModel], record_id: str, created: bool) -> None:
    """Clean up a session-owned database row by its generated identifier.

    Args:
        model: Peewee model for the reference table.
        record_id: Test-generated ULID.
        created: Whether the insert completed successfully.

    Raises:
        CleanupError: The owned row could not be removed.
    """
    try:
        deleted = model.delete().where(model.id == record_id).execute()
        if created and deleted != 1:
            raise CleanupError(f'Expected to delete one {model.__name__} row with ID {record_id}, deleted {deleted}')
    except Exception as error:
        raise CleanupError(f'Failed to clean up {model.__name__} with ID {record_id}') from error


@pytest.fixture(scope='session')
def admin_token(db: MySQLDatabase, api: ApiClient) -> Iterator[str]:
    """Create a session-owned administrator and obtain a bearer token.

    Args:
        db: Local database connection.
        api: Guest API client.

    Yields:
        Administrator token for explicit use by cleanup requests.

    Raises:
        ValueError: Authentication did not return a usable token.
    """
    record_id = str(ulid.new())
    email = f'qa-{record_id.lower()}@example.invalid'
    password = token_urlsafe(24)
    # Laravel's bcrypt driver uses the PHP-compatible $2y$ prefix.
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode().replace('$2b$', '$2y$', 1)
    created = False
    try:
        with db.atomic():
            User.create(
                id=record_id, first_name='QA', last_name='Admin', email=email, password=password_hash, role='admin'
            )
        created = True
        response = api.login_customer(email, password)
        token = response.json().get('access_token')
        if not isinstance(token, str) or not token:
            raise ValueError('Administrator login did not return a usable bearer token')
        yield token
    finally:
        delete_reference_record(User, record_id, created)


@pytest.fixture(scope='session')
def product_image(db: MySQLDatabase) -> Iterator[dict[str, str]]:
    """Create the image metadata used by catalog scenarios.

    Args:
        db: Local database connection.

    Yields:
        Expected fields of the session-owned image record.
    """
    record_id = str(ulid.new())
    image = {
        'id': record_id,
        'by_name': 'QA fixture',
        'by_url': 'https://example.invalid/author',
        'source_name': 'QA source',
        'source_url': 'https://example.invalid/source',
        'file_name': f'{record_id.lower()}.avif',
        'title': 'QA product image',
    }
    created = False
    try:
        with db.atomic():
            ProductImage.create(**image)
        created = True
        yield image
    finally:
        delete_reference_record(ProductImage, record_id, created)
