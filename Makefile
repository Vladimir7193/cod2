.PHONY: install test lint format clean up down logs backtest paper docker-build health

install:
    pip install -e .[dev]

test:
    pytest tests -v --cov=scanner --cov-report=html

lint:
    ruff check scanner
    mypy scanner

format:
    black scanner tests
    ruff check --fix scanner

clean:
    find . -type d -name "__pycache__" -exec rm -rf {} + || true
    rm -rf .pytest_cache .coverage htmlcov || true

backtest:
    python scripts/runbacktest.py --config configs/app.yaml

paper:
    python scripts/run_paper_scanner.py --symbol BTCUSDT --testnet

docker-build:
    docker build -t crypto-scanner:latest .

up:
    docker-compose up -d

down:
    docker-compose down

logs:
    docker-compose logs -f

health:
    curl http://localhost:8080/health || true
