POETRY ?= poetry
PYTHON ?= $(POETRY) run python

.PHONY: all build lint test clean

all: build

build:
	$(POETRY) build

lint:
	$(PYTHON) -m flake8 src tests

test:
	$(PYTHON) -m pytest

clean:
	rm -f dist/ergen-*.whl dist/ergen-*.tar.gz
