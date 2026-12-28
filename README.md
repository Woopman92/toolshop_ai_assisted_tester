# Toolshop API Tests

## 1. Overview

A Python API test suite for [Practice Software Testing (Toolshop)](https://practicesoftwaretesting.com/), an online tool store designed for practicing software testing. The suite targets the standard Sprint 5 backend running locally.

Tests use pytest, Requests and JSON Schema to check HTTP status codes, response formats, schemas and field values. The suite is being developed, with initial coverage of `GET /products`.

Toolshop documentation:

- [Project documentation](https://testsmith-io.github.io/practice-software-testing/#/)
- [Sprint 5 documentation](https://github.com/testsmith-io/practice-software-testing/blob/main/docs/sprints/sprint5.md)
- [Docker setup](https://testsmith-io.github.io/practice-software-testing/#/getting-started?id=docker-setup)
- [Local Swagger API documentation](http://localhost:8091/api/documentation) (requires a running Toolshop instance)

## 2. Structure

```text
.
├── .codex/                    # Codex configuration and reviewer registration
├── .github/workflows/
│   ├── auto-pr.yml             # Open a PR on the first push of a new branch
│   └── tests.yml               # Run Python code quality checks using GHCR images
├── agents/                    # Developer and reviewer instructions
├── docs/
│   └── project_context.md      # Toolshop-specific project details
├── tests/
│   ├── client.py              # API endpoint paths and ApiClient methods
│   ├── session.py             # HTTP session and request authentication
│   ├── conftest.py            # Shared fixtures, API readiness and database cleanup
│   └── product/
│       └── get_products/      # GET /products test modules
├── checkers/                  # Response schema and value checks
│   ├── get_products.py
│   └── errors.py              # Cleanup error type
├── schemas/                   # Operation-specific JSON Schema definitions
│   └── get_products.py
├── helpers/                   # Shared test helpers
│   └── database.py            # Database connection and cleanup table lists
├── constants.py               # Test configuration and public defaults
├── pyproject.toml             # Poetry dependencies and pytest configuration
├── poetry.lock                # Locked dependency versions
├── setup.cfg                  # isort, yapf and flake8 configuration
├── Dockerfile                 # Dependency and complete test images
├── docker-compose.test.yml    # Toolshop database cache override for local testing
├── .env.example               # Template for local configuration
├── .dockerignore              # Docker build context exclusions
├── .gitignore                 # Git exclusions for generated and local files
├── Makefile                   # Docker and virtual environment commands
├── AGENTS.md                  # Project development instructions
└── README.md                  # Project usage guide
```

Test directories follow `tests/<category>/<operation>/`. Each operation can contain positive and negative test modules and its own fixtures.

## 3. Requirements

| Run mode | Required tools |
| --- | --- |
| Both | Git, GNU Make, Docker Engine or Docker Desktop with Docker Compose for the local Toolshop service |
| Docker | A running Docker daemon and network access from the test container to the local API |
| Virtual environment | Python 3.11, Poetry (2.1.3 is used in the test image) and a project `.venv` |

The Make commands use a POSIX shell. Docker image builds require access to the Docker registry and PyPI. Local dependency installation requires access to PyPI. The default container API address uses the Docker Desktop host name `host.docker.internal`. The default Toolshop development stack requires free host ports `4200`, `8091`, `8000`, `3306`, `1025` and `1080`.

### Prepare the local Toolshop service

Clone the service source and the test repository into the same parent directory, or use existing checkouts.

```sh
git clone https://github.com/testsmith-io/practice-software-testing.git
git clone https://github.com/Woopman92/toolshop_ai_assisted_tester.git
```

Start the standard Sprint 5 service from its repository with the test cache override. This stores Laravel's API cache in the dedicated MariaDB database, allowing the pytest cleanup to remove cached responses.

```sh
cd practice-software-testing
SPRINT=sprint5 docker compose -f docker-compose.yml -f docker-compose.override.yml \
  -f ../toolshop_ai_assisted_tester/docker-compose.test.yml up -d
```

The frontend is served at `http://localhost:4200` and the backend API at `http://localhost:8091`. Check that the API is reachable before running tests.

```sh
SPRINT=sprint5 docker compose ps -a
curl -i http://localhost:8091/status
```

If the frontend opens but the API connection is refused, inspect the nginx (`web`) container logs.

```sh
SPRINT=sprint5 docker compose logs --tail=50 web phpmyadmin
```

If nginx exits with `host not found in upstream "phpmyadmin"` (for example, after phpMyAdmin fails to start with a PHP OPcache error), recreate the web container using the base Compose configuration and the test cache override. The base nginx configuration supports API access without phpMyAdmin.

```sh
SPRINT=sprint5 docker compose -f docker-compose.yml \
  -f ../toolshop_ai_assisted_tester/docker-compose.test.yml up -d web
curl -i http://localhost:8091/status
```

The status endpoint should return HTTP 200 and JSON containing `version`, `environment` and `app_name`.

Wait for MariaDB to be ready, then initialize the dedicated test database. The following command deletes its existing tables and recreates the schema. Run it only against a dedicated local test database. At the start of each pytest session, the `db` fixture deletes all existing rows from the business tables, API cache, `product_images` and `users`. See the [cleanup lists](helpers/database.py). The GET /products fixtures insert image metadata and catalog data with Peewee before querying the API. After every test, the shared cleanup fixture empties the listed business tables and API cache, including after a failed test setup. The shared image is cleared after the session. Keep the database exclusive to sequential test runs.

```sh
SPRINT=sprint5 docker compose exec laravel-api php artisan migrate:fresh
```

Mark the dedicated database once after initialization and again after each `migrate:fresh`. The `db` fixture checks for the marker and all cleanup tables before deleting any rows. For an existing dedicated database with current migrations, run only the marker command.

```sh
SPRINT=sprint5 docker compose exec -T laravel-api php artisan tinker \
  --execute="DB::statement('CREATE TABLE IF NOT EXISTS toolshop_pytest (id INT PRIMARY KEY)');"
```

Switch to the test repository and create your local configuration from `.env.example`. Set `TOOLSHOP_COMPOSE_FILE` in `.env` to the path of the service's base `docker-compose.yml`, relative to the test repository or absolute. The provided example assumes the repositories are next to each other. Then check the database migration status and cache configuration before running pytest.

```sh
cd ../toolshop_ai_assisted_tester
test -f .env || cp .env.example .env
make db-ready
```

Create `.env` only once and keep your local settings in it. Make loads it automatically, and Git ignores it. The API is available at `http://localhost:8091`. A session-level check of `GET /status` with bounded retries verifies API availability, version and environment before running scenarios.

After completing API tests and cleanup, stop the service from its repository.

```sh
cd ../practice-software-testing
SPRINT=sprint5 docker compose stop
```

## 4. Code Style

- Follow `setup.cfg`. Use isort with one import per line, yapf with Google style and four-space indentation, and flake8 with a maximum line length of 120 characters.
- Add function type annotations. Write comments and Google-style docstrings in English. Use applicable `Args`, `Returns` or `Yields`, and `Raises` sections. For `check_` functions, use `@allure.step` for the summary.
- Use snake_case category and operation directory names. Name test modules `test_<operation>_positive.py` or `test_<operation>_negative.py` and apply the corresponding pytest marker.
- Group related tests into classes and label scenarios with `allure.story`, classes with `allure.feature`, and endpoint groups with `allure.epic`.
- Arrange scenarios in preparation, request and verification order. Send requests through `ApiClient`, store the response and validate its schema before checking values.
- Use test-owned data for write scenarios, clean it up after tests and keep credentials out of source code and logs unless they are public demo credentials.
- Run the formatting and quality commands before committing changes. See [AGENTS.md](AGENTS.md) for the shared development conventions.

## 5. Docker Run

From the test repository, with Docker running and the Toolshop service prepared:

```sh
make build        # Build the complete test image
make test         # Run API tests
make test-allure  # Run tests and archive Allure results
make lint         # Check imports, formatting and lint rules
make vulture      # Scan for potentially unused Python code
make deadfixtures # Check for unused pytest fixtures
make format       # Apply isort and yapf to the host sources
```

Container commands build the test image by default and use Docker's build cache. Python and Poetry are installed in the image. Code quality checks and formatting can run independently of the Toolshop service. Run `make help` to list the available commands.

Use `PYTEST_ARGS` to select scenarios or pass additional pytest options.

```sh
make test PYTEST_ARGS="tests/product/get_products -q"
make test PYTEST_ARGS="-m positive -q"
make test PYTEST_ARGS="--collect-only -q"
```

The default container API URL is `http://host.docker.internal:8091`. If necessary, configure a host address reachable from the container using `TOOLSHOP_DOCKER_BASE_URL`.

## 6. Virtual Environment Run

From the test repository, install the locked dependencies, including development tools, into a project-local `.venv`.

```sh
POETRY_VIRTUALENVS_IN_PROJECT=true poetry install --with dev --no-root
```

Run the local commands through Poetry using Make.

```sh
make test-local
make test-allure-local
make lint-local
make vulture-local
make deadfixtures-local
make format-local
```

The local test target uses `http://localhost:8091` by default and accepts the same pytest options.

```sh
make test-local PYTEST_ARGS="tests/product/get_products -q"
make test-local PYTEST_ARGS="-m positive -q"
```

Peewee reflects the `product_images`, `brands`, `categories`, `products` and `product_specs` tables in a session-scoped fixture before they are needed. The models follow the current migrated database schema automatically. Test collection and code quality checks can run without a database connection.

## 7. Configuration and Reports

| Make variable | Default | Purpose |
| --- | --- | --- |
| `TOOLSHOP_BASE_URL` | `http://localhost:8091` | API address for virtual environment tests |
| `TOOLSHOP_DOCKER_BASE_URL` | `http://host.docker.internal:8091` | API address for container tests |
| `TOOLSHOP_VERSION` | `5.0` | Expected API version in the readiness response |
| `TOOLSHOP_TIMEOUT` | `10` | Regular API request timeout in seconds |
| `TOOLSHOP_DB_NAME` | `toolshop` | Dedicated local test database |
| `TOOLSHOP_DB_PORT` | `3306` | Local MariaDB port |
| `TOOLSHOP_DB_USER` | `user` | Database username from the local Compose configuration |
| `TOOLSHOP_DB_PASSWORD` | Local Compose default | Database password (set through the environment when overriding) |
| `TOOLSHOP_COMPOSE_FILE` | Set in local `.env` | Service Compose file for `make db-ready` |
| `IMAGE` | `toolshop-api-tests:local` | Complete locally built test image |
| `PYTEST_ARGS` | Empty | Additional pytest arguments |

Pass overrides on the Make command line when needed.

```sh
make test-local TOOLSHOP_TIMEOUT=15 PYTEST_ARGS="-q"
```

`TOOLSHOP_COMPOSE_FILE` can also be supplied through the shell environment when it is absent from `.env`, or on the Make command line to override the local file. For direct pytest runs from an IDE, this variable is only needed by the separate `make db-ready` command. The IDE can load the project's `.env` as environment variables if desired.

The readiness check derives the expected environment from the API URL. It expects `local` for localhost, loopback addresses and `host.docker.internal`.

Both Allure targets produce raw results in `allure_reports/results/` and a ZIP archive at `allure_reports/results.zip`. To view an interactive report, install the Allure Report 2 command-line tool and run:

```sh
allure serve allure_reports/results
```

## 8. GitHub Actions

The [code quality workflow](.github/workflows/tests.yml) runs Lint, Vulture and Dead fixtures as separate checks. It pulls a reusable dependency image from GitHub Container Registry and runs the checks against the current checkout. The [automatic PR workflow](.github/workflows/auto-pr.yml) opens a pull request on the first push of a new branch.
