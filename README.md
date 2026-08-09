# Docker Challenge — Complete Guide

## Project Structure

```
docker-challenge/
├── metrics-scraper/              ← Python Flask OS metrics API service
│   ├── Dockerfile
│   ├── app.py
│   ├── requirements.txt
│   └── README.md
├── chef-cookbook/                ← Chef Infra automation cookbook
│   ├── Berksfile
│   ├── client.rb
│   ├── node.json
│   ├── cookbooks/
│   │   ├── docker-challenge/
│   │   └── docker/
│   └── README.md
├── .gitignore
└── README.md                     ← Main documentation
```

---

## Containers Overview

1. **Challenge Container** (`docker-challenge-fixed`)
   - Image: `sonalijain0605/docker-challenge-solved-sonali:latest`
   - Port: `80`
   - Output: `"it works! Solved by Sonali !!"`

2. **Metrics Scraper Container** (`metrics-scraper`)
   - Image: `metrics-scraper:latest`
   - Port: `5000`
   - Endpoints: OS-level CPU, Memory, Disk, and Network telemetry

---

## Step-by-Step Instructions

### Prerequisites

- Docker Desktop installed and running
- Terminal / PowerShell open in this directory

```powershell
cd C:\Users\sidha\OneDrive\Documents\gemini\docker-challenge
```

---

### Option A — Run via Chef Client (Automated)

Navigate to the `chef-cookbook` directory and execute:

```powershell
cd chef-cookbook
chef-client -z -j node.json -c client.rb
```

*(On Linux / WSL)*:
```bash
sudo chef-client -z -j node.json -c client.rb
```

---

### Option B — Run via Docker CLI

**Step 1: Create shared network**
```bash
docker network create challenge-net
```

**Step 2: Run Metrics Scraper Container**
```bash
cd metrics-scraper
docker build -t metrics-scraper:latest .
docker run -d --name metrics-scraper --network challenge-net -p 5000:5000 --restart unless-stopped metrics-scraper:latest
cd ..
```

**Step 3: Run Challenge Container**
```bash
docker run -d --name docker-challenge-fixed --network challenge-net -p 80:80 --restart unless-stopped sonalijain0605/docker-challenge-solved-sonali:latest
```

---

### Option C — Run via Docker Compose

• **Alternative Option**: If you prefer, you can use Docker Compose to achieve the same functionality as described above.

From the repository root, start both containers:
```bash
docker compose up -d --build
```

To stop the services:
```bash
docker compose down
```

---

## Verification & Testing

### 1. Test Challenge Service (Port 80)
```bash
curl http://localhost
curl http://localhost
curl http://localhost
```
Expected output every time:
```text
it works! Solved by Sonali !!
```

### 2. Access Metrics through First Container Endpoint (Port 80)
The metrics scraped by Container 2 are accessible through the first container's `/metrics` endpoint:
```bash
# All OS metrics via Container 1 (Port 80)
curl http://localhost:80/metrics

# Specific OS metric endpoints via Container 1
curl http://localhost:80/metrics/cpu
curl http://localhost:80/metrics/memory
curl http://localhost:80/metrics/disk
curl http://localhost:80/metrics/network

# Health check via Container 1
curl http://localhost:80/health
```

### 3. Check Metrics Scraper Directly (Port 5000)
```bash
curl http://localhost:5000/metrics
curl http://localhost:5000/health
```

### 4. Verify Inter-Container Networking
```bash
docker exec docker-challenge-fixed curl -s http://metrics-scraper:5000/metrics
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
     ├── :80  ──────► Challenge Service (docker-challenge-fixed)
     │                     │
     │               HAProxy Load Balancer
     │               Returns "it works! Solved by Sonali !!"
     │
     └── :5000 ──────► Metrics Scraper (Python Flask)
                            │
                      /metrics, /health
                      (also reachable from challenge
                       container via Docker network)
```

---

## Teardown & Cleanup

Using Chef cleanup recipe:
```powershell
cd chef-cookbook
chef-client -z -o "recipe[docker-challenge::cleanup]" -c client.rb
```

Or via Docker CLI:
```powershell
docker rm -f docker-challenge-fixed metrics-scraper
docker network rm challenge-net
```
