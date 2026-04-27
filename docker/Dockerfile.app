FROM python:3.12-slim

WORKDIR /repo

COPY pyproject.toml README.md ./
COPY app ./app
COPY tests ./tests

RUN pip install --no-cache-dir -e '.[dev]'

ENV DATABASE_PATH=/data/demo.db

EXPOSE 8000

CMD ["sh", "-c", "python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
