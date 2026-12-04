#!/usr/bin/env python3
"""Integration smoke test for ORACLE's Windows Native Messaging launcher."""
from __future__ import annotations

import json
import os
import struct
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

EXTENSION_ID = "bfjcemigihpeohiihfoaabfklpcjipnh"
CLIENT_HEADER = "X-ORACLE-Client"
CLIENT_VALUE = "oracle-creative-studio-v1"
STATUS_URL = "http://127.0.0.1:8765/api/status"


def invoke(host: Path, origin: str) -> dict:
    request = json.dumps({"action": "start"}).encode("utf-8")
    framed = struct.pack("<I", len(request)) + request
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    process = subprocess.Popen(
        [str(host), origin],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=flags,
    )
    stdout, stderr = process.communicate(framed, timeout=60)
    if process.returncode != 0:
        raise RuntimeError("Native host exited with code " + str(process.returncode) + ": " + stderr.decode("utf-8", "replace"))
    if len(stdout) < 4:
        raise RuntimeError("Native host did not return a framed message. stderr: " + stderr.decode("utf-8", "replace"))
    length = struct.unpack("<I", stdout[:4])[0]
    if length != len(stdout) - 4:
        raise RuntimeError("Native host returned an invalid message length.")
    return json.loads(stdout[4:].decode("utf-8"))


def get_status() -> dict | None:
    request = urllib.request.Request(
        STATUS_URL,
        headers={CLIENT_HEADER: CLIENT_VALUE, "Cache-Control": "no-store"},
    )
    try:
        with urllib.request.urlopen(request, timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:
        return None


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: smoke_test_native_host.py <native-host.exe> <image-engine.exe>")
    host = Path(sys.argv[1]).resolve()
    engine = Path(sys.argv[2]).resolve()
    if not host.is_file() or not engine.is_file():
        raise FileNotFoundError("The packaged Native Messaging host or image engine executable is missing.")

    if get_status():
        raise RuntimeError("Port 8765 was already occupied before the Native Messaging launch test.")

    rejected = invoke(host, "chrome-extension://aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa/")
    if rejected.get("ok") is not False or "extension ID" not in rejected.get("error", ""):
        raise RuntimeError("Native host did not reject an unrecognised extension origin.")
    if get_status():
        raise RuntimeError("An unrecognised extension origin unexpectedly started the image engine.")

    origin = "chrome-extension://" + EXTENSION_ID + "/"
    response = invoke(host, origin)
    if response.get("ok") is not True:
        raise RuntimeError("Native host failed to start Creative Studio: " + str(response.get("error")))
    if response.get("service_version") != "1.9.0":
        raise RuntimeError("Native host started the wrong engine version: " + str(response.get("service_version")))
    if response.get("started") is not True or not response.get("server_pid"):
        raise RuntimeError("Native host did not launch the background image engine itself.")

    status = get_status()
    if not status or status.get("service_version") != "1.9.0":
        raise RuntimeError("The background engine did not answer its loopback status endpoint.")

    print("Native Messaging origin allow-list: OK")
    print("Native Messaging frame protocol: OK")
    print("Silent background engine launch: OK (PID " + str(response["server_pid"]) + ")")
    print("Loopback status version: " + str(status["service_version"]))

    # Do not leave the detached test server running on the GitHub runner.
    subprocess.run(
        ["taskkill", "/PID", str(response["server_pid"]), "/T", "/F"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    time.sleep(0.5)
    if get_status():
        raise RuntimeError("The smoke-test background server could not be stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
