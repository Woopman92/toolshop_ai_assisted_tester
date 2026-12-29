"""Local API client and session readiness fixtures."""

import math
import os
from collections.abc import Callable
from collections.abc import Iterator
from time import sleep
from typing import Any
from uuid import uuid4

import pytest
import ulid
from peewee import Model
from peewee import MySQLDatabase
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
    """Open the dedicated local Toolshop database and clear test data before the session.

    Args:
        service_available: API readiness dependency, completed before any database access.

    Yields:
        A connected database using the PyMySQL driver.

    Raises:
        pytest.exit.Exception: The database configuration is invalid or the API is not local.
        CleanupError: One or more tables could not be emptied.
    """
    try:
        database = configure_database()
    except ValueError as error:
        pytest.exit(str(error), returncode=2)
    with database.connection_context():
        tables = (*TEST_DATA_TABLES, *SESSION_DATA_TABLES, 'users')
        available = set(database.get_tables())
        if 'toolshop_pytest' not in available:
            pytest.exit('Missing toolshop_pytest marker. Prepare the dedicated test database first.', returncode=2)
        missing = set(tables) - available
        if missing:
            pytest.exit(f'Missing test tables: {sorted(missing)}', returncode=2)
        clear_tables(database, tables)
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
    tables = ['product_images', 'brands', 'categories', 'products', 'product_specs']
    models = Introspector.from_database(db).generate_models(table_names=tables)
    missing = set(tables) - models.keys()
    if missing:
        raise RuntimeError(f'Missing database models: {sorted(missing)}')
    return models


@pytest.fixture(scope='session', autouse=True)
def product_image_id(db: MySQLDatabase, db_models: dict[str, type[Model]]) -> Iterator[str]:
    """Create the image shared by the local test session.

    Args:
        db: Connected local database.
        db_models: Reflected reference table models.

    Yields:
        The ID of the session-owned product image.
    """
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
        db_models['product_images'].create(**image)
        yield image_id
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
def brand_factory(db_models: dict[str, type[Model]]) -> Callable[[], dict[str, str]]:
    """Provide a factory for test-owned brands.

    Args:
        db_models: Reflected catalog models.

    Returns:
        A callable returning the expected nested brand representation.
    """

    def create_brand() -> dict[str, str]:
        """Create a unique brand and return its expected catalog fields.

        Returns:
            Brand ID and name.
        """
        marker = uuid4().hex
        row = db_models['brands'].create(id=str(ulid.new()), name=f'Brand {marker}', slug=f'brand-{marker}')
        return {'id': row.id, 'name': row.name}

    return create_brand


@pytest.fixture
def category_factory(db_models: dict[str, type[Model]]) -> Callable[..., dict[str, str]]:
    """Provide a factory for test-owned categories.

    Args:
        db_models: Reflected catalog models.

    Returns:
        A callable returning the expected nested category representation.
    """

    def create_category(*, parent_id: str | None = None) -> dict[str, str]:
        """Create a unique category, optionally below an existing parent.

        Args:
            parent_id: Existing parent category ID, if any.

        Returns:
            Category ID, name and slug.
        """
        marker = uuid4().hex
        row = db_models['categories'].create(
            id=str(ulid.new()), name=f'Category {marker}', slug=f'category-{marker}', parent_id=parent_id
        )
        return {'id': row.id, 'name': row.name, 'slug': row.slug}

    return create_category


@pytest.fixture
def product_factory(
    db_models: dict[str, type[Model]],
    product_image_id: str,
    brand_factory: Callable[[], dict[str, str]],
    category_factory: Callable[..., dict[str, str]],
) -> Callable[..., list[dict[str, Any]]]:
    """Provide a factory for inserting catalog products with Peewee.

    Args:
        db_models: Reflected catalog models.
        product_image_id: Session-owned image ID.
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
            products: Explicit product data, one instance per product. Omitted IDs receive fresh ULIDs.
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

        marker = f'qa-{uuid4().hex}'
        brand = brand_factory() if brand is None else brand
        category = category_factory() if category is None else category

        rows = []
        for index, product in enumerate(product_data, start=1):
            rows.append({
                'id': product.id if product.id is not None else str(ulid.new()),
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
                'product_image_id': product_image_id,
            })
        db_models['products'].insert_many(rows).execute()
        expected = load_catalog_products(db_models, [row['id'] for row in rows])
        for requested, saved in zip(product_data, expected, strict=True):
            if saved['brand']['id'] != brand['id'] or saved['category']['id'] != category['id']:
                raise ValueError(f"Catalog setup: incorrect brand or category for product {saved['id']}")
            if saved['is_rental'] != requested.is_rental:
                raise ValueError(f"Catalog setup: incorrect rental status for product {saved['id']}")
        return expected

    return create_products
