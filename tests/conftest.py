"""Local API client and session readiness fixtures."""

import math
import os
from collections.abc import Callable
from collections.abc import Iterator
from secrets import token_urlsafe
from time import sleep
from typing import Any
from uuid import uuid4

import bcrypt
import pytest
import ulid
from peewee import SQL
from peewee import Model
from peewee import MySQLDatabase
from peewee import Table
from playhouse.reflection import Introspector
from requests import RequestException

from checkers.errors import CleanupError
from constants import APP_NAME
from constants import APP_VERSION
from constants import BASE_URL
from constants import ENVIRONMENT
from constants import HEALTH_ATTEMPTS
from constants import HEALTH_RETRY_DELAY
from constants import REQUEST_TIMEOUT
from helpers.database import SESSION_DATA_TABLES
from helpers.database import TEST_DATA_TABLES
from helpers.database import clear_tables
from helpers.database import configure_database
from helpers.database import load_catalog_products
from helpers.models import ProductData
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
def db(service_available: None) -> Iterator[MySQLDatabase]:
    """Open a Peewee connection to the dedicated local Toolshop database.

    Args:
        service_available: API readiness dependency, completed before any database access.

    Yields:
        A connected database using the PyMySQL driver.

    Raises:
        pytest.exit.Exception: The configured API is outside the local environment.
    """
    try:
        database = configure_database()
    except ValueError as error:
        pytest.exit(str(error), returncode=2)
    with database.connection_context():
        # Bulk cleanup is authorized only for a fresh, dedicated test store.
        for name in (*TEST_DATA_TABLES, *SESSION_DATA_TABLES):
            if name == 'cache':
                continue
            table = Table(name).bind(database)
            if table.select(SQL('1')).exists():
                pytest.exit(
                    f'Expected an empty test table: {name}. Prepare the dedicated database first.', returncode=2
                )
        clear_tables(database, ('cache', ))
        yield database


@pytest.fixture(scope='session')
def db_models(db: MySQLDatabase) -> dict[str, type[Model]]:
    """Reflect the required reference and catalog tables once per test session.

    Args:
        db: Connected local database.

    Returns:
        Models keyed by their database table names.

    Raises:
        RuntimeError: A required table is missing from the migrated schema.
    """
    tables = ['users', 'product_images', 'brands', 'categories', 'products', 'product_specs']
    models = Introspector.from_database(db).generate_models(table_names=tables)
    missing = set(tables) - models.keys()
    if missing:
        raise RuntimeError(f'Missing database models: {sorted(missing)}')
    return models


@pytest.fixture(scope='session', autouse=True)
def reference_data(db: MySQLDatabase, db_models: dict[str, type[Model]]) -> Iterator[dict[str, dict[str, str]]]:
    """Create the administrator and image shared by the local test session.

    Args:
        db: Connected local database.
        db_models: Reflected reference table models.

    Yields:
        Administrator credentials and image metadata for API scenarios.
    """
    admin_id = str(ulid.new())
    admin = {'email': f'qa-{admin_id.lower()}@example.invalid', 'password': token_urlsafe(24)}
    # Laravel uses the PHP-compatible $2y$ bcrypt prefix.
    password_hash = bcrypt.hashpw(admin['password'].encode(), bcrypt.gensalt()).decode().replace('$2b$', '$2y$', 1)
    image_id = str(ulid.new())
    image = {
        'id': image_id,
        'by_name': 'QA fixture',
        'by_url': 'https://example.invalid/author',
        'source_name': 'QA source',
        'source_url': 'https://example.invalid/source',
        'file_name': f'{image_id.lower()}.avif',
        'title': 'QA product image',
    }
    try:
        with db.atomic():
            db_models['users'].create(
                id=admin_id,
                first_name='QA',
                last_name='Admin',
                email=admin['email'],
                password=password_hash,
                role='admin'
            )
            db_models['product_images'].create(**image)
        yield {'admin': admin, 'image': image}
    finally:
        clear_tables(db, SESSION_DATA_TABLES)


@pytest.fixture(autouse=True)
def clean_test_data(db: MySQLDatabase, request: pytest.FixtureRequest) -> Iterator[None]:
    """Empty the test data tables after every test, including failed setup.

    Args:
        db: Connected local test database.
        request: Pytest fixture request for stopping an unhealthy session.

    Yields:
        Control to the test and its operation-specific fixtures.

    Raises:
        CleanupError: Cleanup failed and the remaining tests must not run.
    """
    try:
        yield
    finally:
        try:
            clear_tables(db, TEST_DATA_TABLES)
        except CleanupError:
            # Pytest reads this attribute when deciding whether to run the next test.
            request.session.shouldstop = 'Test database cleanup failed'  # noqa
            raise


@pytest.fixture
def brand_factory(api: ApiClient, db_models: dict[str, type[Model]]) -> Callable[[], dict[str, str]]:
    """Provide a factory for test-owned brands.

    Args:
        api: Guest API client.
        db_models: Reflected catalog models.

    Returns:
        A callable returning the expected nested brand representation.
    """

    created_ids: set[str] = set()

    def create_brand() -> dict[str, str]:
        """Create a unique brand and return its expected catalog fields.

        Returns:
            Brand ID and name.

        Raises:
            ValueError: The saved brand ID was already used in the test.
        """
        marker = uuid4().hex
        payload = {'name': f'Brand {marker}', 'slug': f'brand-{marker}'}
        response = api.store_brand(payload)
        row = db_models['brands'].get_by_id(response.json()['id'])
        if row.id in created_ids:
            raise ValueError(f'Catalog setup: duplicate brand ID {row.id}')
        created_ids.add(row.id)
        return {'id': row.id, 'name': row.name}

    return create_brand


@pytest.fixture
def category_factory(api: ApiClient, db_models: dict[str, type[Model]]) -> Callable[..., dict[str, str]]:
    """Provide a factory for test-owned categories.

    Args:
        api: Guest API client.
        db_models: Reflected catalog models.

    Returns:
        A callable returning the expected nested category representation.
    """

    created_ids: set[str] = set()

    def create_category(*, parent_id: str | None = None) -> dict[str, str]:
        """Create a unique category, optionally below an existing parent.

        Args:
            parent_id: Existing parent category ID, if any.

        Returns:
            Category ID, name and slug.

        Raises:
            ValueError: The saved category ID was already used or the parent is incorrect.
        """
        marker = uuid4().hex
        payload = {'name': f'Category {marker}', 'slug': f'category-{marker}'}
        response = api.store_category({**payload, 'parent_id': parent_id})
        row = db_models['categories'].get_by_id(response.json()['id'])
        if row.id in created_ids:
            raise ValueError(f'Catalog setup: duplicate category ID {row.id}')
        created_ids.add(row.id)
        if row.parent_id != parent_id:
            raise ValueError(f'Catalog setup: wrong parent for category {row.id}')
        return {'id': row.id, 'name': row.name, 'slug': row.slug}

    return create_category


@pytest.fixture
def product_factory(
    api: ApiClient,
    db_models: dict[str, type[Model]],
    reference_data: dict[str, dict[str, str]],
    brand_factory: Callable[[], dict[str, str]],
    category_factory: Callable[..., dict[str, str]],
) -> Callable[..., list[dict[str, Any]]]:
    """Provide a factory for creating catalog products through the API.

    Args:
        api: Guest API client.
        db_models: Reflected catalog models.
        reference_data: Session-owned reference data.
        brand_factory: Factory for catalog brands.
        category_factory: Factory for catalog categories.

    Returns:
        A callable that creates products and returns their expected representations.
    """

    def create_products(
        count: int | None = None,
        *,
        products: list[ProductData] | None = None,
        brand: dict[str, str] | None = None,
        category: dict[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        """Create a batch of products sharing a brand, category and reference image.

        Args:
            count: Number of products with default fields; defaults to one.
            products: Explicit product data, one instance per product.
            brand: Existing brand representation; creates one if omitted.
            category: Existing category representation; creates one if omitted.

        Returns:
            Expected product representations read from the database in creation order.

        Raises:
            ValueError: Invalid inputs or saved products unsuitable for the catalog scenario.
            TypeError: An item is not a ProductData instance.
        """
        if count is not None and products is not None:
            raise ValueError('Specify either count or products')
        if count is not None and count < 0:
            raise ValueError('Product count must be nonnegative')

        product_data = products if products is not None else [
            ProductData() for _ in range(count if count is not None else 1)
        ]
        if any(not isinstance(product, ProductData) for product in product_data):
            raise TypeError('All products must be ProductData instances')
        if not product_data:
            return []

        product_image = reference_data['image']
        marker = f'qa-{uuid4().hex}'
        brand = brand_factory() if brand is None else brand
        category = category_factory() if category is None else category

        product_ids = []
        for index, product in enumerate(product_data, start=1):
            payload = {
                'name': product.name if product.name is not None else f'Product {marker}-{index}',
                'description':
                    product.description if product.description is not None else f'Test product {marker}-{index}',
                'price': product.price,
                'stock': product.stock,
                'co2_rating': product.co2_rating,
                'is_location_offer': product.is_location_offer,
                'is_rental': product.is_rental,
                'brand_id': brand['id'],
                'category_id': category['id'],
                'product_image_id': product_image['id'],
            }
            # Sprint 5 currently returns 201 for creation, although OpenAPI lists 200.
            response = api.store_product(payload, expected_status_code=201)
            product_ids.append(response.json()['id'])

        expected = load_catalog_products(db_models, product_ids)
        for requested, saved in zip(product_data, expected, strict=True):
            if saved['brand']['id'] != brand['id'] or saved['category']['id'] != category['id']:
                raise ValueError(f"Catalog setup: incorrect brand or category for product {saved['id']}")
            if saved['is_rental'] != requested.is_rental:
                raise ValueError(f"Catalog setup: incorrect rental status for product {saved['id']}")
        return expected

    return create_products
