# Codex Backend API Automation Template

Copy the files, including the hidden `.codex/` directory, into a trusted local repository. Fill `docs/project_context.md` with approved service details; `docs/restful_booker_context.md` is an example, not an automatically active policy. Merge `.codex/config.toml` into existing configuration rather than overwriting unrelated settings. Restart the Codex session after configuration changes.

The primary Codex session is the Developer Agent. `AGENTS.md` directs it to read `agents/developer.md` and perform a local review using the built-in default reviewer or self-review. The owner can explicitly request the custom `code_reviewer` subagent registered in `.codex/agents/code_reviewer.toml`. The reviewer reads the shared rules, project context and its own role file. A signed-in local Codex client supports local delegation.

Start a local session in the repository. Smoke-test with: `Spawn the custom code_reviewer subagent to inspect the current task changes without modifying files. Wait for its report.` In CLI, use `/subagents` to inspect threads. For actual implementation tasks, follow the normal workflow in AGENTS.md. Close completed threads before spawning another when the concurrency limit is one.

The reviewer inherits parent sandbox and approval settings. Its read-only behavior is an instruction, not an enforced separate sandbox. Do not grant unnecessary permissions. Local execution does not imply local model inference. Review is required before requesting separate commit approval; no automatic commit or push.

The reviewer inherits the parent model; high reasoning is requested. Adjust if the chosen model does not support it. The configuration is based on current Codex documentation; verify it in your installed client.

## Automatic pull requests

The [Auto-PR workflow](.github/workflows/auto-pr.yml) opens a pull request into `main` on the first push of a new branch to `Woopman92/toolshop_ai_assisted_tester`. The branch must contain changes relative to `main`. The workflow checks for an existing open pull request before creating one. Later pushes update the same pull request. Review and merging remain manual.

For the repository's built-in `GITHUB_TOKEN` to open pull requests, enable **Settings → Actions → General → Workflow permissions → Allow GitHub Actions to create and approve pull requests**. Inspect the result in the **Actions** tab. If the creation job fails, fix the cause and rerun that job. [GitHub Actions repository settings](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository#preventing-github-actions-from-creating-or-approving-pull-requests).

## Python code quality

The [Python code quality workflow](.github/workflows/tests.yml) runs on pushes outside `main` and can be started manually from the **Actions** tab. Its independent jobs run `make lint` for isort, yapf and flake8, `make vulture` for unused Python code, and `make deadfixtures` for unused pytest fixtures. These checks run without starting Toolshop.

The `Prepare dependency image` job publishes the Dockerfile's `dependencies` stage to GitHub Container Registry (GHCR) using `GITHUB_TOKEN`. Its image tag is derived from the contents of `Dockerfile`, `.dockerignore`, `pyproject.toml` and `poetry.lock`. An existing tag is reused, and a missing tag triggers a build and publication. Each quality job pulls the selected image and uses `PREBUILT_IMAGE` to run its Make target against a read-only mount of the current checkout. The three required checks keep their existing names and fail if image preparation fails.

The publishing job requires `packages: write`, and the quality jobs require `packages: read`. If access to an existing GHCR package is restricted, grant this repository access in the package's **Manage Actions access** settings. The first successful publication creates the package. Local Make commands build the complete test image by default. The dependency image can also be used locally by setting `PREBUILT_IMAGE` to an available image reference when running a quality target.

The publishing job uses Buildx to push a single-platform dependency image directly to GHCR with provenance attestations disabled. This avoids the additional attestation manifest produced by the default BuildKit configuration.
