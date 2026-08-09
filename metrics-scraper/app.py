"""
Metrics Scraper Service (Container 2)
=====================================
Scrapes OS-level telemetry (CPU, Memory, Disk, Network) and exposes
metrics via HTTP. Accessible directly or through Container 1's reverse proxy.

Endpoints:
  GET /metrics        - All OS metrics JSON payload
  GET /metrics/cpu    - CPU usage, per-core breakdown & load averages
  GET /metrics/memory - Virtual memory and swap space utilization
  GET /metrics/disk   - Disk space capacity and block I/O counters
  GET /metrics/network- Network byte transfer, packet counts, errors
  GET /health         - Service health check & uptime
"""

import time
import psutil
from flask import Flask, jsonify

app = Flask(__name__)
app.json.sort_keys = False
START_TIME = time.time()


# ── OS Metrics Collectors ─────────────────────────────────────────────────────

def get_cpu_metrics():
    """Collects CPU usage percent, core counts, and system load averages."""
    load_avg = psutil.getloadavg() if hasattr(psutil, "getloadavg") else (None, None, None)
    return {
        "usage_percent": psutil.cpu_percent(interval=0.1),
        "count_logical": psutil.cpu_count(logical=True),
        "count_physical": psutil.cpu_count(logical=False),
        "per_core_percent": psutil.cpu_percent(interval=0.1, percpu=True),
        "load_avg_1m": load_avg[0],
        "load_avg_5m": load_avg[1],
        "load_avg_15m": load_avg[2],
    }


def get_memory_metrics():
    """Collects RAM and swap space metrics."""
    vm = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "virtual": {
            "total_bytes": vm.total,
            "available_bytes": vm.available,
            "used_bytes": vm.used,
            "free_bytes": vm.free,
            "usage_percent": vm.percent,
        },
        "swap": {
            "total_bytes": swap.total,
            "used_bytes": swap.used,
            "free_bytes": swap.free,
            "usage_percent": swap.percent,
        },
    }


def get_disk_metrics():
    """Collects disk usage and I/O counters."""
    disk = psutil.disk_usage("/")
    io = psutil.disk_io_counters()
    return {
        "usage": {
            "total_bytes": disk.total,
            "used_bytes": disk.used,
            "free_bytes": disk.free,
            "usage_percent": disk.percent,
        },
        "io": {
            "read_bytes": io.read_bytes if io else None,
            "write_bytes": io.write_bytes if io else None,
            "read_count": io.read_count if io else None,
            "write_count": io.write_count if io else None,
        } if io else {},
    }


def get_network_metrics():
    """Collects network throughput, packets, and error counters."""
    net = psutil.net_io_counters()
    return {
        "bytes_sent": net.bytes_sent,
        "bytes_recv": net.bytes_recv,
        "packets_sent": net.packets_sent,
        "packets_recv": net.packets_recv,
        "errin": net.errin,
        "errout": net.errout,
        "dropin": net.dropin,
        "dropout": net.dropout,
    }


# ── HTTP API Endpoints ────────────────────────────────────────────────────────

@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    return response


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "service": "metrics-scraper",
        "uptime_seconds": round(time.time() - START_TIME, 2),
    })


@app.route("/metrics", methods=["GET"])
def all_metrics():
    """Returns complete aggregated OS telemetry."""
    return jsonify({
        "timestamp": time.time(),
        "uptime_seconds": round(time.time() - START_TIME, 2),
        "cpu": get_cpu_metrics(),
        "memory": get_memory_metrics(),
        "disk": get_disk_metrics(),
        "network": get_network_metrics(),
    })


@app.route("/metrics/cpu", methods=["GET"])
def cpu_metrics():
    return jsonify({"timestamp": time.time(), "cpu": get_cpu_metrics()})


@app.route("/metrics/memory", methods=["GET"])
def memory_metrics():
    return jsonify({"timestamp": time.time(), "memory": get_memory_metrics()})


@app.route("/metrics/disk", methods=["GET"])
def disk_metrics():
    return jsonify({"timestamp": time.time(), "disk": get_disk_metrics()})


@app.route("/metrics/network", methods=["GET"])
def network_metrics():
    return jsonify({"timestamp": time.time(), "network": get_network_metrics()})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
