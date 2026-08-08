# Chef Cookbook — docker-challenge

Automates spinning up **two Docker containers** using Chef:
- **Container 1** → `docker-challenge-fixed` (HAProxy service returning `"it works! Solved by Sonali !!"`)
- **Container 2** → `metrics-scraper` (Python Flask REST API serving OS-level CPU, Memory, Disk, and Network metrics)

> • **Alternative Option**: If you prefer, you can use Docker Compose to achieve the same functionality as described above (`docker compose up -d` at project root).

---

## 📁 Cookbook Structure

```
chef-cookbook/
├── README.md                             ← This documentation file
├── Berksfile                             ← Dependencies manager (vendors docker-challenge & community docker cookbook)
├── node.json                             ← Valid JSON run list + attribute overrides for chef-client
└── docker-challenge/                     ← Chef Cookbook directory
    ├── Berksfile                         ← Local cookbook dependency specification
    ├── metadata.rb                       ← Cookbook metadata & community dependencies
    ├── attributes/
    │   └── default.rb                   ← Default image names, tags, host ports
    └── recipes/
        ├── default.rb                   ← Installs Docker, creates docker network, pulls and runs containers
        └── cleanup.rb                   ← Stops and removes containers and removes docker network
```

---

## ✅ Prerequisites

### 1. Docker installed on target machine

Ensure Docker Engine or Docker Desktop is installed and operational:
```powershell
docker --version
```

### 2. Chef Workstation installed

```powershell
winget install ChefSoftware.Workstation
```
> 💡 *Note: Restart PowerShell after installation to refresh environment variables.*

#### Verify installation:
```powershell
chef-client --version
berks --version
```

---

### 3. Images built and pushed to Docker Hub

> ⚠️ The cookbook **pulls images from Docker Hub** — build and push them before running the cookbook.

```powershell
# ── Push fixed challenge image ──────────────────────────────
cd /path/to/docker-challenge
docker build -t sonalijain0605/docker-challenge-solved-sonali:latest .
docker login
docker push sonalijain0605/docker-challenge-solved-sonali:latest

# ── Build metrics scraper ───────────────────────────────────
cd metrics-scraper
docker build -t metrics-scraper:latest .
cd ..
```

---

## 🚀 Step-by-Step Guide: Run the Cookbook

### Step 1 — Navigate to cookbook folder

```powershell
cd chef-cookbook
```

---

### Step 2 — Configure image names

1. Open `cookbooks/docker-challenge/attributes/default.rb`:
```ruby
default['docker_challenge']['challenge_image'] = 'sonalijain0605/docker-challenge-solved-sonali'
default['docker_challenge']['scraper_image']   = 'metrics-scraper'
```

2. Configured in `node.json`:
```json
{
  "run_list": [
    "recipe[docker-challenge::default]"
  ],
  "docker_challenge": {
    "challenge_image": "sonalijain0605/docker-challenge-solved-sonali",
    "challenge_tag": "latest",
    "challenge_host_port": "80",
    "scraper_image": "metrics-scraper",
    "scraper_tag": "latest",
    "scraper_host_port": "5000"
  }
}
```

---

### Step 3 — Install cookbook dependencies

From the `chef-cookbook` root folder, download and vendor all required cookbooks:

```powershell
berks install
berks vendor cookbooks
```

This populates `./cookbooks/` with `docker-challenge` and its dependent `docker` community cookbook.

---

### Step 4 — Execute the Chef client

Run `chef-client` in local mode (`-z`):

#### On Linux / WSL:
```bash
sudo chef-client -z -j node.json -c client.rb
```
*Or passing config option inline:*
```bash
sudo chef-client -z -j node.json --config-option cookbook_path=./cookbooks --chef-license accept-silent
```

#### On Windows (PowerShell):
```powershell
chef-client -z -j node.json -c client.rb
```

---

### Step 5 — Verify running containers

Check that both Docker containers are active:

```bash
docker ps
```

Expected output:
```
CONTAINER ID   IMAGE                                                PORTS                    NAMES
xxxxxxxxxxxx   sonalijain0605/docker-challenge-solved-sonali:latest 0.0.0.0:80->80/tcp       docker-challenge-fixed
xxxxxxxxxxxx   metrics-scraper:latest                               0.0.0.0:5000->5000/tcp   metrics-scraper
```

---

### Step 6 — Test container endpoints

```bash
# Test challenge container (run 3 times to verify HAProxy load balancing)
curl http://localhost
curl http://localhost
curl http://localhost
# Output: it works! Solved by Sonali !!

# Test metrics scraper API endpoints
curl http://localhost:5000/health
curl http://localhost:5000/metrics
curl http://localhost:5000/metrics/cpu
curl http://localhost:5000/metrics/memory
curl http://localhost:5000/metrics/disk
```

---

## 🧹 Cleanup — Stop and Remove Containers

### Option A — Using Chef cleanup recipe

#### On Linux / WSL:
```bash
sudo chef-client -z -o 'recipe[docker-challenge::cleanup]' -c client.rb
```

#### On Windows:
```powershell
chef-client -z -o 'recipe[docker-challenge::cleanup]' -c client.rb
```

### Option B — Manual teardown
```bash
docker stop docker-challenge-fixed metrics-scraper
docker rm -f docker-challenge-fixed metrics-scraper
docker network rm challenge-net
```

---

## ⚙️ Configuration Attributes

All attributes can be overridden in `node.json` or `cookbooks/docker-challenge/attributes/default.rb`:

| Attribute | Default Value | Description |
|-----------|---------------|-------------|
| `challenge_image` | `sonalijain0605/docker-challenge-solved-sonali` | Docker image repository for challenge |
| `challenge_tag` | `latest` | Tag for challenge container image |
| `challenge_host_port` | `80` | Host port exposed for HAProxy |
| `scraper_image` | `metrics-scraper` | Docker image repository for metrics scraper |
| `scraper_tag` | `latest` | Tag for metrics scraper container image |
| `scraper_host_port` | `5000` | Host port exposed for metrics REST API |

---

## 🍳 Recipes

| Recipe | Command | Purpose |
|--------|---------|---------|
| `default` | `recipe[docker-challenge::default]` | Configures `challenge-net` network, pulls & starts both containers |
| `cleanup` | `recipe[docker-challenge::cleanup]` | Stops and removes both containers and deletes `challenge-net` network |

---

## 🏗️ Architecture

```
Chef Client (Local Mode: chef-client -z)
      │
      ├── Ensures Docker Engine is running
      ├── Creates Docker bridge network: challenge-net
      │
      ├── Runs: metrics-scraper (Container 2)
      │       └── Host :5000 → Container :5000 (Flask OS Metrics API)
      │
      └── Runs: docker-challenge-fixed (Container 1)
              └── Host :80 → HAProxy Load Balancer
                           Response: "it works! Solved by Sonali !!"

Both containers interact via Docker network: challenge-net
```

---

## 📦 Dependencies

| Cookbook | Version Constraint | Source |
|----------|-------------------|--------|
| `docker` | `~> 11.0` | Chef Supermarket |

---

## 🛠️ Troubleshooting & Issues Fixed

| Issue | Root Cause | Resolution |
|-------|------------|------------|
| **`invalid option: --cookbook-path`** | `--cookbook-path` is a `chef-solo` CLI flag, not supported on `chef-client`. | Replaced with `-c client.rb` or `--config-option cookbook_path=./cookbooks`. |
| **Host Port 80 Conflict** | A local background service was occupying host port 80. | Stopped and disabled host port 80 background service. |
| **`docker-ce` Package Install Error** | `docker_installation_package` attempted to install `docker-ce` via dpkg when Docker was already present. | Added `not_if 'which docker'` and `not_if 'docker info'` guards. |
| **`MultiJson` / `Yajl::ParseError` in Chef** | Chef 18 embedded Ruby failed when loading `docker-api` via Yajl parser. | Initialized `MultiJson.use :json_gem` at cookbook runtime. |
| **`call_action` Method Argument Bug** | `_base.rb` had `new_resource.run_action` omitting the action argument. | Fixed to `new_resource.run_action(action)`. |
| **Scraper Image Pull Failure** | Scraper image was local and not in public registry; `action :pull` errored out. | Set `action :pull_if_missing` on `docker_image` resources. |
| **`attributes/default.rb` Tag Duplication** | `scraper_image` had `:latest` suffix, causing `image:tag:tag`. | Set `scraper_image` to `metrics-scraper` without `:latest`. |

---

## 🔗 Related Project Files

| File | Path |
|------|------|
| Dockerfile (fixed challenge) | `../Dockerfile` |
| Docker Compose | `../docker-compose.yml` |
| Metrics Scraper App | `../metrics-scraper/` |
| Project Root README | `../README.md` |
