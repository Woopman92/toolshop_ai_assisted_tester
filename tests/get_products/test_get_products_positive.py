"""Documented product listing, pagination and filter scenarios."""

import allure
import pytest

from checkers.get_products import check_get_products_response
from tests.client import ApiClient

pytestmark = [allure.epic('GET /products - positive'), pytest.mark.positive]


@allure.feature('Product catalog')
class TestGetProducts:

    @allure.story('Return distinct consecutive pages')
    def test_paginate_products(self, api: ApiClient) -> None:
        first_page_response = api.get_products(params={'page': 1, 'sort': 'name,asc'})
        second_page_response = api.get_products(params={'page': 2, 'sort': 'name,asc'})

        first_page = check_get_products_response(first_page_response, expected_page=1)
        second_page = check_get_products_response(second_page_response, expected_page=2)
        assert {product['id'] for product in first_page}.isdisjoint(product['id'] for product in second_page)

    @allure.story('Return products within the price range in the requested order')
    @pytest.mark.parametrize('direction, reverse', [('asc', False), ('desc', True)], ids=['ascending', 'descending'])
    def test_filter_and_sort_by_price(self, api: ApiClient, direction: str, reverse: bool) -> None:
        min_price, max_price = 10, 30
        response = api.get_products(params={'between': f'price,{min_price},{max_price}', 'sort': f'price,{direction}'})

        products = check_get_products_response(response, expected_page=1)
        prices = [product['price'] for product in products]
        assert len(set(prices)) > 1
        assert all(min_price <= price <= max_price for price in prices)
        assert prices == sorted(prices, reverse=reverse)

    @allure.story('Filter the catalog by its existing brand and category')
    def test_filter_by_brand_and_category(self, api: ApiClient) -> None:
        catalog_response = api.get_products()
        products = check_get_products_response(catalog_response, expected_page=1)
        target = products[0]
        brand_id = target['brand']['id']
        category_id = target['category']['id']

        response = api.get_products(params={'by_brand': brand_id, 'by_category': category_id})

        filtered = check_get_products_response(response, expected_page=1)
        assert all(product['brand']['id'] == brand_id for product in filtered)
        assert all(product['category']['id'] == category_id for product in filtered)
