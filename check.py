#!/usr/bin/env python3

import os
import sys
import time
import subprocess
from pathlib import Path


TARGET = "Hello, World!"
ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "build"


def run(cmd: list[str]) -> None:
    p = subprocess.run(cmd, text=True, capture_output=True)
    if p.returncode != 0:
        sys.stderr.write(f"Command failed: {' '.join(cmd)}\n")
        if p.stdout:
            sys.stderr.write(f"stdout:\n{p.stdout}\n")
        if p.stderr:
            sys.stderr.write(f"stderr:\n{p.stderr}\n")
        raise SystemExit(p.returncode)


def read_text(path: Path) -> str:
    return path.read_text().rstrip("\n")


def write_text(path: Path, value: str) -> None:
    path.write_text(value)


def find_ko() -> Path:
    if not BUILD_DIR.exists():
        raise SystemExit(f"Build directory does not exist: {BUILD_DIR}")

    kos = sorted(BUILD_DIR.glob("*.ko"))
    if len(kos) != 1:
        raise SystemExit(f"Expected exactly one .ko file in {BUILD_DIR}, found {len(kos)}")
    return kos[0]


def unload_module(module_name: str) -> None:
    subprocess.run(["rmmod", module_name], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.2)


def main() -> int:
    if os.geteuid() != 0:
        print("Run this script as root", file=sys.stderr)
        return 1

    ko = find_ko()
    module_name = ko.stem
    params = Path(f"/sys/module/{module_name}/parameters")

    unload_module(module_name)
    run(["insmod", str(ko)])
    time.sleep(0.2)

    try:
        if not params.exists():
            raise SystemExit(f"Parameter dir does not exist: {params}")

        idx_path = params / "INDEX"
        ch_val_path = params / "CHVALUE"
        my_str_path = params / "STR"

        for p in (idx_path, ch_val_path, my_str_path):
            if not p.exists():
                raise SystemExit(f"Missing parameter file: {p}")

        for i, ch in enumerate(TARGET):
            write_text(idx_path, str(i))
            write_text(ch_val_path, str(ord(ch)))

        got = read_text(my_str_path)
        if got != TARGET:
            raise SystemExit(f"String mismatch: got={got!r}, expected={TARGET!r}")

        try:
            write_text(my_str_path, TARGET)
            raise SystemExit("my_str is writable, but must be read-only")
        except OSError:
            pass

        dmesg_out = subprocess.run(
            ["dmesg", "--color=never"],
            text=True,
            capture_output=True,
        ).stdout

        if f"{module_name}: init" not in dmesg_out:
            raise SystemExit(f"Missing init message in dmesg: {module_name}: init")

        return 0

    finally:
        unload_module(module_name)
        dmesg_out = subprocess.run(
            ["dmesg", "--color=never"],
            text=True,
            capture_output=True,
        ).stdout
        if f"{module_name}: exit" not in dmesg_out:
            print(f"Warning: missing exit message in dmesg: {module_name}: exit", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())