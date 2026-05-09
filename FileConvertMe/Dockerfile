FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copy application files
COPY convertsafe_production.py .
COPY convertsafe.html ./templates/
COPY convertsafe.py .

# Create necessary directories
RUN mkdir -p uploads logs

# Expose port (Cloud Run uses PORT environment variable)
EXPOSE 8080

# Set environment variables
ENV FLASK_ENV=production
ENV PORT=8080

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${PORT}/api/health').read()" || exit 1

# Run with gunicorn on port from PORT env var (default 8080)
CMD exec gunicorn --bind :${PORT:-8080} --workers 2 --threads 4 --timeout 120 --access-logfile - --error-logfile - app:app
