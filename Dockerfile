
FROM python:3.11-slim

# Python environment configuration
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/srv/cache/huggingface

WORKDIR /srv

# Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Create a non-root application user
RUN useradd --create-home --uid 10001 atlas

# Create writable storage and cache directories
RUN mkdir -p /srv/data/uploads \
    /srv/data/chroma \
    /srv/cache/huggingface \
    && chown -R atlas:atlas /srv/data /srv/cache

# Copy application files
COPY app ./app
COPY worker ./worker
COPY infra ./infra
COPY scripts ./scripts

# Run as non-root user
USER atlas

# Application port
EXPOSE 8000

# Start FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
