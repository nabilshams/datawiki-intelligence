.PHONY: install format lint type test run build

install:
	python -m pip install -e ".[dev]"

format:
	python -m ruff format .

lint:
	python -m ruff check .

type:
	python -m mypy src

test:
	python -m pytest

run:
	python -m uvicorn datawiki_intelligence.main:app --reload

build:
	python -m build
