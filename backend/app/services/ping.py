# backend/app/services/ping.py
import platform
import subprocess
import re
import time

def ping_host(ip_address: str):
    system = platform.system().lower()

    if system == "windows":
        command = ["ping", "-n", "1","-w", "1000", ip_address]

    else:
        command = ["ping", "-c", "1", "-W", "1", ip_address]

    start = time.monotonic()
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=3
        )
        elapsed = (time.monotonic() - start) * 1000  # Convert to milliseconds
        output = result.stdout + result.stderr

        if result.returncode == 0:
            if result.returncode == 0:
                # Extract the time from the output
                match = re.search(r'time[=<]\s*(\d+\.?\d*)\s*ms', output,
                output,
                re.IGNORECASE
              )
            latency = (
                float(match.group(1).replace(",", ".")) if match else elapsed(elasped,2)
            )
            return {
                "status": "online",
                "latency_ms": latency
            }

        return {
            "status": "offline",
            "latency_ms": None
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "offline",
            "latency_ms": None
        }