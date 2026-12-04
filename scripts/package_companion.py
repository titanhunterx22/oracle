#!/usr/bin/env python3
"""Package ORACLE 1.9.0 as a self-contained Windows background companion."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "dist" / "ORACLE-Creative-Studio"
NATIVE_HOST = ROOT / "dist" / "ORACLE-Creative-Studio-Native-Host.exe"
SOURCE = ROOT / "companion" / "image-engine"
OUTPUT = ROOT / "companion-dist" / "ORACLE-Creative-Studio-Engine.zip"
ROOT_FILES = [
    "README.md",
    "Install-ORACLE-Creative-Studio.ps1",
    "Install-ORACLE-Creative-Studio.bat",
    "native_host.py",
]


def main():
    executable = APP / "ORACLE-Creative-Studio.exe"
    if not executable.is_file():
        raise FileNotFoundError("PyInstaller output is missing: " + str(executable))
    if not NATIVE_HOST.is_file():
        raise FileNotFoundError("The Native Messaging host is missing: " + str(NATIVE_HOST))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED, compresslevel=1) as archive:
        for name in ROOT_FILES:
            path = SOURCE / name
            if not path.is_file():
                raise FileNotFoundError(path)
            archive.write(path, arcname=name)
        archive.write(NATIVE_HOST, arcname=NATIVE_HOST.name)
        count = 0
        for path in sorted(APP.rglob("*")):
            if path.is_file():
                archive.write(path, arcname="ORACLE-Creative-Studio/" + path.relative_to(APP).as_posix())
                count += 1

    with ZipFile(OUTPUT) as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError("Invalid ZIP member: " + bad)
        required = [
            "ORACLE-Creative-Studio/ORACLE-Creative-Studio.exe",
            "ORACLE-Creative-Studio-Native-Host.exe",
            "Install-ORACLE-Creative-Studio.ps1",
            "Install-ORACLE-Creative-Studio.bat",
        ]
        missing = [name for name in required if name not in archive.namelist()]
        if missing:
            raise RuntimeError("The background companion ZIP is incomplete: " + ", ".join(missing))
    print(
        "Packaged ORACLE 1.9.0 with " + str(count) +
        " image-engine runtime files and the Native Messaging host: " + str(OUTPUT)
    )


if __name__ == "__main__":
    main()
