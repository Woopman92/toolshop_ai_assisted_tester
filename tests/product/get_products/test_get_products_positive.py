"""Positive scenarios for retrieving the product catalog."""

from collections.abc import Callable
from operator import itemgetter
from typing import Any
from uuid import uuid4

import allure
import pytest

from checkers.get_products import check_get_products_response
from constants import PRODUCTS_PER_PAGE
from helpers.models import ProductData
from tests.client import ApiClient

pytestmark = [allure.epic('GET /products - positive'), pytest.mark.positive]


@allure.feature('Product catalog')
class TestGetProducts:

    @allure.story('Return the first product page without query parameters')
    def test_get_products_without_parameters(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        expected_products = product_factory(
            products=[
                ProductData(price=10.0, stock=5, co2_rating='A', is_location_offer=True),
                ProductData(price=25.0, stock=0, co2_rating='C', is_location_offer=False),
            ]
        )
        response = api.get_products()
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
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], count: int, page: int
    ) -> None:
        marker = uuid4().hex
        products = product_factory(
            products=[ProductData(name=f'Product {marker}-{index:02}') for index in range(count, 0, -1)]
        )
        start = (page - 1) * PRODUCTS_PER_PAGE
        expected = sorted(products, key=itemgetter('name'))[start:start + PRODUCTS_PER_PAGE]
        response = api.get_products(params={'sort': 'name,asc', 'page': page})
        check_get_products_response(response, expected, page, count, check_order=True)

    @allure.story('Default to the first sorted page when page is omitted')
    def test_get_products_without_page_parameter(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        marker = uuid4().hex
        products = product_factory(
            products=[ProductData(name=f'Product {marker}-{index:02}') for index in range(10, 0, -1)]
        )
        expected = sorted(products, key=itemgetter('name'))[:PRODUCTS_PER_PAGE]
        response = api.get_products(params={'sort': 'name,asc'})
        check_get_products_response(response, expected, 1, 10, check_order=True)

    @allure.story('Return a full first page without query parameters')
    def test_get_products_default_page_limit(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        products = product_factory(10)
        response = api.get_products()
        check_get_products_response(response, products, 1, 10, allow_page_subset=True)

    @allure.story('Return an empty page beyond the last page')
    @pytest.mark.current_behavior
    def test_get_products_page_beyond_last(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        product_factory(10)
        response = api.get_products(params={'page': 3})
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
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], sort: str, order: list[int]
    ) -> None:
        marker = uuid4().hex
        products = product_factory(
            products=[
                ProductData(name=f'{marker} Bravo', price=10),
                ProductData(name=f'{marker} Alpha', price=30),
                ProductData(name=f'{marker} Charlie', price=20)
            ]
        )
        expected = [products[index] for index in order]
        response = api.get_products(params={'sort': sort, 'by_brand': products[0]['brand']['id']})
        check_get_products_response(response, expected, 1, 3, check_order=True)


@allure.feature('Catalog filtering')
class TestGetProductsFilters:

    @allure.story('Include both price boundaries')
    def test_get_products_price_range(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        products = product_factory(products=[ProductData(price=price) for price in [30.01, 20, 9.99, 30, 10]])
        response = api.get_products(
            params={'between': 'price,10,30', 'by_brand': products[0]['brand']['id'], 'sort': 'price,asc'}
        )
        check_get_products_response(response, [products[4], products[1], products[3]], 1, 3, check_order=True)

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
        response = api.get_products(params=queries[filters])
        check_get_products_response(response, [products[index] for index in order], 1, len(order))

    @allure.story('Filter by multiple brands and categories')
    @pytest.mark.parametrize(
        'filters, order', [('brand', [0, 1, 2]), ('category', [0, 2, 3]), ('both', [0, 2])],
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
        products = [
            product_factory(brand=brand, category=category)[0]
            for brand, category in [(brand_a,
                                     category_x), (brand_a,
                                                   category_z), (brand_b,
                                                                 category_y), (brand_c,
                                                                               category_x), (brand_c, category_z)]
        ]
        brands = ','.join([brand_a['id'], brand_b['id']])
        categories = ','.join([category_x['id'], category_y['id']])
        queries = {
            'brand': {'by_brand': brands},
            'category': {'by_category': categories},
            'both': {'by_brand': brands, 'by_category': categories}
        }
        response = api.get_products(params=queries[filters])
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
        response = api.get_products(
            params={'by_brand': brand['id'], 'by_category_slug': categories[category_index]['slug']}
        )
        # The documentation does not specify inclusion of the parent and its direct children.
        check_get_products_response(response, [products[index] for index in order], 1, len(order))

    @allure.story('Select products for sale or rental')
    @pytest.mark.parametrize('rental, index', [('true', 1), ('false', 0)], ids=['rental', 'sale'])
    def test_get_products_rental_filter(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], rental: str, index: int
    ) -> None:
        products = product_factory(products=[ProductData(), ProductData(is_rental=True)])
        response = api.get_products(params={'by_brand': products[0]['brand']['id'], 'is_rental': rental})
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
    def test_get_products_eco_friendly_filter(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        products = product_factory(products=[ProductData(co2_rating=rating) for rating in ['A', 'B', 'C']])
        response = api.get_products(params={'by_brand': products[0]['brand']['id'], 'eco_friendly': 'true'})
        check_get_products_response(response, products[:2], 1, 2)

    @allure.story('Return products with all CO2 ratings when the eco filter is inactive')
    @pytest.mark.current_behavior
    @pytest.mark.parametrize('params', [{'eco_friendly': 'false'}, {}], ids=['false', 'omitted'])
    def test_get_products_inactive_eco_filter(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], params: dict[str, str]
    ) -> None:
        products = product_factory(products=[ProductData(co2_rating=rating) for rating in ['A', 'B', 'C']])
        response = api.get_products(params={'by_brand': products[0]['brand']['id'], **params})
        # The documentation does not define the semantics of false or omitted eco_friendly.
        check_get_products_response(response, products, 1, 3)

    @allure.story('Search for a substring of the product name')
    def test_get_products_search_by_name(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]]
    ) -> None:
        marker = uuid4().hex
        products = product_factory(
            products=[
                ProductData(name=f'{marker} Small hammer drill'),
                ProductData(name=f'{marker} Precision hammerhead tool'),
                ProductData(name=f'{marker} Saw', description=f'{marker} Includes a hammer')
            ]
        )
        response = api.get_products(params={'by_brand': products[0]['brand']['id'], 'q': 'hammer'})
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
        params = {
            'by_brand': brand_a['id'], 'by_category': category_x['id'], 'between': 'price,10,30', 'sort': 'price,asc'
        }
        first_response = api.get_products(params={**params, 'page': 1})
        second_response = api.get_products(params={**params, 'page': 2})
        check_get_products_response(first_response, expected[:PRODUCTS_PER_PAGE], 1, 10, check_order=True)
        check_get_products_response(second_response, expected[PRODUCTS_PER_PAGE:], 2, 10, check_order=True)


@allure.feature('Product specification filters')
class TestGetProductsSpecifications:

    @allure.story('Select products with the requested material')
    def test_get_products_specification_filter(
        self,
        api: ApiClient,
        product_factory: Callable[..., list[dict[str, Any]]],
        specification_factory: Callable[[dict[str, Any], str, str], None]
    ) -> None:
        products = product_factory(4)
        for product, material in zip(products, ['Steel', 'Steel', 'Wood']):
            specification_factory(product, 'Material', material)
        specification_factory(products[3], 'Finish', 'Steel')
        response = api.get_products(params={'by_brand': products[0]['brand']['id'], 'by_spec': 'Material:Steel'})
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
        response = api.get_products(params={'by_brand': products[0]['brand']['id'], 'by_spec': spec})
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
        'params', [{'q': 'no-matching-product'}, {'between': 'price,10,30'}], ids=['name', 'price-range']
    )
    def test_get_products_no_matching_products(
        self, api: ApiClient, product_factory: Callable[..., list[dict[str, Any]]], params: dict[str, str]
    ) -> None:
        product_factory(products=[ProductData(price=9.99), ProductData(price=30.01)])
        response = api.get_products(params=params)
        # OpenAPI specifies integer bounds; the local paginator returns null for an empty page.
        check_get_products_response(response, [], 1, 0)
