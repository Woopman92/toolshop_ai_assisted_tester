# Project context — Toolshop Sprint 5

- Service and environment. Standard Toolshop Sprint 5 from `/Users/agrozniy/practice-software-testing`, with the API at `http://localhost:8091` for virtual environment tests and `http://host.docker.internal:8091` for test containers on Docker Desktop. The addresses are configurable through `TOOLSHOP_BASE_URL` and the Makefile's `TOOLSHOP_DOCKER_BASE_URL`, respectively. [Docker Desktop networking](https://docs.docker.com/desktop/features/networking/).
- API documentation. Swagger for the local instance is available at `http://localhost:8091/api/documentation`. The source snapshot is `sprint5/API/storage/api-docs/api-docs.json`.
- Authorized environment. Run all API tests and smoke checks on this local Docker Compose stack. The public site and its Swagger are documentation sources.
- Service lifecycle. Before an API test run, the Developer Agent starts the stack from the service repository with `SPRINT=sprint5 docker compose up -d` using the default development Compose setup. After the run and test cleanup, the agent runs `SPRINT=sprint5 docker compose stop` and checks that the services have stopped. The same teardown applies after test failures and partial startup failures for services started for the run, after collecting diagnostics. For mail, inventory and PDF scenarios, verify that the required background services are ready and wait for the relevant jobs to finish before stopping. [Docker setup](https://testsmith-io.github.io/practice-software-testing/#/getting-started?id=docker-setup).
- Minimal configuration. Catalog scenarios can use the minimal Compose stack. If nginx fails to resolve `phpmyadmin` in the development override, start it with `SPRINT=sprint5 docker compose -f docker-compose.yml up -d web`. Enable the required optional services for mail and background tasks. [Minimal setup](https://github.com/testsmith-io/practice-software-testing/blob/main/docs/getting-started.md#minimal-without-optional-services).
- Database preparation. The owner authorizes rebuilding and seeding the local Toolshop test database. Wait for MariaDB to become ready, then use `migrate:fresh --seed` against this dedicated database. Stopping the stack preserves its containers and data. [Database initialization](https://github.com/testsmith-io/practice-software-testing/blob/main/docs/getting-started.md#quick-start).
- Database verification. The owner authorizes direct database access for targeted persistence checks whose result cannot be verified through the API. Scope those queries to test-owned data.
- Database readiness. After starting the stack and preparing the test database, run `make db-ready` from the automation repository. It runs `php artisan migrate:status --pending=1` in the local API container. An unavailable database, missing migration table or pending migrations prevent the test run. The target only inspects migrations.
- API readiness. Before the test session, the pytest fixture checks HTTP `200` and the JSON body of `GET /status`. The expected `version` comes from `TOOLSHOP_VERSION` (default `5.0`). The expected `environment` is derived from the configured base URL and is `local` for localhost, loopback addresses and `host.docker.internal`, or `production` otherwise. The expected `app_name` is `Toolshop`. The fixture makes up to three attempts with a one-second retry delay and a three-second status timeout. It exits with a nonzero status and diagnostics after repeated failure. If a health endpoint is unavailable in another approved environment, use an agreed safe fallback with bounded retries and timeouts. Every API request has an explicit timeout.
- Test layout. Group tests by API category and operation in `tests/<category>/<operation>/`, for example `tests/product/get_products/`. Keep operation-specific test modules and fixtures in the operation directory.
- JSON response checks. Store operation-specific JSON Schema definitions in `schemas/` and validate them with `jsonschema` (Draft 2020-12). Each response checker verifies the media type, parses JSON once, checks the schema and then calls a separate value-checking function.

The following project details remain to be agreed before they are required by implementation.

- Authentication and secret sources:
- Operation-specific ownership, isolation and parallel execution details:
- Operation-specific cleanup mechanisms, accepted statuses, ID recovery and known limitations:
- Dependencies and mock configuration:
- Known contract discrepancies, approved xfail exceptions and defect references:
- Approved deviations from shared conventions:
- Project-specific testing strategy (if needed):
- Service-specific source-code data policy:
