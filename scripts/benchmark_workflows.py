"""Run deterministic synthetic parser/engine benchmarks with broad regression budgets."""
from __future__ import annotations

import argparse
import json
import tempfile
import time
import tracemalloc
from pathlib import Path

from nodemedic.engine import analyze_workflow
from nodemedic.parser import load_workflow

CASES = (("small", 100), ("medium", 5_000), ("large", 20_000))
MAX_LARGE_SECONDS = 15.0
MAX_LARGE_PEAK_MIB = 128.0


def run_case(label: str, node_count: int) -> dict:
    document = {
        "nodes": [
            {"id": index + 1, "type": "BenchmarkNode", "inputs": [], "outputs": []}
            for index in range(node_count)
        ],
        "links": [],
        "groups": [],
    }
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / f"{label}.json"
        path.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")
        file_bytes = path.stat().st_size
        tracemalloc.start()
        started = time.perf_counter()
        workflow = load_workflow(path)
        diagnostics = analyze_workflow(workflow)
        elapsed = time.perf_counter() - started
        _current, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    if diagnostics:
        raise RuntimeError(f"{label} benchmark unexpectedly produced diagnostics")
    peak_mib = peak_bytes / (1024 * 1024)
    result = {
        "case": label,
        "nodes": node_count,
        "links": 0,
        "file_bytes": file_bytes,
        "elapsed_seconds": round(elapsed, 4),
        "python_traced_peak_mib": round(peak_mib, 2),
    }
    if label == "large" and elapsed > MAX_LARGE_SECONDS:
        raise RuntimeError(f"large case exceeded {MAX_LARGE_SECONDS}s: {elapsed:.2f}s")
    if label == "large" and peak_mib > MAX_LARGE_PEAK_MIB:
        raise RuntimeError(f"large case exceeded {MAX_LARGE_PEAK_MIB} MiB traced peak: {peak_mib:.2f} MiB")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    results = [run_case(label, count) for label, count in CASES]
    payload = {
        "benchmark": "synthetic-parser-engine-v1",
        "thresholds": {
            "large_max_seconds": MAX_LARGE_SECONDS,
            "large_max_python_traced_peak_mib": MAX_LARGE_PEAK_MIB,
        },
        "results": results,
        "limitations": [
            "Synthetic graph shapes; not a substitute for timings on permission-cleared real ComfyUI exports.",
            "tracemalloc measures Python allocations, not total resident set size or native allocations.",
            "Thresholds are broad regression budgets, not performance claims for all hardware.",
        ],
    }
    rendered = json.dumps(payload, indent=2) + "\n"
    print(rendered, end="")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
