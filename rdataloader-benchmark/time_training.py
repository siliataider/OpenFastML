"""Time full trainings of the Original and Root workflows, like Benchmarks/training_times.py with fewer
repetitions, and write results/latest.json.

Run from the repository root:
    python rdataloader-benchmark/time_training.py [repetitions]
"""

import datetime
import json
import os
import platform
import re
import sys
import time

import ROOT  # noqa: F401  (imported first, as in Root/Training/train_qcnn.py)
from Original.Training.train_qcnn import train_model as original
from Root.Training.train_qcnn import train_model as root

REPETITIONS = int(sys.argv[1]) if len(sys.argv) > 1 else 3


def machine():
    cpu = platform.processor() or platform.machine()
    try:
        with open("/proc/cpuinfo") as f:
            cpu = re.search(r"model name\s*:\s*(.+)", f.read()).group(1).strip()
        with open("/proc/meminfo") as f:
            ram = int(re.search(r"MemTotal:\s*(\d+)", f.read()).group(1)) / 1024 ** 2
        return f"{cpu}, {os.cpu_count()} cores, {ram:.0f} GB RAM"
    except (OSError, AttributeError):
        return f"{cpu}, {os.cpu_count()} cores"


times = {}
for name, train in [("Original: uproot + awkward + Parquet", original), ("Root: RDataFrame + RDataLoader", root)]:
    times[name] = []
    for i in range(REPETITIONS):
        start = time.perf_counter()
        train(verbose=0, save=False)
        times[name].append(time.perf_counter() - start)
        print(f"{name}: training {i + 1}/{REPETITIONS} took {times[name][-1]:.1f} s", flush=True)

mean = {k: sum(v) / len(v) for k, v in times.items()}
orig, rdl = mean.values()
json.dump({
    "date": datetime.date.today().isoformat(),
    "root_version": ROOT.__version__,
    "machine": machine(),
    "summary": f"Training {orig / rdl:.1f}× faster with RDataLoader, no Parquet conversion",
    "speedup": {"min": round(orig / rdl, 1), "max": round(orig / rdl, 1)},
    "table": {
        "columns": ["workflow", "trainings", "mean training [s]", "relative to RDataLoader"],
        "rows": [[k, len(v), round(mean[k], 1), round(mean[k] / rdl, 2)] for k, v in times.items()],
    },
}, open("rdataloader-benchmark/results/latest.json", "w"), indent=2, ensure_ascii=False)
print("results written to rdataloader-benchmark/results/latest.json")
