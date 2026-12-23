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


def peak_child_rss_bytes(process: subprocess.Popen, rusage=None) -> int:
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

    # Linux: use wait4 rusage if available (process-specific), else fall back
    # to getrusage(RUSAGE_CHILDREN) with a documented limitation.
    if rusage is not None:
        # ru_maxrss is in KiB on Linux
        return int(rusage.ru_maxrss * 1024)
    if rusage is None:
        raise ValueError("Linux peak RSS requires process-specific wait4 rusage")
    # Linux reports ru_maxrss in KiB; wait4 supplies the specific child's value.
    return int(rusage.ru_maxrss * 1024)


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
        rusage = None
        try:
            if sys.platform == "win32":
                return_code = process.wait(timeout=60)
            else:
                # Use os.wait4() to get process-specific rusage on Linux,
                # avoiding contamination from the earlier --version child.
                import os as _os
                deadline = time.monotonic() + 60
                while True:
                    pid, status, ru = _os.wait4(process.pid, _os.WNOHANG)
                    if pid != 0:
                        rusage = ru
                        if _os.WIFEXITED(status):
                            return_code = _os.WEXITSTATUS(status)
                        elif _os.WIFSIGNALED(status):
                            return_code = -_os.WTERMSIG(status)
                        else:
                            return_code = -1
                        break
                    if time.monotonic() > deadline:
                        process.kill()
                        pid, status, ru = _os.wait4(process.pid, 0)
                        rusage = ru
                        raise RuntimeError("Standalone 20,000-node benchmark exceeded 60 seconds")
                    time.sleep(0.05)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            raise RuntimeError("Standalone 20,000-node benchmark exceeded 60 seconds")
        analysis_seconds = time.perf_counter() - child_started
        stderr = process.stderr.read() if process.stderr else ""
        if return_code != 0:
            raise RuntimeError(f"Standalone executable returned {return_code}: {stderr}")
        peak_rss = peak_child_rss_bytes(process, rusage)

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
            "On Linux, peak RSS is measured via os.wait4() for the specific workload child, excluding the earlier --version startup child.",
            "On Windows, peak RSS is measured via GetProcessMemoryInfo PeakWorkingSetSize.",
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
