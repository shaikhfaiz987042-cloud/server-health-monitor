# Server Health Monitor — Linux + Python + Cron

A small DevOps portfolio project by **Faiz Shaikh** (BSc IT, Mumbai):
a script that checks a Linux server's disk, memory and a website URL,
and reports OK / WARNING / CRITICAL — the kind of basic monitoring
every server needs before bigger tools like Prometheus.

## What it does
- Disk usage % with warning (80%) / critical (90%) thresholds
- Memory usage % from `/proc/meminfo`
- Optional URL uptime ping
- Exit codes (0 OK, 1 warning, 2 critical) so cron/CI can react
- Optional log file append for history

## Run it
```bash
python health_check.py
python health_check.py --url https://example.com --log health.log
python -m unittest discover -s tests -v
```

## Run every 10 minutes with cron
```cron
*/10 * * * * cd /opt/server-health-monitor && python3 health_check.py --log health.log
```

## Skills shown
Linux basics, Python scripting, monitoring thresholds, cron scheduling,
exit codes, unit testing, GitHub Actions CI.

## Honest note
Learning/portfolio project for DevOps fundamentals — not a production
monitoring system.
