.PHONY: setup dev backend frontend test

setup:
	./scripts/setup.sh

dev:
	./scripts/dev.sh

backend:
	cd backend && ./.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

frontend:
	cd frontend && npm run dev -- --host 127.0.0.1 --port 5173

test:
	cd backend && ./.venv/bin/pytest -q
	cd frontend && npm test
