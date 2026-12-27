# MiniCloud architecture

```text
                         Browser
                            |
                            | HTTP :8000
                            v
                 +-----------------------+
                 | FastAPI control plane |
                 | - REST API            |
                 | - Dashboard assets    |
                 | - Agent token check   |
                 +-----------+-----------+
                             |
                +------------+-------------+
                |                          |
                v                          v
        +---------------+          +------------------+
        | Host telemetry|          | JSON data store  |
        | psutil        |          | vms.json         |
        | CPU/RAM/Disk  |          | agents.json      |
        +---------------+          +------------------+
                             ^
                             | POST /api/agents/report
                             | X-Agent-Token
                    +--------+--------+
                    | Ubuntu VM agent |
                    | psutil + requests|
                    +-----------------+
                             |
                    VirtualBox VM
                    Ubuntu Server / Nginx / SSH
```

The VM inventory is intentionally metadata-only. Actual VM lifecycle operations remain in VirtualBox. The optional agent sends metrics from the guest OS to the controller.
