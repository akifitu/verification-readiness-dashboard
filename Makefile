PYTHON ?= python3
TODAY ?= 2026-04-07

.PHONY: test build-dashboard

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

build-dashboard:
	PYTHONPATH=src $(PYTHON) -m verification_dashboard.cli dashboard --data-dir data --export-dir reports --today $(TODAY)

