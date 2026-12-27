#!/usr/bin/env python3
"""Optional Linux telemetry agent for MiniCloud. Run on your Ubuntu VM."""
import os, platform, socket, time
from datetime import datetime, timezone
from pathlib import Path
import psutil, requests

CONTROLLER_URL = os.getenv('MINICLOUD_CONTROLLER_URL', 'http://127.0.0.1:8000').rstrip('/')
TOKEN = os.getenv('MINICLOUD_AGENT_TOKEN', 'minicloud-dev-token-change-me')
INTERVAL = int(os.getenv('MINICLOUD_AGENT_INTERVAL', '15'))

def primary_ip():
    try:
        s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.connect(('1.1.1.1',80)); ip=s.getsockname()[0]; s.close(); return ip
    except OSError: return 'unknown'

def report():
    disk=psutil.disk_usage('/')
    payload={
      'hostname':socket.gethostname(), 'platform':f"{platform.system()} {platform.release()}",
      'ip_address':primary_ip(), 'cpu_percent':psutil.cpu_percent(interval=1),
      'memory_percent':psutil.virtual_memory().percent, 'disk_percent':disk.percent,
      'uptime_seconds':int(time.time()-psutil.boot_time()), 'timestamp':datetime.now(timezone.utc).isoformat()
    }
    r=requests.post(f'{CONTROLLER_URL}/api/agents/report',json=payload,headers={'X-Agent-Token':TOKEN},timeout=8)
    r.raise_for_status(); print(f"[{datetime.now().isoformat(timespec='seconds')}] reported {payload['hostname']} — CPU {payload['cpu_percent']}% RAM {payload['memory_percent']}%")

if __name__=='__main__':
    print(f'MiniCloud agent reporting to {CONTROLLER_URL} every {INTERVAL}s. Ctrl+C to stop.')
    while True:
        try: report()
        except Exception as exc: print(f'Report failed: {exc}')
        time.sleep(INTERVAL)
