# ============================================================
# Metrics Scraper Container
# Lightweight Python Flask app that exposes OS metrics via HTTP
#
# Endpoints:
#   GET /metrics        - All OS metrics (CPU, Memory, Disk, Network)
#   GET /metrics/cpu    - CPU metrics only
#   GET /metrics/memory - Memory metrics only
#   GET /metrics/disk   - Disk metrics only
#   GET /health         - Health check
# ============================================================
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY app.py .

# Expose metrics port
EXPOSE 5000

# Run the metrics server
CMD ["python", "app.py"]
