"""Measure standalone executable size, startup latency and peak child RSS."""
from __future__ import annotations

import argparse
import json
import os
import platform
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def peak_child_rss_bytes(process: subprocess.Popen, rusage=None, process_handle=None) -> int:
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
        handle = process_handle
        owns_handle = handle is None
        if owns_handle:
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
            if owns_handle:
                kernel32.CloseHandle(handle)

    # Linux: require wait4 rusage for this specific child. Aggregate
    # RUSAGE_CHILDREN measurements would include the earlier --version process.
    if rusage is not None:
        # ru_maxrss is in KiB on Linux
        return int(rusage.ru_maxrss * 1024)
    raise ValueError("Linux peak RSS requires process-specific wait4 rusage")


def terminate_child(process: subprocess.Popen, *, wait4_child: bool) -> None:
    """Terminate and reap a child without failing if it exited concurrently."""
    if wait4_child:
        try:
            os.kill(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        try:
            os.wait4(process.pid, 0)
        except ChildProcessError:
            pass
        return
    try:
        process.kill()
    except ProcessLookupError:
        pass
    process.wait()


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
        memory_handle = None
        kernel32 = None
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes

            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.OpenProcess.restype = wintypes.HANDLE
            kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
            kernel32.CloseHandle.argtypes = [wintypes.HANDLE]

        with tempfile.TemporaryFile(mode="w+t", encoding="utf-8") as stderr_file:
            process = subprocess.Popen(
                [str(binary), "check", str(workflow)],
                stdout=subprocess.DEVNULL,
                stderr=stderr_file,
                text=True,
            )
            try:
                if kernel32 is not None:
                    # Retain a query handle before wait() so PID reuse cannot
                    # redirect the post-exit memory query to another process.
                    memory_handle = kernel32.OpenProcess(
                        0x0400 | 0x0010, False, process.pid
                    )
                    if not memory_handle:
                        terminate_child(process, wait4_child=False)
                        raise ctypes.WinError(ctypes.get_last_error())

                rusage = None
                try:
                    if sys.platform == "win32":
                        return_code = process.wait(timeout=60)
                    else:
                        # wait4 provides process-specific resource usage and
                        # avoids contamination from the earlier --version child.
                        deadline = time.monotonic() + 60
                        while True:
                            pid, status, ru = os.wait4(process.pid, os.WNOHANG)
                            if pid != 0:
                                rusage = ru
                                if os.WIFEXITED(status):
                                    return_code = os.WEXITSTATUS(status)
                                elif os.WIFSIGNALED(status):
                                    return_code = -os.WTERMSIG(status)
                                else:
                                    return_code = -1
                                break
                            if time.monotonic() > deadline:
                                terminate_child(process, wait4_child=True)
                                raise RuntimeError(
                                    "Standalone 20,000-node benchmark exceeded 60 seconds"
                                )
                            time.sleep(0.05)
                except subprocess.TimeoutExpired:
                    terminate_child(process, wait4_child=False)
                    raise RuntimeError(
                        "Standalone 20,000-node benchmark exceeded 60 seconds"
                    )

                analysis_seconds = time.perf_counter() - child_started
                stderr_file.seek(0)
                stderr = stderr_file.read()
                peak_rss = peak_child_rss_bytes(process, rusage, memory_handle)
            finally:
                if memory_handle and kernel32 is not None:
                    kernel32.CloseHandle(memory_handle)
        if return_code != 0:
            raise RuntimeError(f"Standalone executable returned {return_code}: {stderr}")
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
            "Linux child-process completion is polled every 50 ms; this bounds normal detection latency but is not a hard real-time guarantee.",
            "One synthetic graph is not a real-world workload distribution.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
