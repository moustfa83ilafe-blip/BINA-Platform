FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && addgroup --system --gid 10001 bina \
    && adduser --system --uid 10001 --ingroup bina --home /app bina \
    && mkdir -p /app/private_uploads \
    && chown -R bina:bina /app

COPY --chown=bina:bina app ./app
COPY --chown=bina:bina migrations ./migrations
COPY --chown=bina:bina scripts ./scripts
COPY --chown=bina:bina alembic.ini .

USER 10001:10001
EXPOSE 10000
CMD ["sh", "-c", "alembic upgrade head && python scripts/seed_demo.py && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
