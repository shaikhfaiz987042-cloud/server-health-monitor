"""Server health monitor — DevOps basics portfolio project.

Checks disk usage, memory usage and (optionally) that a URL responds,
then writes a simple OK / WARNING / CRITICAL report. Designed to run
from cron on a Linux server and log to a file.

Usage:
  python health_check.py [--url https://example.com] [--log health.log]
Exit code: 0 = OK, 1 = WARNING, 2 = CRITICAL (useful in scripts/CI).
"""
import argparse
import shutil
import sys
import urllib.request
from datetime import datetime, timezone

DISK_WARN, DISK_CRIT = 80, 90
MEM_WARN, MEM_CRIT = 80, 90


def disk_usage_percent(path="/"):
    total, used, _free = shutil.disk_usage(path)
    return round(used / total * 100, 1)


def memory_usage_percent():
    """Linux /proc/meminfo based; returns None where unavailable."""
    try:
        info = {}
        with open("/proc/meminfo") as fh:
            for line in fh:
                key, _, rest = line.partition(":")
                info[key] = int(rest.split()[0])  # kB
        total = info["MemTotal"]
        available = info.get("MemAvailable", info.get("MemFree", 0))
        return round((total - available) / total * 100, 1)
    except (OSError, KeyError, ValueError, IndexError):
        return None


def url_ok(url, timeout=5):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


def level_for(percent, warn, crit):
    if percent is None:
        return "UNKNOWN"
    if percent >= crit:
        return "CRITICAL"
    if percent >= warn:
        return "WARNING"
    return "OK"


def build_report(url=None):
    disk = disk_usage_percent()
    mem = memory_usage_percent()
    lines = [
        f"[{datetime.now(timezone.utc).isoformat()}] server health check",
        f"disk usage: {disk}% -> {level_for(disk, DISK_WARN, DISK_CRIT)}",
        f"memory usage: {mem}% -> {level_for(mem, MEM_WARN, MEM_CRIT)}",
    ]
    worst = 0
    for pct, warn, crit in ((disk, DISK_WARN, DISK_CRIT), (mem, MEM_WARN, MEM_CRIT)):
        lvl = level_for(pct, warn, crit)
        worst = max(worst, {"OK": 0, "UNKNOWN": 0, "WARNING": 1, "CRITICAL": 2}[lvl])
    if url:
        ok = url_ok(url)
        lines.append(f"url {url}: {'OK' if ok else 'CRITICAL (not responding)'}")
        if not ok:
            worst = 2
    lines.append(f"overall: {['OK', 'WARNING', 'CRITICAL'][worst]}")
    return "\n".join(lines), worst


def main():
    parser = argparse.ArgumentParser(description="Server health check")
    parser.add_argument("--url", help="optional URL to ping")
    parser.add_argument("--log", help="append report to this log file")
    args = parser.parse_args()
    report, code = build_report(args.url)
    print(report)
    if args.log:
        with open(args.log, "a") as fh:
            fh.write(report + "\n\n")
    sys.exit(code)


if __name__ == "__main__":
    main()
