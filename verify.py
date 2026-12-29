"""Recompute the headline quantities from archived evidence. Run with Python 3.10+."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Run without -O to enable the checks.")

def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
    checksum, filename = line.split("  ", 1)
    assert hashlib.sha256((ROOT / filename).read_bytes()).hexdigest() == checksum, filename

import sys
from math import comb, prod
from statistics import mean
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "experiment"))
from judge import evaluate, faults, valid

traces = rows("experiment/by_trace.csv")
assert len(traces) == 72 and len(faults) == 29
for result in rows("experiment/regroup.csv"):
    if result["model"] != "Kimi":
        continue
    arm = result["arm"]
    replies = []
    for block in ("1", "2", "3"):
        subset = [r for r in traces if r["arm"] == arm and r["block"] == block]
        assert len(subset) == 8
        tests = [r["test"].split() for r in sorted(subset, key=lambda r: int(r["j"]))]
        assert all(valid(t) for t in tests)
        replies.append([set(evaluate([t])["detected"].split()) for t in tests])
    hits = mean(len(set.union(*reply)) for reply in replies)
    free = position = 0.0
    for fault in faults:
        counts = [sum(fault in test for test in slot) for slot in zip(*replies)]
        free += 1 - comb(24-sum(counts), 8)/comb(24, 8)
        position += 1 - prod(1-c/3 for c in counts)
    for key, score in [("actual", hits), ("random", free), ("position", position)]:
        assert abs(score - float(result[key])) < 1e-5, (arm, key, score)
    print(f"{arm}: original {hits:.2f}, shuffled {free:.2f}, slot-preserving {position:.2f}")
