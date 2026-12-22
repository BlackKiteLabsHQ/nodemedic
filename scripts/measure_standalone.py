"""Measure standalone executable size, startup latency and peak child RSS."""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def peak_child_rss_bytes(process: subprocess.Popen) -> int:
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        psapi = ctypes.WinDLL("psapi", use_last_error=True)
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        psapi.GetProcessMemoryInfo.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
            wintypes.DWORD,
        ]
        handle = kernel32.OpenProcess(0x0400 | 0x0010, False, process.pid)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            counters = PROCESS_MEMORY_COUNTERS()
            counters.cb = ctypes.sizeof(counters)
            if not psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                raise ctypes.WinError(ctypes.get_last_error())
            return int(counters.PeakWorkingSetSize)
        finally:
            kernel32.CloseHandle(handle)

    import resource

    # The benchmark launches only one workload child; Linux reports KiB.
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return int(peak * 1024)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    binary = args.binary.resolve()
    if not binary.is_file():
        raise FileNotFoundError(binary)

    started = time.perf_counter()
    version = subprocess.run(
        [str(binary), "--version"],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    startup_seconds = time.perf_counter() - started

    with tempfile.TemporaryDirectory() as directory:
        workflow = Path(directory) / "large-workflow.json"
        document = {
            "nodes": [
                {"id": index + 1, "type": "BenchmarkNode", "inputs": [], "outputs": []}
                for index in range(20_000)
            ],
            "links": [],
            "groups": [],
        }
        workflow.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")
        workload_bytes = workflow.stat().st_size

        child_started = time.perf_counter()
        process = subprocess.Popen(
            [str(binary), "check", str(workflow)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            return_code = process.wait(timeout=60)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            raise RuntimeError("Standalone 20,000-node benchmark exceeded 60 seconds")
        analysis_seconds = time.perf_counter() - child_started
        stderr = process.stderr.read() if process.stderr else ""
        if return_code != 0:
            raise RuntimeError(f"Standalone executable returned {return_code}: {stderr}")
        peak_rss = peak_child_rss_bytes(process)

    payload = {
        "binary": binary.name,
        "binary_size_bytes": binary.stat().st_size,
        "version_output": version.stdout.strip(),
        "startup_seconds": round(startup_seconds, 6),
        "workload": {"nodes": 20_000, "links": 0, "file_bytes": workload_bytes},
        "analysis_seconds": round(analysis_seconds, 6),
        "peak_working_set_bytes": peak_rss,
        "platform": platform.platform(),
        "python_used_for_measurement_only": platform.python_version(),
        "notes": [
            "The executable itself runs without an installed Python runtime.",
            "The measurement harness uses the CI Python runtime only to generate the workload and collect process metrics.",
            "Peak RSS is a single-process high-water mark; Linux resource usage and Windows PeakWorkingSetSize are platform-specific measures.",
            "One synthetic graph is not a real-world workload distribution.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
