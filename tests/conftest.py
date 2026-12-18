"""Local API client and session readiness fixtures."""

import math
import os
from collections.abc import Iterator
from time import sleep

import pytest
from requests import RequestException

from constants import APP_NAME
from constants import APP_VERSION
from constants import BASE_URL
from constants import ENVIRONMENT
from constants import HEALTH_ATTEMPTS
from constants import HEALTH_RETRY_DELAY
from constants import REQUEST_TIMEOUT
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
