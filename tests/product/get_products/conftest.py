"""Catalog-specific setup fixtures."""

from collections.abc import Callable
from typing import Any
from uuid import uuid4

import pytest
import ulid
from peewee import Model

from helpers.models import ProductData


@pytest.fixture
def specification_factory(db_models: dict[str, type[Model]]) -> Callable[[dict[str, Any], str, str], None]:
    """Provide a factory for attaching product specifications with Peewee.

    Args:
        db_models: Reflected catalog models.

    Returns:
        A callable adding a specification to a product.
    """

    def create_specification(product: dict[str, Any], name: str, value: str) -> None:
        """Attach a specification to a previously created product.

        Args:
            product: Expected representation of an owned product.
            name: Specification name.
            value: Specification value.
        """
        db_models['product_specs'].create(
            id=str(ulid.new()), product_id=product['id'], spec_name=name, spec_value=value
        )

    return create_specification


@pytest.fixture
def default_order_products(
    product_factory: Callable[..., list[dict[str, Any]]]
) -> Callable[[int], list[dict[str, Any]]]:
    """Provide a catalog with ID order distinct from insertion, name and price order.

    Args:
        product_factory: Peewee factory for creating products.

    Returns:
        A callable creating a catalog of the requested size in insertion order.
    """

    def create_products(count: int) -> list[dict[str, Any]]:
        """Place the largest ID near the middle and the smallest last.

        Args:
            count: Number of products to create.

        Returns:
            Saved products in insertion order.
        """
        ids = sorted(str(ulid.new()) for _ in range(count))
        middle = count // 2
        insertion_ids = [*ids[1:middle], ids[-1], *ids[middle:-1], ids[0]]
        return product_factory(
            products=[
                ProductData(id=product_id, price=index) for index, product_id in enumerate(insertion_ids, start=1)
            ]
        )

    return create_products


@pytest.fixture
def nonmatching_filter_products(product_factory: Callable[..., list[dict[str, Any]]]) -> None:
    """Keep matching rows a small fraction of the catalog for the observed index scans.

    Args:
        product_factory: Creates products in an unrelated category outside the price and eco filters.
    """
    product_factory(products=[ProductData(price=50, co2_rating='C') for _ in range(64)])


@pytest.fixture
def category_slug_products(
    category_factory: Callable[..., dict[str, str]],
    brand_factory: Callable[[], dict[str, str]],
    product_factory: Callable[..., list[dict[str, Any]]]
) -> list[dict[str, Any]]:
    """Create parent, child and unrelated products with IDs opposite to category order.

    Args:
        category_factory: Factory for categories and their children.
        brand_factory: Factory for the shared brand.
        product_factory: Factory for products in each category.

    Returns:
        Saved products in parent, child and unrelated category order.
    """
    parent = category_factory()
    categories = [parent, category_factory(parent_id=parent['id']), category_factory()]
    ids = sorted(str(ulid.new()) for _ in categories)
    brand = brand_factory()
    by_category = {}
    # Both insertion order and ascending product IDs run opposite to ascending category IDs.
    for index, category in enumerate(sorted(categories, key=lambda item: item['id'], reverse=True)):
        data = ProductData(id=ids[index], name=f'{brand["name"]} {index}', price=10 + index)
        by_category[category['id']] = product_factory(products=[data], brand=brand, category=category)[0]
    return [by_category[category['id']] for category in categories]


@pytest.fixture
def rated_products(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Create products spanning the eco-friendly and other ratings.

    Args:
        product_factory: Peewee factory for creating a batch of products.

    Returns:
        Saved products in B, A, C insertion order.
    """
    ids = sorted(str(ulid.new()) for _ in range(3))
    marker = uuid4().hex
    data = [
        ProductData(id=ids[0], name=f'{marker} Alpha', price=10, co2_rating='B'),
        ProductData(id=ids[2], name=f'{marker} Bravo', price=20, co2_rating='A'),
        ProductData(id=ids[1], name=f'{marker} Charlie', price=30, co2_rating='C')
    ]
    return product_factory(products=data)


@pytest.fixture
def sortable_products(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Create products with distinct name and numeric price orders.

    Args:
        product_factory: Peewee factory for creating products.

    Returns:
        Saved products in Bravo, Alpha, Charlie order.
    """
    marker = uuid4().hex
    ids = sorted(str(ulid.new()) for _ in range(3))
    data = [
        ProductData(id=ids[0], name=f'{marker} Bravo', price=9.99),
        ProductData(id=ids[1], name=f'{marker} Alpha', price=20.90),
        ProductData(id=ids[2], name=f'{marker} Charlie', price=20.10)
    ]
    return product_factory(products=data)


@pytest.fixture
def price_range_products(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Prepare products inside, outside and at both ends of the price range.

    Args:
        product_factory: Peewee factory for creating products.

    Returns:
        Saved products in creation order.
    """
    prices = [30.01, 20, 9.99, 30, 10]
    ids = sorted(str(ulid.new()) for _ in prices)
    return product_factory(products=[ProductData(id=pid, price=price) for pid, price in zip(ids, prices)])


@pytest.fixture
def search_products(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Prepare name matches and a description-only match for hammer.

    Args:
        product_factory: Peewee factory for creating products.

    Returns:
        Saved products with the two name matches first.

    Raises:
        ValueError: The saved text does not distinguish the search cases.
    """
    marker = uuid4().hex
    products = product_factory(
        products=[
            ProductData(name=f'{marker} Small hammer drill'),
            ProductData(name=f'{marker} Sledgehammers'),
            ProductData(name=f'{marker} Saw', description=f'{marker} Includes a hammer')
        ]
    )
    name_matches = ['hammer' in product['name'].lower() for product in products]
    if name_matches != [True, True, False]:
        raise ValueError('Invalid search setup')
    second_name = products[1]['name'].lower()
    if 'sledgehammers' not in second_name or second_name.count('hammer') != 1:
        raise ValueError('Invalid inside-word search setup')
    if 'hammer' not in products[2]['description'].lower():
        raise ValueError('Missing description-only match in search setup')
    return products


@pytest.fixture
def combined_filter_products(
    product_factory: Callable[..., list[dict[str, Any]]],
    brand_factory: Callable[[], dict[str, str]],
    category_factory: Callable[..., dict[str, str]]
) -> list[dict[str, Any]]:
    """Prepare a catalog with exclusions for each combined filter.

    Args:
        product_factory: Peewee factory for creating products.
        brand_factory: Peewee factory for creating brands.
        category_factory: Peewee factory for creating categories.

    Returns:
        The primary brand and category batch in creation order, including out-of-range prices.
    """
    brand_a, brand_b = brand_factory(), brand_factory()
    category_x, category_y = category_factory(), category_factory()
    # The lowest matching price is inside the insertion, ID and name sequences.
    # It appears alone on page two only under the requested descending price order.
    prices = [20, 11, *range(19, 11, -1), 9.99, 30.01]
    ids = sorted(str(ulid.new()) for _ in prices)
    data = [
        ProductData(id=product_id, name=f'{brand_a["name"]} {index:02}', price=price)
        for index, (product_id, price) in enumerate(zip(ids, prices))
    ]
    products = product_factory(products=data, brand=brand_a, category=category_x)
    product_factory(products=[ProductData(price=10)], brand=brand_b, category=category_x)
    product_factory(products=[ProductData(price=15.50)], brand=brand_a, category=category_y)
    return products


@pytest.fixture
def empty_filter_result(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Prepare a nonempty catalog excluded by the name and price queries.

    Args:
        product_factory: Peewee factory for creating products.

    Returns:
        The empty list expected for both queries.

    Raises:
        ValueError: A product name matches the search term.
    """
    prices = [9.99, 30.01]
    products = product_factory(products=[ProductData(price=price) for price in prices])
    if any('no-matching-product' in product['name'].lower() for product in products):
        raise ValueError('Unexpected name match in empty-result setup')
    return []
