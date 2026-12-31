# MCP-Gateway-Hub

## Work in Progress

A local MCP gateway hub in Python that groups MCP servers into categories, with per-tool permissions, on/off switches, live health status and audit logging via a web dashboard. For more information, see [MCP-Gateway-Hub concept](docs/concept.md).

## Running the checks

Run the same checks locally that run in continuous integration. You need uv. For more information, see [uv](https://docs.astral.sh/uv/) in the Astral documentation.

1. Enable the commit message hook once for each clone.

   ```shell
   git config core.hooksPath .githooks
   ```

1. Install the dependencies.

   ```shell
   uv sync
   ```

1. Run the formatter check, linter, type checker, and tests. The project has no tests yet, so `pytest` exits with code 5.

   ```shell
   uv run ruff format --check .
   uv run ruff check .
   uv run pyright
   uv run pytest
   ```
