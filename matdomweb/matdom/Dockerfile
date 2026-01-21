# Use the official slim Python image
FROM python:3.11.5-slim

# Prevent Python from writing .pyc files and buffer issues
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install system packages needed for psycopg2, pillow, etc.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    curl \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy only requirements first (leverages Docker layer caching)
COPY requirements.txt .

# Install Python dependencies and verify django-recaptcha installed
RUN pip install --upgrade pip \
 && pip install --no-cache-dir --force-reinstall -r requirements.txt \
 && pip show django-recaptcha

# Copy application code
COPY . .

# Copy and make entrypoint executable
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# Use the entrypoint to run migrations, collectstatic, then start Gunicorn
ENTRYPOINT ["/app/entrypoint.sh"]

# Expose the port your app runs on
EXPOSE 8000

# Start Gunicorn (invoked by entrypoint.sh)
CMD ["gunicorn", "--workers", "3", "--bind", "0.0.0.0:8000", "matdom.wsgi:application"]

# Healthcheck to monitor the container status
HEALTHCHECK --interval=30s --timeout=30s --start-period=10s --retries=3 \
  CMD curl --fail http://localhost:8000 || exit 1





