"""Positive scenarios for retrieving the product catalog."""

from collections.abc import Callable
from typing import Any
from uuid import uuid4

import allure
import pytest

from checkers.get_products import check_get_products_response
from constants import PRODUCTS_PER_PAGE
from helpers.models import ProductData
from tests.client import ApiClient
from tests.client import ProductSort

pytestmark = [allure.epic('GET /products - positive'), pytest.mark.positive]


@allure.feature('Product catalog')
class TestGetProducts:

    @allure.story('Return both products and compute guest stock and eco flags without query parameters')
    @pytest.mark.current_behavior
    def test_get_products_without_parameters(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        expected_products = product_factory(
            products=[
                ProductData(price=10.0, stock=1, co2_rating='A', is_location_offer=True),
                ProductData(price=25.0, stock=0, co2_rating='C', is_location_offer=False),
            ]
        )
        response = api.get_products()
        # The contract does not define the stock threshold or the ratings that set the eco flag.
        check_get_products_response(response, expected_products, expected_page=1, expected_total=2)


@allure.feature('Catalog pagination')
class TestGetProductsPagination:

    @allure.story('Return complete and partial pages in the requested order')
    @pytest.mark.parametrize(
        'count, page', [(9, 1), (10, 1), (10, 2), (18, 1), (18, 2)],
        ids=[
            '9-products-page-1', '10-products-page-1', '10-products-page-2', '18-products-page-1', '18-products-page-2'
        ]
    )
    def test_get_products_pagination(
        self, api: ApiClient, numbered_products: Callable[[int], list[dict[str, Any]]], count: int, page: int
    ) -> None:
        products = numbered_products(count)
        start = (page - 1) * PRODUCTS_PER_PAGE
        end = start + PRODUCTS_PER_PAGE
        ascending_page = products[start:end]
        descending_page = products[::-1][start:end]

        ascending_response = api.get_products(sort='name,asc', page=page)
        descending_response = api.get_products(sort='name,desc', page=page)

        check_get_products_response(ascending_response, ascending_page, page, count, check_order=True)
        check_get_products_response(descending_response, descending_page, page, count, check_order=True)

    @allure.story('Default to the first sorted page when page is omitted')
    def test_get_products_without_page_parameter(
        self, api: ApiClient, numbered_products: Callable[[int], list[dict[str, Any]]]
    ) -> None:
        expected = numbered_products(10)[:PRODUCTS_PER_PAGE]
        response = api.get_products(sort='name,asc')
        check_get_products_response(response, expected, 1, 10, check_order=True)

    @allure.story('Return a full first page without query parameters')
    def test_get_products_default_page_limit(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        products = product_factory(10)
        response = api.get_products()
        check_get_products_response(response, products, 1, 10, allow_page_subset=True)

    @allure.story('Return any one catalog product on the unsorted second page')
    def test_get_products_unsorted_second_page(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        products = product_factory(10)
        response = api.get_products(page=2)
        check_get_products_response(response, products, 2, 10, allow_page_subset=True)

    @allure.story('Return an empty page beyond the last page')
    @pytest.mark.current_behavior
    def test_get_products_page_beyond_last(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        product_factory(10)
        response = api.get_products(page=3)
        # OpenAPI does not define out-of-range pages or null boundaries.
        check_get_products_response(response, [], 3, 10)


@allure.feature('Catalog sorting')
class TestGetProductsSorting:

    @allure.story('Sort products by name or price in either direction')
    @pytest.mark.parametrize(
        'sort, order', [('name,asc', [1, 0, 2]), ('name,desc', [2, 0, 1]), ('price,asc', [0, 2, 1]),
                        ('price,desc', [1, 2, 0])],
        ids=['name-asc', 'name-desc', 'price-asc', 'price-desc']
    )
    def test_get_products_sort(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], sort: ProductSort, order: list[int]
    ) -> None:
        marker = uuid4().hex
        products = product_factory(
            products=[
                ProductData(name=f'{marker} Bravo', price=9.99),
                ProductData(name=f'{marker} Alpha', price=20.90),
                ProductData(name=f'{marker} Charlie', price=20.10)
            ]
        )
        expected = [products[index] for index in order]
        response = api.get_products(sort=sort)
        check_get_products_response(response, expected, 1, 3, check_order=True)


@allure.feature('Catalog filtering')
class TestGetProductsFilters:

    @allure.story('Include both price boundaries with and without sorting')
    @pytest.mark.current_behavior
    def test_get_products_price_range(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        products = product_factory(products=[ProductData(price=price) for price in [30.01, 20, 9.99, 30, 10]])
        expected = [products[4], products[1], products[3]]
        unsorted_response = api.get_products(between='price,10,30')
        sorted_response = api.get_products(between='price,10,30', sort='price,asc')
        # The contract does not specify whether both price boundaries are inclusive.
        check_get_products_response(unsorted_response, expected, 1, 3)
        check_get_products_response(sorted_response, expected, 1, 3, check_order=True)

    @allure.story('Filter by brand, category or their intersection')
    @pytest.mark.parametrize(
        'filters, order', [('brand', [0, 1]), ('category', [0, 2]), ('both', [0])],
        ids=['brand', 'category', 'combined']
    )
    def test_get_products_brand_and_category(
        self,
        api: ApiClient,
        product_factory: Callable[..., list[dict[str, Any]]],
        brand_factory: Callable[[], dict[str, str]],
        category_factory: Callable[..., dict[str, str]],
        filters: str,
        order: list[int]
    ) -> None:
        brand_a, brand_b = brand_factory(), brand_factory()
        category_x, category_y = category_factory(), category_factory()
        products = [
            product_factory(brand=brand, category=category)[0]
            for brand, category in [(brand_a, category_x), (brand_a, category_y), (brand_b,
                                                                                   category_x), (brand_b, category_y)]
        ]
        queries = {
            'brand': {'by_brand': brand_a['id']},
            'category': {'by_category': category_x['id']},
            'both': {'by_brand': brand_a['id'], 'by_category': category_x['id']},
        }
        response = api.get_products(**queries[filters])
        check_get_products_response(response, [products[index] for index in order], 1, len(order))

    @allure.story('Filter by multiple brands and categories')
    @pytest.mark.parametrize(
        'filters, order',
        [
            pytest.param('brand', [0, 1, 2, 3], marks=pytest.mark.current_behavior),
            ('category', [0, 1, 3, 4]),
            pytest.param('both', [0, 1, 3], marks=pytest.mark.current_behavior),
        ],
        ids=['brands', 'categories', 'combined']
    )
    def test_get_products_multiple_brands_and_categories(
        self,
        api: ApiClient,
        product_factory: Callable[..., list[dict[str, Any]]],
        brand_factory: Callable[[], dict[str, str]],
        category_factory: Callable[..., dict[str, str]],
        filters: str,
        order: list[int]
    ) -> None:
        brand_a, brand_b, brand_c = [brand_factory() for _ in range(3)]
        category_x, category_y, category_z = [category_factory() for _ in range(3)]
        combinations = [(brand_a, category_x), (brand_a, category_y), (brand_a, category_z), (brand_b, category_y),
                        (brand_c, category_x), (brand_c, category_z)]
        products = [product_factory(brand=brand, category=category)[0] for brand, category in combinations]
        # The contract does not define the comma-separated format for multiple brand IDs.
        brands = ','.join([brand_a['id'], brand_b['id']])
        categories = ','.join([category_x['id'], category_y['id']])
        queries = {
            'brand': {'by_brand': brands},
            'category': {'by_category': categories},
            'both': {'by_brand': brands, 'by_category': categories}
        }
        response = api.get_products(**queries[filters])
        check_get_products_response(response, [products[index] for index in order], 1, len(order))

    @allure.story('Filter by a parent or child category slug')
    @pytest.mark.current_behavior
    @pytest.mark.parametrize('category_index, order', [(0, [0, 1]), (1, [1])], ids=['parent', 'child'])
    def test_get_products_category_slug(
        self,
        api: ApiClient,
        product_factory: Callable[..., list[dict[str, Any]]],
        brand_factory: Callable[[], dict[str, str]],
        category_factory: Callable[..., dict[str, str]],
        category_index: int,
        order: list[int]
    ) -> None:
        brand = brand_factory()
        parent = category_factory()
        categories = [parent, category_factory(parent_id=parent['id']), category_factory()]
        products = [product_factory(brand=brand, category=category)[0] for category in categories]
        response = api.get_products(by_category_slug=categories[category_index]['slug'])
        # The documentation does not specify inclusion of the parent and its direct children.
        check_get_products_response(response, [products[index] for index in order], 1, len(order))

    @allure.story('Select products for sale or rental')
    @pytest.mark.parametrize('rental, index', [(True, 1), (False, 0)], ids=['rental', 'sale'])
    def test_get_products_rental_filter(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], rental: bool, index: int
    ) -> None:
        products = product_factory(products=[ProductData(), ProductData(is_rental=True)])
        response = api.get_products(is_rental=rental)
        check_get_products_response(response, [products[index]], 1, 1)

    @allure.story('Exclude rental products when the rental filter is omitted')
    @pytest.mark.current_behavior
    def test_get_products_default_rental_filter(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        products = product_factory(products=[ProductData(), ProductData(is_rental=True)])
        response = api.get_products()
        # The OpenAPI contract does not specify a default for is_rental.
        check_get_products_response(response, [products[0]], 1, 1)

    @allure.story('Select environmentally friendly products')
    @pytest.mark.current_behavior
    def test_get_products_eco_friendly_filter(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        products = product_factory(products=[ProductData(co2_rating=rating) for rating in ['A', 'B', 'C']])
        # The contract does not specify that the eco filter selects ratings A and B.
        response = api.get_products(eco_friendly=True)
        check_get_products_response(response, products[:2], 1, 2)

    @allure.story('Return products with all CO2 ratings when the eco filter is inactive')
    @pytest.mark.current_behavior
    @pytest.mark.parametrize('eco_friendly', [False, None], ids=['false', 'omitted'])
    def test_get_products_inactive_eco_filter(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], eco_friendly: bool | None
    ) -> None:
        products = product_factory(products=[ProductData(co2_rating=rating) for rating in ['A', 'B', 'C']])
        response = api.get_products(eco_friendly=eco_friendly)
        # The documentation does not define the semantics of false or omitted eco_friendly.
        check_get_products_response(response, products, 1, 3)

    @allure.story('Search for a substring of the product name')
    @pytest.mark.current_behavior
    def test_get_products_search_by_name(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        marker = uuid4().hex
        products = product_factory(
            products=[
                ProductData(name=f'{marker} Small hammer drill'),
                ProductData(name=f'{marker} Sledgehammers'),
                ProductData(name=f'{marker} Saw', description=f'{marker} Includes a hammer')
            ]
        )
        # The contract does not specify substring matching in names alone.
        response = api.get_products(q='hammer')
        check_get_products_response(response, products[:2], 1, 2)

    @allure.story('Apply brand, category and price filters before sorting and pagination')
    def test_get_products_combined_filters_sort_pagination(
        self,
        api: ApiClient,
        product_factory: Callable[..., list[dict[str, Any]]],
        brand_factory: Callable[[], dict[str, str]],
        category_factory: Callable[..., dict[str, str]]
    ) -> None:
        brand_a, brand_b = brand_factory(), brand_factory()
        category_x, category_y = category_factory(), category_factory()
        products = product_factory(
            products=[ProductData(price=price) for price in range(20, 10, -1)] +
            [ProductData(price=9.99), ProductData(price=30.01)],
            brand=brand_a,
            category=category_x
        )
        product_factory(products=[ProductData(price=10)], brand=brand_b, category=category_x)
        product_factory(products=[ProductData(price=15.50)], brand=brand_a, category=category_y)
        expected = list(reversed(products[:10]))
        filters = {
            'by_brand': brand_a['id'], 'by_category': category_x['id'], 'between': 'price,10,30', 'sort': 'price,asc'
        }
        first_response = api.get_products(**filters, page=1)
        second_response = api.get_products(**filters, page=2)
        check_get_products_response(first_response, expected[:PRODUCTS_PER_PAGE], 1, 10, check_order=True)
        check_get_products_response(second_response, expected[PRODUCTS_PER_PAGE:], 2, 10, check_order=True)


@allure.feature('Product specification filters')
class TestGetProductsSpecifications:

    @allure.story('Select products with the requested material')
    @pytest.mark.current_behavior
    def test_get_products_specification_filter(
        self,
        api: ApiClient,
        product_factory: Callable[..., list[dict[str, Any]]],
        specification_factory: Callable[[dict[str, Any], str, str], None]
    ) -> None:
        products = product_factory(4)
        for product, material in zip(products, ['Steel', 'Steel', 'Wood']):
            specification_factory(product, 'Material', material)
        specification_factory(products[2], 'Finish', 'Steel')
        specification_factory(products[3], 'Finish', 'Steel')
        # The contract does not define the syntax or require both fields to match one specification.
        response = api.get_products(by_spec='Material:Steel')
        check_get_products_response(response, products[:2], 1, 2)

    @allure.story('Select products by multiple specification values and names')
    @pytest.mark.current_behavior
    @pytest.mark.parametrize(
        'spec, order', [('Material:Steel|Wood', [0, 1, 2, 3]), ('Material:Steel|Wood,Color:Red', [0, 2])],
        ids=['multiple-values', 'multiple-specifications']
    )
    def test_get_products_multiple_specifications(
        self,
        api: ApiClient,
        product_factory: Callable[..., list[dict[str, Any]]],
        specification_factory: Callable[[dict[str, Any], str, str], None],
        spec: str,
        order: list[int]
    ) -> None:
        products = product_factory(5)
        for product, (material, color) in zip(products,
                                              [('Steel', 'Red'), ('Steel', 'Blue'), ('Wood', 'Red'), ('Wood', 'Blue'),
                                               ('Aluminum', 'Red')]):
            specification_factory(product, 'Material', material)
            specification_factory(product, 'Color', color)
        response = api.get_products(by_spec=spec)
        # The contract does not define the pipe-separated OR and comma-separated AND semantics.
        check_get_products_response(response, [products[index] for index in order], 1, len(order))


@allure.feature('Empty catalog pages')
@pytest.mark.current_behavior
class TestGetProductsEmptyResult:

    @allure.story('Return an empty page for an empty catalog')
    def test_get_products_empty_catalog(self, api: ApiClient) -> None:
        response = api.get_products()
        # OpenAPI specifies integer bounds; the local paginator returns null for an empty page.
        check_get_products_response(response, [], 1, 0)

    @allure.story('Return an empty page when a valid filter has no matching products')
    @pytest.mark.parametrize(
        'q, between', [('no-matching-product', None), (None, 'price,10,30')], ids=['name', 'price-range']
    )
    def test_get_products_no_matching_products(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], q: str | None, between: str | None
    ) -> None:
        product_factory(products=[ProductData(price=9.99), ProductData(price=30.01)])
        response = api.get_products(q=q, between=between)
        # OpenAPI specifies integer bounds; the local paginator returns null for an empty page.
        check_get_products_response(response, [], 1, 0)
