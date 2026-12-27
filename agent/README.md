# Optional Linux telemetry agent

Run this on the Ubuntu VM to send CPU, RAM, disk and uptime data to the MiniCloud controller.

On Ubuntu:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
mkdir -p ~/minicloud-agent && cd ~/minicloud-agent
python3 -m venv .venv
. .venv/bin/activate
pip install psutil requests
```

Copy `linux_agent.py` into this directory, then set the controller's LAN IP and the same token used by the dashboard:

```bash
export MINICLOUD_CONTROLLER_URL="http://192.168.1.20:8000"
export MINICLOUD_AGENT_TOKEN="minicloud-dev-token-change-me"
python linux_agent.py
```

Replace `192.168.1.20` with the Windows host's LAN IP. Ensure the Windows firewall permits inbound TCP 8000 on your private network. Do not expose this learning dashboard to the public internet. For a real deployment, use HTTPS, a unique secret, authentication and network restrictions.
