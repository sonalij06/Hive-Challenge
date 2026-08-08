# Metrics Scraper

A lightweight Python Flask app that exposes **OS-level metrics** (CPU, Memory, Disk, Network) as JSON over HTTP.

---

## 📁 Files

```
metrics-scraper/
├── Dockerfile          ← Container definition
├── app.py              ← Flask metrics server
├── requirements.txt    ← Python dependencies (flask, psutil)
└── README.md           ← This file
```

---

## 🚀 Quick Start

### Step 1 — Build the image
```bash
cd metrics-scraper
docker build -t metrics-scraper:latest .
```

### Step 2 — Run the container
```bash
docker run -d -p 5000:5000 --name metrics metrics-scraper:latest
```

### Step 3 — Test it
```bash
curl http://localhost:5000/health
curl http://localhost:5000/metrics
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check + uptime |
| GET | `/metrics` | All OS metrics |
| GET | `/metrics/cpu` | CPU usage % + load averages |
| GET | `/metrics/memory` | RAM + swap usage |
| GET | `/metrics/disk` | Disk usage + I/O counters |

---

## 📊 Sample Responses

### `GET /health`
```json
{
  "status": "ok",
  "uptime_seconds": 42.5
}
```

### `GET /metrics`
```json
{
  "timestamp": 1723019557.123,
  "uptime_seconds": 42.5,
  "cpu": {
    "usage_percent": 12.3,
    "count_logical": 4,
    "count_physical": 2,
    "load_avg_1m": 0.45,
    "load_avg_5m": 0.32,
    "load_avg_15m": 0.28
  },
  "memory": {
    "virtual": {
      "total_bytes": 8589934592,
      "used_bytes": 5771362304,
      "available_bytes": 2818572288,
      "usage_percent": 67.2
    },
    "swap": {
      "total_bytes": 2147483648,
      "used_bytes": 536870912,
      "usage_percent": 25.0
    }
  },
  "disk": {
    "usage": {
      "total_bytes": 107374182400,
      "used_bytes": 58132234240,
      "free_bytes": 49241948160,
      "usage_percent": 54.1
    },
    "io": {
      "read_bytes": 1234567890,
      "write_bytes": 987654321
    }
  },
  "network": {
    "bytes_sent": 12345678,
    "bytes_recv": 87654321,
    "packets_sent": 12345,
    "packets_recv": 54321
  }
}
```

### `GET /metrics/cpu`
```json
{
  "timestamp": 1723019557.123,
  "cpu": {
    "usage_percent": 12.3,
    "count_logical": 4,
    "load_avg_1m": 0.45
  }
}
```

---

## 🐳 Run with Docker Compose

The metrics scraper is part of the full Docker Compose stack.
From the project root:

```bash
cd ..
docker compose up --build
```

Both containers will start:
- `http://localhost`       → Fixed challenge (HAProxy Load Balancer)
- `http://localhost:5000`  → Metrics scraper

---

## 🔧 Useful Commands

```bash
# View logs
docker logs metrics

# Stop container
docker stop metrics

# Remove container
docker rm -f metrics

# Rebuild after changes
docker build -t metrics-scraper:latest .
docker rm -f metrics
docker run -d -p 5000:5000 --name metrics metrics-scraper:latest
```

---

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `flask` | 3.0.3 | HTTP web server |
| `psutil` | 6.0.0 | OS metrics collection |

---

## 🏗️ How It Works

```
Request → Flask (port 5000)
               │
               ▼
         psutil library
               │
    ┌──────────┼──────────┐
    ▼          ▼          ▼
  CPU %     Memory     Disk I/O
  Load avg  Swap       Network
               │
               ▼
         JSON Response
```
