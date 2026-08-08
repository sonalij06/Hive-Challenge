"""
Metrics Scraper Service
=======================
Exposes OS-level metrics (CPU, Memory, Disk, Network, Load) via HTTP.
Accessible from the challenge container via Docker network.

Endpoints:
  GET /metrics        - JSON with all OS metrics
  GET /metrics/cpu    - CPU usage only
  GET /metrics/memory - Memory usage only
  GET /metrics/disk   - Disk usage only
  GET /health         - Health check
"""

import psutil
import time
from flask import Flask, jsonify

app = Flask(__name__)
START_TIME = time.time()


def get_cpu_metrics():
    return {
        "usage_percent": psutil.cpu_percent(interval=0.5),
        "count_logical": psutil.cpu_count(logical=True),
        "count_physical": psutil.cpu_count(logical=False),
        "per_core_percent": psutil.cpu_percent(interval=0.5, percpu=True),
        "load_avg_1m": psutil.getloadavg()[0] if hasattr(psutil, "getloadavg") else None,
        "load_avg_5m": psutil.getloadavg()[1] if hasattr(psutil, "getloadavg") else None,
        "load_avg_15m": psutil.getloadavg()[2] if hasattr(psutil, "getloadavg") else None,
    }


def get_memory_metrics():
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


@app.route("/metrics", methods=["GET"])
def all_metrics():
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


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "uptime_seconds": round(time.time() - START_TIME, 2)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
