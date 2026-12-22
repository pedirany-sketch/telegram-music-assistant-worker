.PHONY: test test-bot test-worker

test: test-bot test-worker

test-bot:
	cd bot && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m unittest discover -s tests -v

test-worker:
	cd worker && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m unittest discover -s tests -v
