#!/usr/bin/env python3
"""ORACLE Native Messaging host.

Edge launches this tiny process on demand. It starts the bundled image engine
without a console window, waits for its loopback status endpoint, replies once
using the Chromium Native Messaging protocol, then exits. The engine remains
running independently in the background.
"""
from __future__ import annotations

import json
import os
import re
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HOST_NAME = "com.oracle.creative_studio"
APP_VERSION = "1.9.0"
DEFAULT_EXTENSION_ID = "bfjcemigihpeohiihfoaabfklpcjipnh"
CLIENT_HEADER = "X-ORACLE-Client"
CLIENT_VALUE = "oracle-creative-studio-v1"
STATUS_URL = "http://127.0.0.1:8765/api/status"
MAX_MESSAGE_BYTES = 1024 * 1024


def _set_binary_stdio() -> None:
    if os.name == "nt":
        import msvcrt
        msvcrt.setmode(sys.stdin.fileno(), os.O_BINARY)
        msvcrt.setmode(sys.stdout.fileno(), os.O_BINARY)


def _read_exact(stream, size: int) -> bytes | None:
    result = bytearray()
    while len(result) < size:
        chunk = stream.read(size - len(result))
        if not chunk:
            if not result:
                return None
            raise EOFError("Native Messaging input ended unexpectedly.")
        result.extend(chunk)
    return bytes(result)


def _read_message() -> dict:
    header = _read_exact(sys.stdin.buffer, 4)
    if header is None:
        raise EOFError("Edge closed the Native Messaging input.")
    length = struct.unpack("<I", header)[0]
    if length <= 0 or length > MAX_MESSAGE_BYTES:
        raise ValueError("Native Messaging message size is invalid.")
    payload = _read_exact(sys.stdin.buffer, length)
    if payload is None:
        raise EOFError("Native Messaging message body is missing.")
    message = json.loads(payload.decode("utf-8"))
    if not isinstance(message, dict):
        raise ValueError("Native Messaging request must be a JSON object.")
    return message


def _write_message(payload: dict) -> None:
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(encoded) > MAX_MESSAGE_BYTES:
        encoded = json.dumps(
            {"ok": False, "error": "The Native Messaging response was too large."}
        ).encode("utf-8")
    sys.stdout.buffer.write(struct.pack("<I", len(encoded)))
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()


def _extension_id(base_dir: Path) -> str:
    config_path = base_dir / "oracle-native-host-config.json"
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
        value = str(config.get("extension_id", "")).strip().lower()
        if re.fullmatch(r"[a-p]{32}", value):
            return value
    except Exception:
        pass
    return DEFAULT_EXTENSION_ID


def _caller_origin() -> str:
    # Edge's documented Native Messaging origin argument is
    # chrome-extension://<extension-id>/, including for Edge extensions.
    for value in sys.argv[1:]:
        if value.startswith("chrome-extension://"):
            return value
    return ""


def _get_status(timeout: float = 1.5) -> dict | None:
    request = urllib.request.Request(
        STATUS_URL,
        headers={CLIENT_HEADER: CLIENT_VALUE, "Cache-Control": "no-store"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data if isinstance(data, dict) and data.get("ok") else None
    except Exception:
        return None


def _tail_log(path: Path, limit: int = 1800) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[-limit:].strip()
    except Exception:
        return ""


def _start_engine(base_dir: Path) -> dict:
    engine_exe = base_dir / "ORACLE-Creative-Studio" / "ORACLE-Creative-Studio.exe"
    if not engine_exe.is_file():
        raise FileNotFoundError(
            "The ORACLE Creative Studio engine is missing. Run the 1.9.0 companion installer again."
        )

    current = _get_status()
    launched_pid = None
    if not current:
        local_root = Path(
            os.environ.get("LOCALAPPDATA", str(Path.home()))
        ) / "ORACLE" / "CreativeStudio"
        local_root.mkdir(parents=True, exist_ok=True)
        log_path = local_root / "engine.log"
        log_handle = log_path.open("a", encoding="utf-8", errors="replace")
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            process = subprocess.Popen(
                [str(engine_exe)],
                cwd=str(engine_exe.parent),
                stdin=subprocess.DEVNULL,
                stdout=log_handle,
                stderr=subprocess.STDOUT,
                creationflags=creation_flags,
                close_fds=True,
            )
            launched_pid = process.pid
        finally:
            log_handle.close()

        deadline = time.monotonic() + 35
        last_error = None
        while time.monotonic() < deadline:
            current = _get_status(timeout=2)
            if current:
                break
            if process.poll() is not None:
                last_error = _tail_log(log_path)
                break
            time.sleep(0.4)

        if not current:
            detail = last_error or _tail_log(log_path) or "The local service did not respond before the startup timeout."
            raise RuntimeError(
                "Creative Studio started in the background but did not become ready. "
                + detail[-1100:]
            )

    service_version = str(current.get("service_version", "unknown"))
    if service_version != APP_VERSION:
        raise RuntimeError(
            "The running Creative Studio engine is version "
            + service_version
            + ", but ORACLE expects "
            + APP_VERSION
            + ". Close Edge, run the ORACLE 1.9.0 companion installer again, then reopen Edge."
        )

    return {
        "ok": True,
        "started": launched_pid is not None,
        "server_pid": launched_pid,
        "service_version": service_version,
        "stage": current.get("stage", "idle"),
        "message": "ORACLE Creative Studio is running silently in the background.",
    }


def main() -> int:
    _set_binary_stdio()
    base_dir = Path(sys.executable).resolve().parent
    expected_origin = "chrome-extension://" + _extension_id(base_dir) + "/"
    caller_origin = _caller_origin()
    if caller_origin.rstrip("/") != expected_origin.rstrip("/") :
        _write_message({
            "ok": False,
            "error": "ORACLE Native Messaging rejected an unrecognised extension ID.",
        })
        return 0

    try:
        message = _read_message()
        action = message.get("action")
        if action not in ("start", "status"):
            raise ValueError("Unsupported ORACLE Native Messaging action.")
        response = _start_engine(base_dir)
    except Exception as error:
        response = {"ok": False, "error": str(error)[:1400]}
    _write_message(response)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        # Native Messaging protocol permits diagnostics on stderr only.
        print("[ORACLE Native Host] " + str(error), file=sys.stderr, flush=True)
        raise SystemExit(1)
