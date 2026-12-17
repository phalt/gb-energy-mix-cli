help:
	@echo Developer commands for gb-energy-mix
	@echo
	@grep -E '^[ .a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo

install:  ## Install requirements ready for development
	uv sync

format: ## Format the code correctly
	uv run ruff format .
	uv run ruff check --fix .

lint: ## Run the linter
	uv run ruff check .
	uv run ruff format --check .

test:  ## Run tests
	uv run pytest

clean:  ## Clear any cache files and build outputs
	rm -rf .pytest_cache
	rm -rf .ruff_cache
	rm -rf dist/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +

release: lint test  ## Build and publish to PyPI. See RELEASING.md
	@test -z "$$(git status --porcelain)" || (echo "Working tree is not clean." && exit 1)
	@test "$$(git branch --show-current)" = main || (echo "Release from main only." && exit 1)
	git pull --ff-only
	uv build
	uv publish dist/gbeng-$$(uv version --short)*
