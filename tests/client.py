"""Client for the Toolshop Sprint 5 API."""

from dataclasses import dataclass
from typing import Any
from typing import Literal

from requests import Response

from constants import HEALTH_TIMEOUT
from tests.session import ApiSession
from tests.session import BearerAuth

STATUS_PATH = '/status'
PRODUCTS_PATH = '/products'
BRANDS_PATH = '/brands'
CATEGORIES_PATH = '/categories'
LOGIN_PATH = '/users/login'
PRODUCT_SPECS_PATH = '/products/{product_id}/specs'

ProductSort = Literal['name,asc', 'name,desc', 'price,asc', 'price,desc']


@dataclass
class ApiClient:
    """Send requests with a bounded timeout and validate the HTTP status."""

    session: ApiSession
    base_url: str
    timeout: float

    def _request(
        self,
        method: str,
        path: str,
        expected_status_code: int,
        *,
        timeout: float | None = None,
        params: dict[str, str | int] | None = None,
        payload: dict[str, Any] | None = None,
        token: str | None = None
    ) -> Response:
        """Send an API request and validate the HTTP status.

        Args:
            method: HTTP method.
            path: Endpoint path.
            expected_status_code: Required HTTP status.
            timeout: Optional request timeout override in seconds.
            params: Optional query parameters.
            payload: Optional JSON request body.
            token: Optional per-request bearer token.

        Returns:
            The response with the expected status.

        Raises:
            AssertionError: The response status differs from the expected status.
            requests.RequestException: The request fails.
        """
        response = self.session.request(
            method,
            f'{self.base_url}{path}',
            params=params,
            json=payload,
            auth=BearerAuth(token) if token is not None else None,
            timeout=self.timeout if timeout is None else timeout,
            allow_redirects=False
        )
        assert response.status_code == expected_status_code, (
            f'{method} {path}: expected HTTP {expected_status_code}, received HTTP {response.status_code}'
        )
        return response

    def get_status(self, *, expected_status_code: int = 200) -> Response:
        """Return the API readiness response.

        Args:
            expected_status_code: Required HTTP status.

        Returns:
            The status response.
        """
        return self._request('GET', STATUS_PATH, expected_status_code, timeout=HEALTH_TIMEOUT)

    def get_products(
        self,
        *,
        page: int | None = None,
        sort: ProductSort | None = None,
        by_brand: str | None = None,
        by_category: str | None = None,
        by_category_slug: str | None = None,
        is_rental: bool | None = None,
        eco_friendly: bool | None = None,
        between: str | None = None,
        q: str | None = None,
        by_spec: str | None = None,
        expected_status_code: int = 200
    ) -> Response:
        """Return a product page, omitting query parameters set to None.

        The Sprint 5 OpenAPI definition for GET /products omits q, by_category_slug,
        eco_friendly and by_spec. The Toolshop guide lists them for QUERY /products
        and explains that the equivalent GET endpoint supports the same criteria.
        https://github.com/testsmith-io/practice-software-testing/blob/main/docs/http-query-method.md#supported-endpoints

        Args:
            page: One-based page number.
            sort: Sort by name or price, e.g. 'name,asc' or 'price,desc'.
            by_brand: Brand ID or comma-separated brand IDs.
            by_category: Category ID or comma-separated category IDs.
            by_category_slug: Category slug.
            is_rental: True for rental products, False for products for sale.
            eco_friendly: True to select CO2 ratings A and B. False leaves all ratings eligible.
            between: Inclusive price range, e.g. 'price,10,30'.
            q: Substring to match in product names.
            by_spec: Specification filter, e.g. 'Material:Steel' or 'Material:Steel|Wood,Color:Red'.
            expected_status_code: Required HTTP status.

        Returns:
            The product page response.
        """
        criteria = {
            'page': page,
            'sort': sort,
            'by_brand': by_brand,
            'by_category': by_category,
            'by_category_slug': by_category_slug,
            'is_rental': str(is_rental).lower() if is_rental is not None else None,
            'eco_friendly': str(eco_friendly).lower() if eco_friendly is not None else None,
            'between': between,
            'q': q,
            'by_spec': by_spec,
        }
        params = {key: value for key, value in criteria.items() if value is not None}
        return self._request('GET', PRODUCTS_PATH, expected_status_code, params=params)

    def store_brand(self, payload: dict[str, Any], *, expected_status_code: int = 201) -> Response:
        """Create a brand.

        Args:
            payload: Brand creation data.
            expected_status_code: Required HTTP status.

        Returns:
            The creation response.
        """
        return self._request('POST', BRANDS_PATH, expected_status_code, payload=payload)

    def store_category(self, payload: dict[str, Any], *, expected_status_code: int = 201) -> Response:
        """Create a category.

        Args:
            payload: Category creation data.
            expected_status_code: Required HTTP status.

        Returns:
            The creation response.
        """
        return self._request('POST', CATEGORIES_PATH, expected_status_code, payload=payload)

    def store_product(self, payload: dict[str, Any], *, expected_status_code: int = 200) -> Response:
        """Create a product.

        Args:
            payload: Product creation data.
            expected_status_code: Required HTTP status.

        Returns:
            The creation response.
        """
        return self._request('POST', PRODUCTS_PATH, expected_status_code, payload=payload)

    def login(self, credentials: dict[str, str], *, expected_status_code: int = 200) -> Response:
        """Authenticate a user.

        Args:
            credentials: User email and password.
            expected_status_code: Required HTTP status.

        Returns:
            The login response.
        """
        return self._request('POST', LOGIN_PATH, expected_status_code, payload=credentials)

    def store_product_spec(
        self, product_id: str, payload: dict[str, str], *, token: str, expected_status_code: int = 201
    ) -> Response:
        """Add a specification to a product.

        Args:
            product_id: Product ID.
            payload: Specification name and value.
            token: Access token for the authorized user.
            expected_status_code: Required HTTP status.

        Returns:
            The specification creation response.
        """
        return self._request(
            'POST',
            PRODUCT_SPECS_PATH.format(product_id=product_id),
            expected_status_code,
            payload=payload,
            token=token
        )
