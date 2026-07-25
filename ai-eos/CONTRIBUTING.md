# Contributing to AI-EOS

Thank you for contributing to the AI-EOS platform.

## Development Setup

1. Clone the repository and enter the project directory.
2. Run `make setup` to install Python and Node.js dependencies.
3. Use `make run` to start local services via Docker Compose.

## Code Standards

- Follow **DDD + Clean Architecture** layering in all services.
- Python code must pass `ruff` and `mypy` checks.
- Frontend code must pass ESLint and Prettier checks.
- Write tests for new API endpoints and domain logic.

## Pull Request Process

1. Create a feature branch from `main`.
2. Ensure `make lint` and `make test` pass locally.
3. Submit a pull request with a clear description of changes.

## Architecture Principles

- **Factory Isolation:** Never mix data or logic across factories.
- **Human-in-the-Loop:** AI recommends; humans decide.
- **Knowledge before AI:** Operational model is the source of truth.
