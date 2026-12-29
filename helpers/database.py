"""Connection configuration for the local Toolshop database."""

from decimal import Decimal
from typing import Any

from peewee import SQL
from peewee import Model
from peewee import MySQLDatabase
from peewee import Table

from checkers.errors import CleanupError
from constants import DB_HOST
from constants import DB_NAME
from constants import DB_PASSWORD
from constants import DB_PORT
from constants import DB_TIMEOUT
from constants import DB_USER
from constants import ENVIRONMENT

# Business tables in foreign-key dependency order, followed by the API cache.
TEST_DATA_TABLES = (
    'contact_request_replies',
    'contact_requests',
    'favorites',
    'cart_items',
    'carts',
    'invoice_items',
    'payments',
    'payment_bank_transfer_details',
    'payment_credit_card_details',
    'payment_gift_card_details',
    'payment_cash_on_delivery_details',
    'payment_bnpl_details',
    'invoices',
    'product_specs',
    'products',
    'categories',
    'brands',
    'downloads',
    'cache',
)
SESSION_DATA_TABLES = ('product_images', )


def configure_database() -> MySQLDatabase:
    """Configure the connection to the dedicated local Toolshop database.

    Returns:
        The configured database object, without opening a connection.

    Raises:
        ValueError: The API points outside the local environment or the port is invalid.
    """
    if ENVIRONMENT != 'local':
        raise ValueError('Database access requires the dedicated local Toolshop environment')
    return MySQLDatabase(
        DB_NAME,
        host=DB_HOST,
        port=int(DB_PORT),
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=DB_TIMEOUT,
        read_timeout=DB_TIMEOUT,
        write_timeout=DB_TIMEOUT
    )


def clear_tables(db: MySQLDatabase, tables: tuple[str, ...]) -> None:
    """Remove all rows from the specified tables in the dedicated test database.

    Args:
        db: Connected, approved local test database.
        tables: Tables to clear, in foreign-key dependency order.

    Raises:
        CleanupError: One or more tables could not be emptied.
    """
    failures = []
    for name in tables:
        table = Table(name).bind(db)
        try:
            with db.atomic():
                # Categories may reference other categories in the same table.
                if name == 'categories':
                    table.update({table.c.parent_id: None}).execute()
                table.delete().execute()
                if table.select(SQL('1')).exists():
                    raise CleanupError('Table still contains data after deletion')
        except Exception as error:
            failures.append(f'{name}: {type(error).__name__}: {error}')
    if failures:
        raise CleanupError('Database cleanup failed:\n' + '\n'.join(failures))


def load_catalog_products(
    db_models: dict[str, type[Model]],
    inserted_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Build guest catalog representations from persisted products and their relations.

    Args:
        db_models: Reflected catalog models.
        inserted_rows: Product values passed to insert_many in fixture order.

    Returns:
        Expected catalog entries in insertion order.

    Raises:
        ValueError: An ID is repeated or a product or required relation is missing.
        AssertionError: The saved product fields differ from the inserted values.
    """
    product_ids = [row['id'] for row in inserted_rows]
    product = db_models['products']
    brand = db_models['brands']
    category = db_models['categories']
    image = db_models['product_images']
    query = product.select(product, brand, category, image)
    query = query.join_from(product, brand).join_from(product, category).join_from(product, image)
    by_id = {row.id: row for row in query.where(product.id.in_(product_ids))}
    if len(by_id) != len(product_ids) or by_id.keys() != set(product_ids):
        raise ValueError('Catalog setup requires distinct saved products with all relations')

    expected_by_id = {row['id']: {**row, 'price': Decimal(str(row['price']))} for row in inserted_rows}
    saved_by_id = {
        row.id: {
            'id': row.id,
            'name': row.name,
            'description': row.description,
            'price': row.price,
            'stock': row.stock,
            'co2_rating': row.co2_rating,
            'is_location_offer': row.is_location_offer,
            'is_rental': row.is_rental,
            'brand_id': row.brand_id,
            'category_id': row.category_id,
            'product_image_id': row.product_image_id,
        } for row in by_id.values()
    }
    assert saved_by_id == expected_by_id, 'Catalog setup differs from the inserted data'

    expected = []
    for product_id in product_ids:
        row = by_id[product_id]
        expected.append({
            'id': row.id,
            'name': row.name,
            'description': row.description,
            'price': float(row.price),
            'is_location_offer': bool(row.is_location_offer),
            'is_rental': bool(row.is_rental),
            'in_stock': (row.stock or 0) > 0,
            'co2_rating': row.co2_rating,
            'is_eco_friendly': (row.co2_rating or '').upper() in {'A', 'B'},
            'brand': {'id': row.brand.id, 'name': row.brand.name},
            'category': {'id': row.category.id, 'name': row.category.name, 'slug': row.category.slug},
            'product_image': {
                'id': row.product_image.id,
                'by_name': row.product_image.by_name,
                'by_url': row.product_image.by_url,
                'source_name': row.product_image.source_name,
                'source_url': row.product_image.source_url,
                'file_name': row.product_image.file_name,
                'title': row.product_image.title,
            },
        })
    return expected
