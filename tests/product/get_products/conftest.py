"""Test-owned catalog data for the GET /products scenarios."""

from collections.abc import Callable
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

import pytest
from peewee import MySQLDatabase
from peewee import Table
from requests import Response

from checkers.errors import CleanupError
from tests.client import ApiClient


@dataclass
class OwnedRecord:
    """A creation attempt and its unique recovery marker."""

    table: str
    marker_field: str
    marker: str
    delete: Callable[[str, str], Response]
    record_id: str | None = None

    def remember_id(self, response: Response) -> str:
        """Register a returned identifier immediately after creation.

        Args:
            response: Successful creation response.

        Returns:
            The assigned identifier.

        Raises:
            ValueError: The response does not contain a usable identifier.
        """
        record_id = response.json().get('id')
        if not isinstance(record_id, str) or not record_id:
            raise ValueError(f'Creation did not return an ID for {self.table} with marker {self.marker}')
        self.record_id = record_id
        return record_id

    def find_owned_id(self, db: MySQLDatabase) -> str | None:
        """Identify the owned row by its unique setup marker.

        Args:
            db: Local database connection.

        Returns:
            The uniquely identified record or None if it does not exist.

        Raises:
            CleanupError: More than one record matches the ownership marker.
        """
        table = Table(self.table)
        rows = list(
            table.select(table.c.id).where(getattr(table.c, self.marker_field) == self.marker).dicts().execute(db)
        )
        if len(rows) > 1:
            raise CleanupError(f'Ambiguous ownership in {self.table} for marker {self.marker}')
        return rows[0]['id'] if rows else None


def cleanup_catalog(records: list[OwnedRecord], db: MySQLDatabase, token: str) -> None:
    """Remove every registered catalog record in reverse dependency order.

    Args:
        records: Creation attempts in setup order.
        db: Database connection for ownership verification and recovery.
        token: Administrator token for API deletion.

    Raises:
        CleanupError: One or more records could not be cleaned up.
    """
    failures = []
    for record in reversed(records):
        try:
            owned_id = record.find_owned_id(db)
            if record.record_id is not None and record.record_id != owned_id:
                failures.append(
                    f'{record.table}, marker={record.marker}: returned ID {record.record_id}, owned ID {owned_id}'
                )
            if owned_id is not None:
                record.record_id = owned_id
                record.delete(owned_id, token)
                if record.find_owned_id(db) is not None:
                    raise CleanupError('Record still exists after successful deletion')
        except Exception as error:
            failures.append(f'{record.table}, ID={record.record_id}, marker={record.marker}: {error}')
    if failures:
        raise CleanupError('Catalog cleanup failed:\n' + '\n'.join(failures))


@pytest.fixture
def expected_products(api: ApiClient, db: MySQLDatabase, admin_token: str,
                      product_image: dict[str, str]) -> Iterator[list[dict[str, Any]]]:
    """Create two products with distinct values in the empty catalog.

    Args:
        api: Guest API client.
        db: Local database connection for ownership recovery.
        admin_token: Administrator credential for API cleanup.
        product_image: Session-owned image metadata.

    Yields:
        Expected product representations derived from the input and assigned IDs.

    Raises:
        AssertionError: The catalog is not empty before the test.
        CleanupError: Test-owned catalog records could not be removed.
    """
    products = Table('products')
    assert not list(products.select(products.c.id).limit(1).execute(db)), 'Expected an empty test catalog before setup'

    marker = f'qa-{uuid4().hex}'
    records: list[OwnedRecord] = []
    try:
        brand_data = {'name': f'Brand {marker}', 'slug': f'brand-{marker}'}
        brand = OwnedRecord('brands', 'slug', brand_data['slug'], api.delete_brand)
        records.append(brand)
        brand_response = api.store_brand(brand_data)
        brand_id = brand.remember_id(brand_response)

        category_data = {'name': f'Category {marker}', 'slug': f'category-{marker}'}
        category = OwnedRecord('categories', 'slug', category_data['slug'], api.delete_category)
        records.append(category)
        category_response = api.store_category(category_data)
        category_id = category.remember_id(category_response)

        expected = []
        for index, price, stock, rating, location_offer in [(1, 10.0, 5, 'A', True), (2, 25.0, 0, 'C', False)]:
            payload = {
                'name': f'Product {marker}-{index}',
                'description': f'Test product {index}',
                'price': price,
                'stock': stock,
                'co2_rating': rating,
                'is_location_offer': location_offer,
                'is_rental': False,
                'brand_id': brand_id,
                'category_id': category_id,
                'product_image_id': product_image['id'],
            }
            product = OwnedRecord('products', 'name', payload['name'], api.delete_product)
            records.append(product)
            # Sprint 5 currently returns 201 for creation, although OpenAPI lists 200.
            response = api.store_product(payload, expected_status_code=201)
            product_id = product.remember_id(response)
            expected.append({
                'id': product_id,
                'name': payload['name'],
                'description': payload['description'],
                'price': price,
                'is_location_offer': location_offer,
                'is_rental': False,
                'in_stock': stock > 0,
                'co2_rating': rating,
                'is_eco_friendly': rating in {'A', 'B'},
                'brand': {'id': brand_id, 'name': brand_data['name']},
                'category': {'id': category_id, **category_data},
                'product_image': product_image.copy(),
            })
        yield expected
    finally:
        cleanup_catalog(records, db, admin_token)
