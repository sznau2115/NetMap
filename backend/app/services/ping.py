# backend/app/services/ping.py
import platform
import re
import subprocess
import time


def ping_host(ip_address: str):
    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", "1", "-w", "1000", ip_address]
    else:
        command = ["ping", "-c", "1", "-W", "1", ip_address]

    start = time.monotonic()

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            errors="ignore",
            timeout=3
        )
    except subprocess.TimeoutExpired:
        return {"status": "offline", "latency_ms": None}

    elapsed_ms = (time.monotonic() - start) * 1000
    output = (result.stdout + result.stderr).lower()

    # Windows potrafi zwrócić kod 0 także przy "host unreachable",
    # dlatego sprawdzamy też obecność TTL w odpowiedzi.
    if result.returncode == 0 and "ttl" in output:
        match = re.search(r"(?:time|czas)\s*[=<]\s*(\d+(?:[.,]\d+)?)", output)

        if match:
            latency = float(match.group(1).replace(",", "."))
        else:
            latency = round(elapsed_ms, 2)

        return {"status": "online", "latency_ms": latency}

    return {"status": "offline", "latency_ms": None}