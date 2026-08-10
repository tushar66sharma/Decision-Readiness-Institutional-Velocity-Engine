# Think9 Brain API — production-ready container
# Python 3.12 slim for smaller image, binary wheels for psycopg on Windows/Linux

FROM python:3.12-slim

# System deps for psycopg (postgres driver) and pgvector
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (better layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir psycopg[binary,pool] pgvector

# Copy application code
COPY backend/ ./backend/
COPY frontend/static/ ./frontend/static/
COPY data/ ./data/

# Non-root user for security
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

EXPOSE 8000

# Run with uvicorn; STORE_BACKEND and other config come from docker-compose .env
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]