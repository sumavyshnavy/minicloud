# MiniCloud — Virtualized Infrastructure Management Lab

A local, portfolio-ready infrastructure learning project. It combines a FastAPI control-plane dashboard, host telemetry, a virtual-machine inventory, TCP connectivity checks, process diagnostics and an optional Linux telemetry agent.

> **Important:** The VM inventory is an inventory tracker; it does not create, start, stop or delete hypervisor VMs. Create/manage actual VMs in VirtualBox (or another hypervisor) and record them in MiniCloud. This keeps the lab safe and hypervisor-independent.

## Features

- Live host CPU, RAM, disk, IP, platform and uptime metrics.
- Add, list, update status and delete VM inventory records.
- TCP reachability checks for a host and port.
- Top processes by memory usage.
- Optional Linux agent that reports Ubuntu VM telemetry to the dashboard using a shared token.
- JSON persistence in `data/`.
- Responsive dark dashboard; no frontend build step required.

## Requirements

- Windows 10/11, macOS or Linux.
- Python 3.10 or newer.
- Internet connection for the initial Python package installation.
- Optional: VirtualBox and Ubuntu Server ISO for the hands-on VM portion.

## Run on Windows

1. Extract the ZIP to a folder such as `C:\Projects\minicloud`.
2. Install Python 3.10+ from https://www.python.org/downloads/ and enable **Add Python to PATH**.
3. Open PowerShell in the extracted `minicloud` folder.
4. Run:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:MINICLOUD_AGENT_TOKEN = "minicloud-dev-token-change-me"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

If PowerShell blocks activation, skip activation and run the venv interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

5. Open http://127.0.0.1:8000 in your browser. API documentation is at http://127.0.0.1:8000/docs.
6. Keep the terminal open while using the dashboard. Press `Ctrl+C` to stop it.

Alternatively, double-click `scripts/start_windows.bat` (it binds to all network interfaces for optional VM agent access; only use on a trusted private network).

## Run on Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export MINICLOUD_AGENT_TOKEN="minicloud-dev-token-change-me"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000.

## Create a real Ubuntu Server VM (optional but recommended)

1. Install VirtualBox from https://www.virtualbox.org/.
2. Download the Ubuntu Server LTS ISO from https://ubuntu.com/download/server.
3. Create a VM named `minicloud-ubuntu-01` with Linux / Ubuntu (64-bit), 2 CPU cores, 2–4 GB RAM and a 20–25 GB dynamically allocated disk. Use fewer resources if your laptop is constrained.
4. Attach the ISO and install Ubuntu Server. Create a normal user and enable OpenSSH Server during installation if prompted.
5. For a first run, use VirtualBox **NAT** networking. This is simplest and safer. To let the Windows host reach the VM's SSH service, configure a NAT port-forwarding rule: host port `2222` → guest port `22` (TCP).
6. From Windows PowerShell, test SSH with `ssh -p 2222 <ubuntu-user>@127.0.0.1`.
7. In the MiniCloud dashboard, click **Add workload** and record the VM's name, IP (the guest IP shown by `hostname -I`), OS and status. The inventory record does not control the actual VM.

For agent telemetry from the VM, the VM needs network reachability to the host. NAT alone may not provide host-to-guest-to-host access in the required direction. A **Host-only Adapter** is a convenient lab network: add a second adapter in VirtualBox as Host-only, then use the host-only IP addresses. Keep the controller bound to the host's private interface and permit TCP 8000 only on the private network. Do not port-forward this dashboard to the internet.

## Optional Linux agent setup

See [`agent/README.md`](agent/README.md). On the Ubuntu VM, install Python, `psutil` and `requests`, copy `agent/linux_agent.py`, then set:

```bash
export MINICLOUD_CONTROLLER_URL="http://<WINDOWS-HOST-ONLY-IP>:8000"
export MINICLOUD_AGENT_TOKEN="minicloud-dev-token-change-me"
python linux_agent.py
```

The token must match the controller's `MINICLOUD_AGENT_TOKEN`. For a personal lab, change the sample token to a unique random value in both environments. The default token is for local demonstration only.

## Useful Linux commands to practice

```bash
hostnamectl                 # host and OS information
hostname -I                 # IP addresses
ip addr                     # interfaces and addresses
ip route                    # routing table
ss -tulpn                   # listening sockets
systemctl status ssh        # SSH service status
sudo systemctl status nginx # Nginx service status
free -h                     # memory
 df -h                      # disk usage
ps aux --sort=-%mem | head  # processes by memory
sudo ufw status             # firewall status
```

Install and start Nginx on Ubuntu:

```bash
sudo apt update
sudo apt install -y nginx
sudo systemctl enable --now nginx
systemctl status nginx
```

## API quick reference

- `GET /api/health` — service health.
- `GET /api/metrics` — host metrics.
- `GET /api/vms` — inventory list.
- `POST /api/vms` — add inventory record.
- `PATCH /api/vms/{id}?status=running` — update inventory status (`planned`, `running`, `stopped`).
- `DELETE /api/vms/{id}` — delete inventory record only.
- `GET /api/network-check?host=1.1.1.1&port=53` — TCP connectivity test.
- `GET /api/processes` — top processes by memory.
- `GET /api/agents` — reporting Linux agents.
- `POST /api/agents/report` — agent endpoint (requires `X-Agent-Token`).

## Troubleshooting

- **`py` or `python` not found:** reinstall Python and enable PATH, then reopen PowerShell.
- **Port 8000 already in use:** run Uvicorn with `--port 8001` and open `http://127.0.0.1:8001`.
- **PowerShell activation error:** use the direct `.venv\\Scripts\\python.exe` commands above.
- **Agent says connection refused:** verify controller URL, host-only IP, firewall rule and that Uvicorn is running with `--host 0.0.0.0`.
- **Agent gets 401:** ensure the token matches exactly on both machines.
- **Network check fails:** some networks block outbound ports; try a host and port you are authorized to test, such as your own VM's SSH port.

## Portfolio / resume description

**MiniCloud — Virtualized Infrastructure Management Lab** | Python, FastAPI, Linux, VirtualBox, REST APIs, Networking

Built a cloud-infrastructure learning dashboard to monitor host CPU, memory and disk utilization, maintain a virtual-machine inventory, inspect running processes and test TCP connectivity. Developed an authenticated Linux telemetry agent to report Ubuntu VM metrics to a central FastAPI service, with JSON-backed inventory persistence and a responsive web interface.

## Suggested demonstration checklist

- [ ] Dashboard shows live host metrics.
- [ ] Add an Ubuntu VM inventory entry and update its status.
- [ ] Create an actual Ubuntu Server VM in VirtualBox.
- [ ] SSH into the VM and run the Linux diagnostic commands.
- [ ] Install and start Nginx.
- [ ] Run the optional agent and show the Linux node on the dashboard.
- [ ] Demonstrate one successful and one unsuccessful TCP reachability test.
- [ ] Add architecture diagram, screenshots and a short demo video to the GitHub repository.

## Scope and security notes

This is an educational lab, not a production cloud platform or a Nutanix product. It does not implement a hypervisor, provision VMs, orchestrate clusters or provide production-grade authentication. The dashboard is intended for localhost or a trusted isolated lab network only. Do not expose it publicly; add proper authentication, HTTPS, secret management, audit logging and hardened deployment before any real-world use.
