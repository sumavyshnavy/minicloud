from __future__ import annotations

import json
import os
import platform
import socket
import subprocess
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psutil
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
VM_FILE = DATA_DIR / "vms.json"
AGENT_FILE = DATA_DIR / "agents.json"
AGENT_TOKEN = os.getenv("MINICLOUD_AGENT_TOKEN", "minicloud-dev-token-change-me")

app = FastAPI(title="MiniCloud Infrastructure Lab", version="1.0.0", description="A local infrastructure dashboard for learning Linux, networking and cloud operations.")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "app" / "static")), name="static")


def read_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


class VMCreate(BaseModel):
    name: str = Field(min_length=2, max_length=40)
    ip_address: str = Field(min_length=3, max_length=64)
    os: str = Field(default="Ubuntu Server", max_length=60)
    purpose: str = Field(default="Lab workload", max_length=120)
    status: str = Field(default="planned", pattern="^(planned|running|stopped)$")


class AgentReport(BaseModel):
    hostname: str
    platform: str = "Linux"
    ip_address: str = "unknown"
    cpu_percent: float = 0
    memory_percent: float = 0
    disk_percent: float = 0
    uptime_seconds: float = 0
    timestamp: str | None = None


@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE_DIR / "app" / "static" / "index.html").read_text(encoding="utf-8")


def local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("1.1.1.1", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


def get_metrics() -> dict[str, Any]:
    boot = psutil.boot_time()
    vm = psutil.virtual_memory()
    disk = psutil.disk_usage(str(Path.home().anchor or "/"))
    net = psutil.net_io_counters()
    return {
        "hostname": socket.gethostname(),
        "platform": f"{platform.system()} {platform.release()}",
        "ip_address": local_ip(),
        "cpu_percent": psutil.cpu_percent(interval=0.25),
        "memory_percent": vm.percent,
        "memory_used_gb": round((vm.total - vm.available) / (1024 ** 3), 2),
        "memory_total_gb": round(vm.total / (1024 ** 3), 2),
        "disk_percent": disk.percent,
        "disk_used_gb": round(disk.used / (1024 ** 3), 2),
        "disk_total_gb": round(disk.total / (1024 ** 3), 2),
        "network_sent_mb": round(net.bytes_sent / (1024 ** 2), 2),
        "network_recv_mb": round(net.bytes_recv / (1024 ** 2), 2),
        "uptime_seconds": int(time.time() - boot),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "MiniCloud", "version": app.version}


@app.get("/api/metrics")
def metrics():
    return get_metrics()


@app.get("/api/vms")
def list_vms():
    return read_json(VM_FILE, [])


@app.post("/api/vms", status_code=201)
def create_vm(vm: VMCreate):
    items = read_json(VM_FILE, [])
    record = {"id": str(uuid.uuid4())[:8], **vm.model_dump(), "created_at": datetime.now(timezone.utc).isoformat()}
    items.append(record)
    write_json(VM_FILE, items)
    return record


@app.patch("/api/vms/{vm_id}")
def update_vm(vm_id: str, status: str):
    if status not in {"planned", "running", "stopped"}:
        raise HTTPException(400, "Status must be planned, running or stopped")
    items = read_json(VM_FILE, [])
    for item in items:
        if item["id"] == vm_id:
            item["status"] = status
            write_json(VM_FILE, items)
            return item
    raise HTTPException(404, "VM record not found")


@app.delete("/api/vms/{vm_id}")
def delete_vm(vm_id: str):
    items = read_json(VM_FILE, [])
    updated = [item for item in items if item["id"] != vm_id]
    if len(updated) == len(items):
        raise HTTPException(404, "VM record not found")
    write_json(VM_FILE, updated)
    return {"deleted": vm_id}


@app.get("/api/agents")
def list_agents():
    return read_json(AGENT_FILE, [])


@app.post("/api/agents/report")
def agent_report(report: AgentReport, x_agent_token: str | None = Header(default=None)):
    if x_agent_token != AGENT_TOKEN:
        raise HTTPException(401, "Invalid agent token")
    agents = read_json(AGENT_FILE, [])
    entry = report.model_dump()
    entry["last_seen"] = datetime.now(timezone.utc).isoformat()
    existing = next((i for i, a in enumerate(agents) if a.get("hostname") == report.hostname), None)
    if existing is None:
        agents.append(entry)
    else:
        agents[existing] = entry
    write_json(AGENT_FILE, agents)
    return {"accepted": True, "hostname": report.hostname}


@app.get("/api/network-check")
def network_check(host: str = "1.1.1.1", port: int = 53):
    if not host or len(host) > 253 or port < 1 or port > 65535:
        raise HTTPException(400, "Provide a valid host and port (1-65535)")
    started = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=3):
            elapsed = round((time.perf_counter() - started) * 1000, 2)
            return {"reachable": True, "host": host, "port": port, "latency_ms": elapsed, "message": "TCP connection successful"}
    except OSError as exc:
        return {"reachable": False, "host": host, "port": port, "latency_ms": None, "message": str(exc)}


@app.get("/api/processes")
def top_processes():
    rows = []
    for proc in psutil.process_iter(["pid", "name", "memory_percent"]):
        try:
            info = proc.info
            rows.append({"pid": info.get("pid"), "name": info.get("name") or "unknown", "memory_percent": round(info.get("memory_percent") or 0, 2)})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return sorted(rows, key=lambda x: x["memory_percent"], reverse=True)[:8]
