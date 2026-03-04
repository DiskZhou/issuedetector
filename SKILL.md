---
name: downdetector
description: Monitor service outages and check status on DownDetector.
metadata:
  openclaw:
    emoji: "📉"
    requires:
      bins: ["python3", "pip"]
    install:
      - id: "pip-install"
        kind: "exec"
        command: "pip install -r requirements.txt"
---

# DownDetector Skill

This skill allows you to check the status of online services using DownDetector, analyze trends, and monitor for outages.

## Tools

### check
Check the current status of a service.

**Arguments:**
- `service`: The name of the service to check (e.g., "instagram", "facebook").
- `country`: (Optional) The country domain to check (default: "downdetector.com"). Examples: "downdetector.co.uk", "downdetector.jp".

**Usage:**
```bash
python3 main.py check <service> [--country <country>]
```

### monitor
Start monitoring a service for outages.

**Arguments:**
- `service`: The name of the service to monitor.
- `interval`: (Optional) Monitoring interval in seconds (default: 900).
- `country`: (Optional) The country domain.

**Usage:**
```bash
python3 main.py monitor <service> [--interval <interval>] [--country <country>]
```

### report
Get a historical report for a service.

**Arguments:**
- `service`: The name of the service.

**Usage:**
```bash
python3 main.py report <service>
```

## Examples

Check Instagram status:
```bash
python3 main.py check instagram
```

Monitor Facebook every 5 minutes:
```bash
python3 main.py monitor facebook --interval 300
```
