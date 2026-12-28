"""Catalog-specific setup fixtures."""

from collections.abc import Callable
from operator import itemgetter
from typing import Any
from uuid import uuid4

import pytest
from peewee import Model

from helpers.models import ProductData
from tests.client import ApiClient


@pytest.fixture
def specification_factory(api: ApiClient, db_models: dict[str, type[Model]],
                          reference_data: dict[str, dict[str, str]]) -> Callable[[dict[str, Any], str, str], None]:
    """Provide a factory for attaching specifications through the authenticated API.

    Args:
        api: API client with guest defaults.
        db_models: Reflected catalog models.
        reference_data: Session-owned administrator credentials.

    Returns:
        A callable adding a specification to a product.
    """
    login_response = api.login(reference_data['admin'])
    token = login_response.json()['access_token']
    specs = db_models['product_specs']
    expected: list[tuple[str, str, str]] = []

    def create_specification(product: dict[str, Any], name: str, value: str) -> None:
        """Attach a specification to a previously created product.

        Args:
            product: Expected representation of an owned product.
            name: Specification name.
            value: Specification value.

        Raises:
            ValueError: The saved specifications do not match the filter setup.
        """
        api.store_product_spec(product['id'], {'spec_name': name, 'spec_value': value}, token=token)
        expected.append((product['id'], name, value))
        saved = specs.select(specs.product, specs.spec_name, specs.spec_value).tuples()
        if sorted(saved) != sorted(expected):
            raise ValueError(f"Catalog setup: incorrect specifications after adding {name} to {product['id']}")

    return create_specification


@pytest.fixture
def numbered_products(product_factory: Callable[..., list[dict[str, Any]]]) -> Callable[[int], list[dict[str, Any]]]:
    """Provide numbered catalog products for name sorting checks.

    Args:
        product_factory: API factory for creating a batch of products.

    Returns:
        A callable returning expected products in ascending name order.
    """

    def create_numbered_products(count: int) -> list[dict[str, Any]]:
        """Create even-numbered products first to distinguish name order from creation order.

        Args:
            count: Number of products to create.

        Returns:
            Expected products sorted by name.

        Raises:
            ValueError: Saved names differ from the numbered sorting setup.
        """
        marker = uuid4().hex
        numbers = list(range(2, count + 1, 2)) + list(range(1, count + 1, 2))
        names = [f'Product {marker}-{number:02}' for number in numbers]
        products = product_factory(products=[ProductData(name=name) for name in names])
        if [product['name'] for product in products] != names:
            raise ValueError('Catalog setup: incorrect names for sorted pagination')
        return sorted(products, key=itemgetter('name'))

    return create_numbered_products


@pytest.fixture
def rated_products(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Create products spanning the eco-friendly and other ratings.

    Args:
        product_factory: API factory for creating a batch of products.

    Returns:
        Saved products in A, B, C order.

    Raises:
        ValueError: The saved ratings cannot represent the eco filter scenario.
    """
    ratings = ['A', 'B', 'C']
    products = product_factory(products=[ProductData(co2_rating=rating) for rating in ratings])
    if [product['co2_rating'] for product in products] != ratings:
        raise ValueError('Catalog setup: incorrect CO2 ratings for the eco filter')
    return products


@pytest.fixture
def sortable_products(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Create products with distinct name and numeric price orders.

    Args:
        product_factory: API factory for creating products.

    Returns:
        Saved products in Bravo, Alpha, Charlie order.

    Raises:
        ValueError: Saved names or prices differ from the sorting inputs.
    """
    marker = uuid4().hex
    data = [
        ProductData(name=f'{marker} Bravo', price=9.99),
        ProductData(name=f'{marker} Alpha', price=20.90),
        ProductData(name=f'{marker} Charlie', price=20.10)
    ]
    products = product_factory(products=data)
    if [product['name'] for product in products] != [item.name for item in data]:
        raise ValueError('Invalid name sorting setup')
    if [product['price'] for product in products] != [item.price for item in data]:
        raise ValueError('Invalid price sorting setup')
    return products


@pytest.fixture
def price_range_products(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Prepare products inside, outside and at both ends of the price range.

    Args:
        product_factory: API factory for creating products.

    Returns:
        Saved products in creation order.

    Raises:
        ValueError: The saved prices do not preserve the range boundaries.
    """
    prices = [30.01, 20, 9.99, 30, 10]
    products = product_factory(products=[ProductData(price=price) for price in prices])
    if [product['price'] for product in products] != prices:
        raise ValueError('Invalid price range setup')
    return products


@pytest.fixture
def search_products(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Prepare name matches and a description-only match for hammer.

    Args:
        product_factory: API factory for creating products.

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
        product_factory: API factory for creating products.
        brand_factory: API factory for creating brands.
        category_factory: API factory for creating categories.

    Returns:
        The primary brand and category batch in creation order, including out-of-range prices.

    Raises:
        ValueError: The saved prices do not distinguish the filter cases.
    """
    brand_a, brand_b = brand_factory(), brand_factory()
    category_x, category_y = category_factory(), category_factory()
    prices = [*range(20, 10, -1), 9.99, 30.01]
    products = product_factory(
        products=[ProductData(price=price) for price in prices], brand=brand_a, category=category_x
    )
    other_brand = product_factory(products=[ProductData(price=10)], brand=brand_b, category=category_x)
    other_category = product_factory(products=[ProductData(price=15.50)], brand=brand_a, category=category_y)
    saved_prices = [product['price'] for product in products + other_brand + other_category]
    if saved_prices != [*prices, 10, 15.50]:
        raise ValueError('Invalid combined filter setup')
    return products


@pytest.fixture
def empty_filter_result(product_factory: Callable[..., list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Prepare a nonempty catalog excluded by the name and price queries.

    Args:
        product_factory: API factory for creating products.

    Returns:
        The empty list expected for both queries.

    Raises:
        ValueError: The saved products do not meet the empty-result conditions.
    """
    prices = [9.99, 30.01]
    products = product_factory(products=[ProductData(price=price) for price in prices])
    if [product['price'] for product in products] != prices:
        raise ValueError('Invalid empty price range setup')
    if any('no-matching-product' in product['name'].lower() for product in products):
        raise ValueError('Unexpected name match in empty-result setup')
    return []
