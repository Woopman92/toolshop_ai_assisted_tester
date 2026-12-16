"""Unspecified filter results observed on the local Sprint 5 stack."""

import allure
import pytest

from checkers.get_products import check_get_products_empty_response
from tests.client import ApiClient

pytestmark = [allure.epic('GET /products - negative'), pytest.mark.negative]


@allure.feature('Product catalog filters')
class TestGetProductsNoMatches:

    @allure.story('Return an empty page for a brand that does not exist')
    @pytest.mark.current_behavior
    def test_filter_by_unknown_brand(self, api: ApiClient) -> None:
        unknown_brand = '00000000000000000000000000'
        response = api.get_products(params={'by_brand': unknown_brand}, expected_status_code=200)

        # OpenAPI does not specify the empty-page result or its null range bounds.
        check_get_products_empty_response(response)
