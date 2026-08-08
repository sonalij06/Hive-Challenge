# Docker Challenge — Complete Guide

## Project Structure

```
docker-challenge/
├── Dockerfile                    ← Fixed challenge image
├── docker-compose.yml            ← Runs both containers together
├── entrypoint.sh                 ← Fixed: nginxo2 → nginx02
├── haproxy.cfg                   ← HAProxy config (reference)
├── nginx01.conf                  ← Fixed: listen 8001 → 8000
├── nginx02.conf                  ← nginx02 config (port 8001)
├── nginx03.conf                  ← nginx03 config (port 8002)
├── index.html                    ← "it works! solved by Sonali"
├── solution.txt                  ← Bug fix summary (goes into /solution.txt)
├── metrics-scraper/
│   ├── Dockerfile
│   ├── app.py                    ← Flask OS metrics server
│   └── requirements.txt
└── README.md
```

---

## Bugs Found & Fixed

| # | File | Bug | Fix |
|---|------|-----|-----|
| 1 | `entrypoint.sh` | `nginxo2.conf` (typo: 'o' not '0') | Changed to `nginx02.conf` |
| 2 | `nginx01.conf` | `listen 8001` but HAProxy expects port `8000` | Changed to `listen 8000` |
| 3 | Image | No `EXPOSE 80`, HAProxy unreachable from host | Added `EXPOSE 80` |
| 4 | All nginx configs | All share `/run/nginx.pid` — later instances overwrite PID | Unique PIDs per instance |

---

## Step-by-Step Instructions

### Prerequisites

- Docker Desktop installed and running
- Terminal / PowerShell open in this directory

```powershell
cd C:\Users\sidha\OneDrive\Documents\gemini\docker-challenge
```

---

### Option A — Run with Docker Compose (Recommended)

**Step 1: Build and start both containers**
```bash
docker compose up --build
```

**Step 2: Test HAProxy (run 3 times — all must succeed)**
```bash
curl http://localhost
curl http://localhost
curl http://localhost
```
Expected output every time:
```
it works! Solved by Sonali !!
```

**Step 3: Check OS metrics from the scraper**
```bash
# All metrics (CPU, Memory, Disk, Network)
curl http://localhost:5000/metrics

# Individual endpoints
curl http://localhost:5000/metrics/cpu
curl http://localhost:5000/metrics/memory
curl http://localhost:5000/metrics/disk

# Health check
curl http://localhost:5000/health
```

**Step 4: Verify metrics are reachable FROM the challenge container**
```bash
docker exec docker-challenge-fixed curl http://metrics-scraper:5000/metrics
```

**Step 5: Stop everything**
```bash
docker compose down
```

---

### Option B — Run Fixed Challenge Container Alone

**Step 1: Build the fixed image**
```bash
docker build -t sonalijain0605/docker-challenge-solved-sonali:latest .
```

**Step 2: Run the fixed container**
```bash
docker run -d -p 80:80 --name docker-challenge-fixed sonalijain0605/docker-challenge-solved-sonali:latest
```

**Step 3: Test 3/3 times**
```bash
curl http://localhost
curl http://localhost
curl http://localhost
```

**Step 4: Verify all 3 nginx backends are up**
```bash
curl http://localhost:8000   # nginx01
curl http://localhost:8001   # nginx02
curl http://localhost:8002   # nginx03
```
> Note: Expose ports 8000-8002 only if you run with `-p 8000:8000 -p 8001:8001 -p 8002:8002`

**Step 5: Check /solution.txt is in the image**
```bash
docker exec docker-challenge-fixed cat /solution.txt
```

**Step 6: Stop**
```bash
docker stop docker-challenge-fixed && docker rm docker-challenge-fixed
```

---

### Push Fixed Image to Docker Hub

```bash
# Login to Docker Hub
docker login

# Tag and push your fixed image
docker tag sonalijain0605/docker-challenge-solved-sonali:latest sonalijain0605/docker-challenge-solved-sonali:latest
docker push sonalijain0605/docker-challenge-solved-sonali:latest
```

---

## Metrics Scraper Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /metrics` | All OS metrics (CPU, Memory, Disk, Network, Uptime) |
| `GET /metrics/cpu` | CPU usage %, core count, load averages |
| `GET /metrics/memory` | Virtual memory + swap usage |
| `GET /metrics/disk` | Disk usage + I/O counters |
| `GET /health` | Health check + uptime |

### Sample Response — `/metrics`

```json
{
  "timestamp": 1723019557.123,
  "uptime_seconds": 42.5,
  "cpu": {
    "usage_percent": 12.3,
    "count_logical": 4,
    "load_avg_1m": 0.45
  },
  "memory": {
    "virtual": {
      "total_bytes": 8589934592,
      "usage_percent": 67.2
    }
  },
  "disk": {
    "usage": {
      "total_bytes": 107374182400,
      "usage_percent": 54.1
    }
  }
}
```

---

## Architecture

```
Host (localhost)
     │
     ├── :80  ──────► HAProxy (challenge container)
     │                     │
     │               round-robin load balance
     │                     │
     │              ┌──────┼──────┐
     │           :8000   :8001  :8002
     │           nginx01 nginx02 nginx03
     │           (all serve index.html)
     │
     └── :5000 ──────► Metrics Scraper (Python Flask)
                            │
                      /metrics, /health
                      (also reachable from challenge
                       container via Docker network)
```

---

## GitHub Repository

Commit these files to your GitHub repo:
```bash
git init
git add .
git commit -m "Docker challenge fix: haproxy + nginx + metrics scraper"
git remote add origin https://github.com/YOUR_USERNAME/docker-challenge
git push -u origin main
```
