"""Local API client and session readiness fixtures."""

import math
import os
from collections.abc import Iterator
from time import sleep
from urllib.parse import urlsplit

import pytest
from requests import RequestException

from constants import BASE_URL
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
    base_url = os.getenv('TOOLSHOP_BASE_URL', BASE_URL).rstrip('/')
    timeout = float(os.getenv('TOOLSHOP_TIMEOUT', str(REQUEST_TIMEOUT)))
    target = urlsplit(base_url)
    if target.scheme != 'http' or target.hostname not in {'localhost', '127.0.0.1', '::1', 'host.docker.internal'}:
        pytest.exit('TOOLSHOP_BASE_URL must point to the local Toolshop stack over HTTP', returncode=2)
    if not math.isfinite(timeout) or timeout <= 0:
        pytest.exit('TOOLSHOP_TIMEOUT must be a finite positive number', returncode=2)

    with ApiSession() as session:
        session.headers['Accept'] = 'application/json'
        yield ApiClient(session, base_url, timeout)


@pytest.fixture(scope='session', autouse=True)
def service_available(api: ApiClient) -> None:
    """Check the local Sprint 5 API before running scenarios.

    Args:
        api: Client connected to the local stack.

    Raises:
        pytest.exit.Exception: The local stack does not become ready.
    """
    failures = []
    for attempt in range(1, HEALTH_ATTEMPTS + 1):
        try:
            status_response = api.get_status()
            content_type = status_response.headers.get('Content-Type', '').partition(';')[0].strip().lower()
            assert content_type == 'application/json'
            status = status_response.json()
            assert isinstance(status, dict)
            assert isinstance(status.get('version'), str) and status['version'].split('.')[0] == '5'
            assert status.get('environment') == 'local'
            assert status.get('app_name') == 'Toolshop'
        except (RequestException, ValueError, AssertionError) as error:
            failures.append(f'Attempt {attempt}: {type(error).__name__}: {error}')
            if attempt < HEALTH_ATTEMPTS:
                sleep(HEALTH_RETRY_DELAY)
        else:
            return

    pytest.exit('Local Toolshop Sprint 5 failed readiness checks:\n' + '\n'.join(failures), returncode=2)
